"""On the existing restart, keep the sign of the diagonal masses."""
import gzip,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
from numpy.polynomial import polynomial as P
from scipy.linalg import expm
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"reinicio_local_chi_20261202"
sp=importlib.util.spec_from_file_location("reinicio",OLD/"comparar.py")
q=importlib.util.module_from_spec(sp);sp.loader.exec_module(q)
a,p,r,m,z=q.a,q.p,q.r,q.m,q.z
SHA="eeecb10d50d78da4b5fbf8f37f2141f1c0c25903d41795dc836ad4c57ac77c7c"
PAN=(.005,.01,.015,.02)
OMEGA=np.sqrt([m.mass2,m.mass2,m.mediator**2])

def operator(g,b):
    x,y,z0=np.moveaxis(P.polyval(.02/r.T,np.abs(b))+z.EPS,-1,0)
    h=m.mixed; c=m.trilinear+h*z0; l=m.quartic
    k=l*(x*x+y*y)+m.trilinear*z0+.5*h*z0*z0
    d=np.stack((k+2*l*x*x,k+2*l*y*y,.5*h*(x*x+y*y)),axis=-1)
    xy,xz,yz=2*l*x*y,c*x,c*y
    dL=np.full_like(x,4/g.dx**2)
    dL[-1]+=(1+.5/(len(g.r)-.5))/g.dx**2; dL[:,0]+=1/g.dx**2;dL[:,-1]+=1/g.dx**2
    def op(v):
        u,w,z1=np.moveaxis(v,-1,0)
        LS=np.stack([g.lap(v[...,i])+2*dL*v[...,i] for i in range(3)],axis=-1)
        cross=np.stack((xy*w+xz*z1,xy*u+yz*z1,xz*u+yz*w),axis=-1)
        return np.maximum(0,LS+d*v+cross)
    hLip=np.sqrt(48*l*l*(x*x+y*y)+6*c*c+3*h*h*(x*x+y*y))
    return op,hLip,np.max(op(np.ones_like(b[0])),axis=(0,1))

def area(t,w):
    c=1/w
    return t*t/2 if t<=c else c*t-c*c/2

def weights(lo,hi):
    return np.array([area(hi,w)-area(lo,w) for w in OMEGA])

def advance(op,norm,p0,v0,forcing):
    pos,vel=[],[]
    force=[]
    for i,t in enumerate(PAN):
        tp=0. if i==0 else PAN[i-1]
        dt=t-tp
        w=weights(0,dt)
        beta=float(np.max(w*norm))
        assert beta<1
        source=p0+np.minimum(t,1/OMEGA)*v0+w*forcing[i]
        dsource=np.minimum(t*OMEGA**2,OMEGA)*p0+v0
        for j,fj in enumerate(force):
            tprev=0. if j==0 else PAN[j-1]
            source+=weights(t-PAN[j],t-tprev)*fj
            dsource+=(PAN[j]-tprev)*fj
        value=source.copy(); term=source
        for k in range(32):
            term=w*op(term)
            value+=term
        value+=beta/(1-beta)*np.max(term)
        fj=op(value)+forcing[i]
        pos.append(value);vel.append(dsource+dt*fj);force.append(fj)
    return pos,vel

def control():
    # A coupled oscillator with inherited state and constant forcing checks both kernels and panel propagation.
    C=np.array([[.3,.2,-.5],[.2,-.6,.1],[-.5,.1,1.4]])
    M=np.abs(C)
    def op(u):return u@M.T
    pp=np.array([[.01,-.05,.03]]);vp=np.array([[-.02,.02,.04]]);rhs=np.array([[.05,.01,-.02]])
    B=np.block([[np.zeros((3,3)),np.eye(3),np.zeros((3,1))],
                [C-np.diag(OMEGA**2),np.zeros((3,3)),rhs.T],[np.zeros((1,7))]])
    start=np.r_[pp.ravel(),vp.ravel(),1.]
    pos,vel=advance(op,M.sum(axis=1),abs(pp),abs(vp),[abs(rhs)]*len(PAN))
    ratio=0.
    for i,t in enumerate(PAN):
        lo=PAN[i-1] if i else 0
        over=np.r_[pos[i].ravel(),vel[i].ravel()]
        for tt in np.linspace(lo,t,33):
            state=abs((expm(tt*B)@start)[:6])
            ratio=max(ratio,np.max(state/over))
    assert ratio<=1
    return float(ratio)

def vector_envelope(Q,t):
    return P.polyval(t/r.T,np.abs(Q))

def stage(g,ac,b,x,inherit):
    rb,rx=r.force_residual(ac,b,x)
    for arr in (rb,rx):
        assert np.max(abs(arr[:2]))<2e-12
    op,L,sums=operator(g,b)
    zero=np.zeros_like(rb[0])
    allparts=[]
    for j in (0,1):
        incoming=[v[...,None]+zero if j==0 else zero for v in inherit]
        rs=[vector_envelope(rb,t) if j==1 else zero for t in PAN]
        P0,V0=advance(op,sums,incoming[0],incoming[1],rs)
        rs=[(L*r.enclosure(x,t/r.T)*np.linalg.norm(e,axis=-1))[...,None]+(vector_envelope(rx,t) if j==1 else zero) for t,e in zip(PAN,P0)]
        P1,V1=advance(op,sums,incoming[2],incoming[3],rs)
        allparts.append((P0,V0,P1,V1))
    rows=[]
    for i,t in enumerate(PAN):
        parts=[tuple(np.linalg.norm(v[i],axis=-1) for v in arr) for arr in allparts]
        both=tuple(np.linalg.norm(v[i]+w[i],axis=-1) for v,w in zip(*allparts))
        assert np.max(both[0])<z.EPS
        rows.append((both,parts))
    return rows,sums

def run(g,D,R,d,phase):
    x,v,H,base,rd,rr,_=p.setup(g,d,D,R,phase)
    ac=a.Accounting(g,H,base,rd,rr); init=(ac.B,ac.U,x,v)
    b,w=q.jet(g,*init)
    zero=np.zeros_like(rd)
    read=q.readout(g,d)
    first,carry=q.segment(g,ac,d,b,w,q.SEQ[:3],(zero,)*4,read)
    start=q.evalu(b,w,.02)
    b2,w2=q.jet(g,*start)
    carry=tuple(v+np.linalg.norm(j-k,axis=-1) for v,j,k in zip(carry,q.evalu(b2,w2,0.),start))
    # Same panel subdivision for both routes on the second stage.
    old,eo=q.segment(g,ac,d,b2,w2,PAN,carry,read)
    new,sums=stage(g,ac,b2,w2,carry)
    tas=[]
    for i,t in enumerate(PAN):
        both,parts=new[i]
        # z.trace returns t times a uniform bound measured from the local origin.
        dt=t-(PAN[i-1] if i else 0)
        def calc(v):return np.asarray(z.trace(g,d,b2,w2,v,t))*dt/t
        tas.append(dict(t=t,cota=calc(both).tolist(),heredado=calc(parts[0]).tolist(),local=calc(parts[1]).tolist(),
            estado=[float(np.max(v)) for v in both],
            estado_heredado=[float(np.max(v)) for v in parts[0]],
            estado_local=[float(np.max(v)) for v in parts[1]]))
    return dict(primero=first,segundo_anterior=old,segundo_signado=tas,sumas_fila=sums.tolist())

def main():
    ratio=control()
    assert hashlib.sha256((OLD/"resultado.json.gz").read_bytes()).hexdigest()==SHA
    arc=json.loads(gzip.decompress((OLD/"resultado.json.gz").read_bytes()))
    dep=json.loads((HERE.parent/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(rel):return p.by.State(p.by.ROOT/rel,dep[rel])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz");rows=[]
    g=p.by.Cylinder(160,224,.5)
    for c in ("gota_a010","gemelo"):
        D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{c}/tau300.npz")
        for ph in (1,-1):
            x=run(g,D,R,80,ph)
            previous=next(q for q in arc["casos"] if q["caso"]==c and q["fase"]==ph)
            np.testing.assert_allclose(np.sum([j["flujo"] for j in x["primero"]],axis=0),
                     np.sum([j["flujo"] for j in previous["reinicio"]["registros"][:3]],axis=0),rtol=1e-12,atol=1e-27)
            rows.append(dict(caso=c,fase=ph,**x)); print(c,ph,flush=True)
    def contrast(f,k):return (.5*np.sum([[j[k] for j in d[f]] for d in rows],axis=(0,1))).tolist()
    out=dict(antecedente_sha256_gzip=SHA,d=80,malla=.5,paneles_segundo=PAN,canales=["E","Q"],
        superficies=["donante_r60","receptora_r40"],control_fraccion=ratio,
        cota_primero=contrast("primero","cota"),segundo_anterior=contrast("segundo_anterior","cota"),
        segundo_signado={k:contrast("segundo_signado",k) for k in ("cota","heredado","local")},
        piloto=False,preparacion_finita=False,casos=rows)
    (HERE/"resultado.json").write_text(json.dumps(out,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
