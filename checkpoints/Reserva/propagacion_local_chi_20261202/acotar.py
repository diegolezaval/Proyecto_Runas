"""Bounds in exact arithmetic for the semi-discrete base/tangent and discrete sphere traces."""
import hashlib, importlib.util, json
from pathlib import Path
import numpy as np
from numpy.polynomial import polynomial as P
from scipy.linalg import expm
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"referencia_variable_chi_20261201"
s=importlib.util.spec_from_file_location("referencia",PREV/"medir.py")
r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
a,p,m=r.a,r.p,r.m
EPS=.001
N=32
SHA="a7215b95d44bd4a1021a97091d66473379c3cab1279130fad9bae963a604e2e0"

def h_envelope(B,u):
    x,y,z=np.moveaxis(P.polyval(u,np.abs(B))+EPS,-1,0)
    c=m.trilinear+m.mixed*z
    K=m.mass2+m.quartic*(x*x+y*y)+m.trilinear*z+.5*m.mixed*z*z
    H1=K+2*m.quartic*x*x; H2=K+2*m.quartic*y*y
    H3=m.mediator**2+.5*m.mixed*(x*x+y*y)
    h=np.sqrt(H1**2+H2**2+H3**2+2*((2*m.quartic*x*y)**2+(c*x)**2+(c*y)**2))
    # Frobenius tensor norm of the gradient of the symmetric Hessian.
    L=np.sqrt(48*m.quartic**2*(x*x+y*y)+6*c*c+3*m.mixed**2*(x*x+y*y))
    return h,L

def positive(g,H):
    h2=g.dx**2
    diag=np.full_like(H,4/h2)
    diag[-1]+=(1+.5/(len(g.r)-.5))/h2
    diag[:,0]+=1/h2;diag[:,-1]+=1/h2
    # Apply |L| directly by changing only its diagonal sign.
    def op(v):
        return np.maximum(0,g.lap(v)+(2*diag+H)*v)
    return op,float(np.max(op(np.ones_like(H))))

def series(A,lam,rho,t):
    z=t*rho
    q=z*t/2
    v=z.copy();x=q.copy()
    for k in range(1,N+1):
        z=A(z)*(t*t/((2*k)*(2*k+1)))
        q=z*(t/(2*k+2))
        v+=z;x+=q
    ratio=lam*t*t/((2*N+2)*(2*N+3))
    assert ratio<1
    tail=ratio/(1-ratio)*np.max(z)
    # Uniform scalar bound for the remaining terms, also when radius reaches many cells.
    return x+tail*t/(2*N+4),v+tail,tail

def trace(g,d,b,x,errs,t):
    ex,ev,tx,tv=errs
    u=t/r.T
    ans=[]
    for radius,z0 in ((60.,-d/2),(40.,d/2)):
        mu,w=p.roots_legendre(512); w*=2*np.pi*radius**2
        op,bn=p.stencil(g,radius*np.sqrt(1-mu**2),z0+radius*mu,mu)
        op_abs=abs(op);bn_abs=abs(bn)
        eB,eU,eBn=op_abs@ex.ravel(),op_abs@ev.ravel(),bn_abs@ex.ravel()
        eX,eV,eXn=op_abs@tx.ravel(),op_abs@tv.ravel(),bn_abs@tx.ravel()
        def tracenorm(y,O):
            return P.polyval(u,np.stack([np.linalg.norm(O@q.reshape(-1,3),axis=-1) for q in y]))
        B,X=tracenorm(b,op),tracenorm(x,op)
        Bn,Xn=tracenorm(b,bn),tracenorm(x,bn)
        U=tracenorm(P.polyder(b,axis=0)/r.T,op); V=tracenorm(P.polyder(x,axis=0)/r.T,op)
        def prod(A,B,ea,eb):return ea*(B+eb)+A*eb
        E=prod(V,Bn,eV,eBn)+prod(U,Xn,eU,eXn)
        Q=prod(X,Bn,eX,eBn)+prod(B,Xn,eB,eXn)
        ans.append([t*(w@E),t*(w@Q)])
    return ans

def run(g,D,R,d,phase):
    x0,v,H,base,rd,rr,_=p.setup(g,d,D,R,phase)
    ac=a.Accounting(g,H,base,rd,rr);B,U=ac.B,ac.U;T=r.T
    b=np.stack((B,T*U,T**2*ac.F/2,T**3*p.action(g,H,U)/6))
    x=np.stack((x0,T*v,T**2*p.action(g,H,x0)/2,
         T**3*(p.action(g,H,v)+p.action(g,ac.Hd,x0)-ac.lap(x0))/6))
    rb,rx=r.force_residual(ac,b,x)
    for i in (0,1):
        assert np.max(abs(rb[i]))<2e-12 and np.max(abs(rx[i]))<2e-12
    results=[]
    for t in r.WINDOWS:
        u=t/T
        H,L=h_envelope(b,u)
        A,lam=positive(g,H)
        e,ev,tail=series(A,lam,r.enclosure(rb,u),t)
        assert np.max(e)<EPS
        coupling=L*r.enclosure(x,u)*e
        rxabs=r.enclosure(rx,u)
        z,zv,ztail=series(A,lam,rxabs,t)
        cz,czv,ctail=series(A,lam,coupling,t)
        err=np.asarray(trace(g,d,b,x,(e,ev,z+cz,zv+czv),t))
        base_part=np.asarray(trace(g,d,b,x,(e,ev,cz,czv),t))
        tan_part=np.asarray(trace(g,d,b,x,(0*e,0*ev,z,zv),t))
        assert np.all(err+1e-300>=np.maximum(base_part,tan_part)*(1-1e-14))
        results.append(dict(s=t,cota_esferas=err.tolist(),solo_base=base_part.tolist(),solo_tangente=tan_part.tolist(),
             estado=[float(np.max(i)) for i in (e,ev,z,zv,cz,czv)],
             norma_inf_mayorante=lam,colas=[tail,ztail,ctail]))
    return results

def control():
    g=p.by.Cylinder(2,2,1.)
    z=np.zeros((len(g.r),len(g.z))); n=z.size
    ar=np.arange(n).reshape(z.shape)/10
    lap=np.column_stack([g.lap(e.reshape(z.shape)).ravel() for e in np.eye(n)])
    F=lap-np.diag(ar.ravel())
    pos,lam=positive(g,ar)
    for u in np.eye(n):
        np.testing.assert_allclose(pos(u.reshape(z.shape)).ravel(),np.abs(F)@u,rtol=1e-13,atol=1e-14)
    np.testing.assert_allclose(lam,np.linalg.norm(F,np.inf))
    force=np.cos(np.arange(n)); zeros=np.zeros_like(lap)
    mat=np.block([[zeros,np.eye(n),np.zeros((n,1))],[F,zeros,force[:,None]],[np.zeros((1,2*n+1))]])
    t=.4;exact=(expm(t*mat)@np.eye(2*n+1)[-1])[:-1]
    ep,ev,tail=series(pos,lam,np.abs(force.reshape(z.shape)),t)
    assert np.all(np.r_[ep.ravel(),ev.ravel()]>=abs(exact))
    return {"puntos":n,"tiempo":t,"exceso_max":float(np.max(np.r_[ep.ravel(),ev.ravel()]-abs(exact))),"cola":tail}

def main():
    ctrl=control()
    assert hashlib.sha256((PREV/"resultado.json.gz").read_bytes()).hexdigest()==SHA
    dep=json.loads((HERE.parent/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(rel):return p.by.State(p.by.ROOT/rel,dep[rel])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    rows=[]
    for c in ("gota_a010","gemelo"):
      D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{c}/tau300.npz")
      for d in (80,100,120):
       for phi in (1,-1):
        for dx in ([1.,.5] if d==80 else [.5]):
            g=p.by.Cylinder(160,224,dx)
            rows.append(dict(d=d,malla=dx,caso=c,fase=phi,ventanas=run(g,D,R,d,phi)))
            print(c,d,phi,dx,flush=True)
    contrasts=[]
    for d,dx in sorted({(c["d"],c["malla"]) for c in rows}):
        fam=[c for c in rows if (c["d"],c["malla"])==(d,dx)]
        assert len(fam)==4
        bound={key:(.5*np.sum([[w[key] for w in x["ventanas"]] for x in fam],axis=0)).tolist()
             for key in ("cota_esferas","solo_base","solo_tangente")}
        contrasts.append(dict(d=d,malla=dx,**bound))
    result=dict(antecedente_sha256_gzip=SHA,orden_serie=N,radio_bootstrap=EPS,control=ctrl,ventanas=r.WINDOWS,
      canales=["E","Q"],superficies=["donante_r60","receptora_r40"],alcance="referencia base+tangente semidiscreta y funcional de traza numérica, sin aritmética dirigida ni cota de continuidad",
      piloto=False,casos=rows,contrastes=contrasts)
    (HERE/"resultado.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
