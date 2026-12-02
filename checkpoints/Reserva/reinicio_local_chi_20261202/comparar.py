"""One restart of the short semi-discrete base and tangent, with inherited errors."""
import gzip,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
from numpy.polynomial import polynomial as P
from scipy.linalg import expm
HERE=Path(__file__).resolve().parent
RES=HERE.parent
OLD=RES/"sensibilidad_espacial_chi_20261202"
sp=importlib.util.spec_from_file_location("esp",OLD/"medir.py")
s=importlib.util.module_from_spec(sp);sp.loader.exec_module(s)
f=s.f; z=f.z; a,p,r,m=z.a,z.p,z.r,z.m
SHA="664895b3044612767073bedc819baaf42e7f656083e0102915ae72315cd3499a"
SEQ=(.005,.01,.02,.03,.04)

def transport(A,lam,e,v,t):
    zx,zv,_=z.series(A,lam,A(e),t)
    qx,qv,_=z.series(A,lam,v,t)
    return e+zx+qv,zv+v+A(qx)

def control():
    g=p.by.Cylinder(2,2,1.)
    N=len(g.r)*len(g.z)
    h=np.ones((len(g.r),len(g.z)))*.6
    A,lam=z.positive(g,h)
    mat=np.column_stack([A(e.reshape(h.shape)).ravel() for e in np.eye(N)])
    phi=np.arange(N)/N+.2;psi=np.cos(np.arange(N))**2
    block=np.block([[np.zeros_like(mat),np.eye(N)],[mat,np.zeros_like(mat)]])
    exact=expm(.02*block)@np.r_[phi,psi]
    q,v=transport(A,lam,phi.reshape(h.shape),psi.reshape(h.shape),.02)
    e=np.max(abs(np.r_[q.ravel(),v.ravel()]-exact))
    assert e<1e-12
    return float(e)

def jet(g,B,U,X,V):
    F,Hx=r.pot(np.stack((B,U)),np.stack((X,V)))
    lap=lambda q:np.stack([g.lap(q[...,i]) for i in range(3)],axis=-1)
    out=[]
    for y,v,G in ((B,U,F),(X,V,Hx)):
        out.append(np.stack((y,r.T*v,r.T**2*(lap(y)-G[0])/2,r.T**3*(lap(v)-G[1])/6)))
    return out

def evalu(b,x,t):
    q=t/r.T
    return tuple(z for y in (b,x) for z in (P.polyval(q,y),P.polyval(q,P.polyder(y,axis=0))/r.T))

def readout(g,d):
    funcs=[]
    for R,center in ((60.,-d/2),(40.,d/2)):
        mu,w=p.roots_legendre(512);w*=2*np.pi*R**2
        A,N=p.stencil(g,R*np.sqrt(1-mu*mu),center+R*mu,mu)
        funcs.append((A,N,w))
    def calc(B,U,X,V):
        flat=lambda q:q.reshape(-1,3)
        B,U,X,V=map(flat,(B,U,X,V))
        return np.array([w@s.eval_flux(A@B,N@B,A@U,A@X,N@X,A@V) for A,N,w in funcs])
    return calc

def segment(g,ac,d,b,x,panel,incoming,read):
    rb,rx=r.force_residual(ac,b,x)
    assert max(np.max(abs(Q[j])) for Q in (rb,rx) for j in (0,1))<2e-12
    t0=0.; e0,v0,x0,y0=incoming
    vals=[]
    nodes,weights=p.roots_legendre(4)
    for t in panel:
        q=t/r.T
        H,L=z.h_envelope(b,q)
        A,lam=z.positive(g,H)
        e,ev,_=z.series(A,lam,r.enclosure(rb,q),t)
        u,v=transport(A,lam,e0,v0,t);e+=u;ev+=v
        assert np.max(e)<z.EPS
        ex,exv,_=z.series(A,lam,r.enclosure(rx,q)+L*r.enclosure(x,q)*e,t)
        u,v=transport(A,lam,x0,y0,t);ex+=u;exv+=v
        err=np.asarray(z.trace(g,d,b,x,(e,ev,ex,exv),t))*(t-t0)/t
        y=np.array([read(*evalu(b,x,t0+(t-t0)*(k+1)/2)) for k in nodes])
        signal=(t-t0)/2*np.einsum("i,ijk->jk",weights,y)
        vals.append(dict(t=t,flujo=signal.tolist(),cota=err.tolist(),
                         cotas_estado=[float(np.max(z)) for z in (e,ev,ex,exv)]))
        t0=t
    return vals,(e,ev,ex,exv)

def rk(g,initial,read,dt):
    counts=round(.04/dt); out=np.zeros((2,2)); states=initial
    lap=lambda q:np.stack([g.lap(q[...,i]) for i in range(3)],axis=-1)
    def rhs(vals):
        B,U,X,V=vals
        G,Hx=r.pot(B[None],X[None])
        return U,lap(B)-G[0],V,lap(X)-Hx[0]
    def star(v,k,dt): return tuple(y+dt*z for y,z in zip(v,k))
    for i in range(counts):
        s1=states;k1=rhs(s1)
        s2=star(states,k1,dt/2);k2=rhs(s2)
        s3=star(states,k2,dt/2);k3=rhs(s3)
        s4=star(states,k3,dt);k4=rhs(s4)
        out+=dt/6*(read(*s1)+2*read(*s2)+2*read(*s3)+read(*s4))
        states=tuple(y+dt/6*(l+2*m+2*n+k) for y,l,m,n,k in zip(states,k1,k2,k3,k4))
    return states,out

def run(g,D,R,d,phase):
    x,v,H,base,rd,rr,_=p.setup(g,d,D,R,phase)
    ac=a.Accounting(g,H,base,rd,rr)
    ini=(ac.B,ac.U,x,v)
    b,w=jet(g,*ini)
    qo=np.zeros_like(g.lap(ac.B[...,0]))
    zer=(qo,)*4
    read=readout(g,d)
    one,eone=segment(g,ac,d,b,w,SEQ,zer,read)
    first,s0=segment(g,ac,d,b,w,SEQ[:3],zer,read)
    recenter=evalu(b,w,.02)
    b2,w2=jet(g,*recenter)
    local=evalu(b2,w2,0.)
    jumps=tuple(np.linalg.norm(u-v,axis=-1) for u,v in zip(local,recenter))
    assert max(np.max(q) for q in jumps)<2e-15
    s0=tuple(e+j for e,j in zip(s0,jumps))
    second,esplit=segment(g,ac,d,b2,w2,(.01,.02),s0,read)
    _,c=rk(g,ini,read,.001)
    ss,fi=rk(g,ini,read,.0005)
    def summarize(rec,final,env):
        sig=np.sum([r["flujo"] for r in rec],axis=0)
        en=np.sum([r["cota"] for r in rec],axis=0)
        dist=np.abs(sig-fi)
        assert np.all(dist<=en+1e-22)
        state_dist=[np.linalg.norm(q-w,axis=-1) for q,w in zip(ss,final)]
        assert all(np.all(dist<=d+2e-12) for dist,d in zip(state_dist,env))
        return dict(registros=rec,flujo=sig.tolist(),cota=en.tolist(),
                    discrepancia_rk=dist.tolist(),distancia_max_estado=[float(np.max(q)) for q in state_dist],
                    cota_final_estado=[float(np.max(u)) for u in env])
    return dict(tramo_unico=summarize(one,evalu(b,w,.04),eone),
                reinicio=summarize(first+second,evalu(b2,w2,.02),esplit),
                error_heredado=[float(np.max(u)) for u in s0],rk=[c.tolist(),fi.tolist()])

def main():
    ct=control();z.control();r.control()
    assert hashlib.sha256((OLD/"resultado.json.gz").read_bytes()).hexdigest()==SHA
    dep=json.loads((RES/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(rel):return p.by.State(p.by.ROOT/rel,dep[rel])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    rows=[]
    g=p.by.Cylinder(160,224,.5)
    for c in ("gota_a010","gemelo"):
        D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{c}/tau300.npz")
        for ph in (1,-1):
            rows.append(dict(caso=c,fase=ph,**run(g,D,R,80,ph)))
            print(c,ph,flush=True)
    coeff=[.5*q["fase"]*(1 if q["caso"]=="gota_a010" else -1) for q in rows]
    base=json.loads(gzip.decompress((RES/"propagacion_local_chi_20261202/resultado.json.gz").read_bytes()))
    archive=next(q for q in base["contrastes"] if q["d"]==80 and q["malla"]==.5)
    time=np.array(base["ventanas"])
    old=np.einsum("i,ijk->jk",np.diff(np.r_[0.,time])/time,archive["cota_esferas"])
    out={k:{n:np.einsum("i,ijk->jk",coeff if n=="flujo" else np.abs(coeff),[q[k][n] for q in rows]).tolist() for n in ("flujo","cota")}
         for k in ("tramo_unico","reinicio")}
    rd=np.einsum("i,ijkl->jkl",coeff,[q["rk"] for q in rows])
    result=dict(antecedente_sha256_gzip=SHA,d=80,malla=.5,particion=SEQ,control_transporte=ct,canales=["E","Q"],
                superficies=["donante_r60","receptora_r40"],cota_ponderada_archivo=old.tolist(),casos=rows,
                contraste=out,rk_contraste=rd.tolist(),rk_pasos=[.001,.0005],resto_finito=False,piloto=False)
    (HERE/"resultado.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
