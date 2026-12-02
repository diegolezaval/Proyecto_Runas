"""One source-origin attribution at the fixed prepared-contact restart."""
import gzip,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
from numpy.polynomial import polynomial as P
HERE=Path(__file__).resolve().parent
RES=HERE.parent
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    x=importlib.util.module_from_spec(spec);spec.loader.exec_module(x);return x
sg=load("masas_signadas",RES/"oscilador_signado_chi_20261202/comparar.py")
q,p,a,r,z=sg.q,sg.p,sg.a,sg.r,sg.z
PAN=sg.PAN
PROTO="08bf4b415945db4339d2b8ddcf80ec57d65c7701b09ef08218905def87e8699e"
PREV="7d4003c57fa5501785edf5746790572db260f81e8ad30a3639fdca73a4c9a9bc"
NAMES=("nucleo_donante","nucleo_receptor","resto","empalme")

def advance(op,norm,p0,v0,forcing):
    pos,vel,fs=[],[],[]
    for i,t in enumerate(PAN):
        t0=PAN[i-1] if i else 0.
        dt=t-t0
        w=sg.weights(0,dt); beta=float(np.max(w*norm)); assert beta<1
        u=p0+np.minimum(t,1/sg.OMEGA)*v0+w*forcing[i]
        du=np.minimum(t*sg.OMEGA**2,sg.OMEGA)*p0+v0
        for j,f in enumerate(fs):
            lo=PAN[j-1] if j else 0.
            u+=sg.weights(t-PAN[j],t-lo)*f
            du+=(PAN[j]-lo)*f
        term=u;V=u.copy()
        for _ in range(18):
            term=w*op(term);V+=term
        V+=beta/(1-beta)*np.max(term)
        f=op(V)+forcing[i]
        pos.append(V);vel.append(du+dt*f);fs.append(f)
    return np.stack((pos,vel),axis=1)

def make_solver(g,ac,b,x):
    rb,rx=r.force_residual(ac,b,x)
    assert max(np.max(abs(R[:2])) for R in (rb,rx))<2e-12
    op,L,row=sg.operator(g,b)
    bforce=[sg.vector_envelope(rb,t) for t in PAN]
    xforce=[sg.vector_envelope(rx,t) for t in PAN]
    mix=[(L*r.enclosure(x,t/r.T))[...,None] for t in PAN]
    def solve(mask,incoming):
        bp=advance(op,row,*incoming[:2],[v*mask for v in bforce])
        # A linear positive bound for the coupling due to this origin:
        # ||e||_2 <= sum over component envelopes.
        src=[v*mask+k*bp[i,0].sum(axis=-1,keepdims=True) for i,(v,k) in enumerate(zip(xforce,mix))]
        xp=advance(op,row,*incoming[2:],src)
        return np.concatenate((bp,xp),axis=1)
    return solve

def weights(g,d,b,x):
    entries=[]
    for R,zc in ((60.,-d/2),(40.,d/2)):
        mu,w=p.roots_legendre(512)
        A,N=p.stencil(g,R*np.sqrt(1-mu*mu),zc+R*mu,mu)
        def op(O,Y):return np.stack([O@y.reshape(-1,3) for y in Y])
        f=(op(A,b),op(N,b),op(A,P.polyder(b,axis=0))/r.T,
           op(A,x),op(N,x),op(A,P.polyder(x,axis=0))/r.T)
        entries.append((abs(A),abs(N),w*2*np.pi*R**2,[np.abs(y) for y in f]))
    return entries

def traces(entries,t,states):
    L=[];Q=[]
    for A,N,w,fields in entries:
        B,Bn,U,X,Xn,V=(P.polyval(t/r.T,y) for y in fields)
        arr=[]
        for e,u,x,v in states:
            f=lambda O,y:O@y.reshape(-1,3)
            arr.append((f(A,e),f(N,e),f(A,u),f(A,x),f(N,x),f(A,v)))
        def charge(x,y):return x[:,0]*y[:,1]+x[:,1]*y[:,0]
        def pair(E,Q):return np.array([w@E,w@Q])
        linear=[];quad=[]
        for e,en,ey,x,xn,xy in arr:
            linear.append(pair(a.dot(xy,Bn)+a.dot(V,en)+a.dot(ey,Xn)+a.dot(U,xn),
                  charge(x,Bn)+charge(X,en)+charge(e,Xn)+charge(B,xn)))
            quad.append([pair(a.dot(xy,jn)+a.dot(ey,kn),charge(x,jn)+charge(e,kn))
                    for j,jn,jy,k,kn,ky in arr])
        L.append(linear);Q.append(quad)
    return np.moveaxis(L,0,-2),np.moveaxis(Q,0,-2)

def aggregate(g,d,b,x,groups,unmasked):
    l=np.zeros((len(groups),2,2)); quad=np.zeros((len(groups),len(groups),2,2))
    lu=np.zeros((2,2));qu=np.zeros((2,2))
    entries=weights(g,d,b,x)
    for i,t in enumerate(PAN):
        dt=t-(PAN[i-1] if i else 0.)
        xs=[v[i] for v in groups]
        tube=np.max(np.linalg.norm(sum(v[0] for v in xs),axis=-1))
        assert tube<z.EPS and np.max(np.linalg.norm(unmasked[i,0],axis=-1))<z.EPS
        l1,q1=traces(entries,t,xs)
        l2,q2=traces(entries,t,[unmasked[i]])
        l+=dt*l1;quad+=dt*q1
        lu+=dt*l2[0];qu+=dt*q2[0,0]
    full=l.sum(axis=0)+quad.sum(axis=(0,1))
    direct=lu+qu
    np.testing.assert_allclose(full,direct,rtol=1e-10,atol=1e-28)
    return dict(lineal=l.tolist(),cuadratico_ordenado=quad.tolist(),conjunta=full.tolist(),sin_mascaras=direct.tolist())

def run(g,D,R,phase):
    x,v,H,base,rd,rr,_=p.setup(g,80,D,R,phase)
    ac=a.Accounting(g,H,base,rd,rr)
    A=rd<=12;B=rr<=12
    assert not np.any(A&B)
    masks=[A[...,None],B[...,None],(~(A|B))[...,None]]
    assert np.all(sum(m.astype(int) for m in masks)==1)
    ini=(ac.B,ac.U,x,v); b,h=q.jet(g,*ini)
    zero=np.zeros_like(np.stack(ini))
    solve=make_solver(g,ac,b,h)
    first=[solve(mask,zero) for mask in masks]
    un=solve(1.,zero)
    start=q.evalu(b,h,.02)
    b2,h2=q.jet(g,*start)
    jumps=np.abs(np.asarray(q.evalu(b2,h2,0.))-np.asarray(start))
    assert np.max(jumps)<2e-15
    dacc=max(np.max(np.abs(P.polyval(.02/r.T,P.polyder(X,2,axis=0))-
                    P.polyval(0.,P.polyder(Y,2,axis=0))))/r.T**2 for X,Y in ((b,b2),(h,h2)))
    sol=make_solver(g,ac,b2,h2)
    inherited=[sol(0.,v[-1]) for v in first]
    new=[sol(mask,zero) for mask in masks]
    stitch=sol(0.,jumps)
    check=sol(1.,un[-1]+jumps)
    hand=np.array([np.max(j,axis=(0,1)).tolist() for j in jumps])
    result=dict(celdas=[int(v.sum()) for v in masks],empalme_saltos_max=hand.tolist(),salto_aceleracion_max=float(dacc),
               primero=aggregate(g,80,b,h,first,un),
               segundo=aggregate(g,80,b2,h2,[a+b for a,b in zip(inherited,new)]+[stitch],check),
               seg_desglose=aggregate(g,80,b2,h2,inherited+new+[stitch],check))
    return result

def main():
    assert hashlib.sha256((HERE/"PROTOCOLO.md").read_bytes()).hexdigest()==PROTO
    assert hashlib.sha256((RES/"oscilador_signado_chi_20261202/resultado.json.gz").read_bytes()).hexdigest()==PREV
    sg.control()
    dep=json.loads((RES/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(rel):return p.by.State(p.by.ROOT/rel,dep[rel])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    g=p.by.Cylinder(160,224,.5);rows=[]
    for c in ("gota_a010","gemelo"):
        D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{c}/tau300.npz")
        for ph in (1,-1):
            rows.append(dict(caso=c,fase=ph,**run(g,D,R,ph)))
            print(c,ph,flush=True)
    def sm(key,n):return .5*np.sum([x[key][n] for x in rows],axis=0)
    l=sm("segundo","lineal");l[:3]+=sm("primero","lineal")
    M=sm("segundo","cuadratico_ordenado");M[:3,:3]+=sm("primero","cuadratico_ordenado")
    single=np.stack([l[i]+M[i,i] for i in range(4)])
    cross=sum(M[i,j] for i in range(4) for j in range(4) if i!=j)
    total=single.sum(axis=0)+cross
    nomask=sm("primero","sin_mascaras")+sm("segundo","sin_mascaras")
    np.testing.assert_allclose(total,nomask,rtol=1e-10,atol=1e-28)
    c=dict(presupuesto_individual=single.tolist(),lineal=l.tolist(),matriz_cuadratica_ordenada=M.tolist(),
           cruzados=cross.tolist(),conjunta=total.tolist(),sin_mascaras=nomask.tolist())
    out=dict(protocolo_sha256=PROTO,antecedente_sha256_gzip=PREV,d=80,malla=.5,s_final=.04,
             superficies=["donante_r60","receptora_r40"],canales=["E","Q"],orden_origenes=NAMES,
             orden_desglose_segundo=["donante_heredado","receptor_heredado","resto_heredado",
                  "donante_nuevo","receptor_nuevo","resto_nuevo","empalme"],
             contraste=c,casos=rows,piloto=False,envolvente_posterior=False)
    (HERE/"resultado.json").write_text(json.dumps(out,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
