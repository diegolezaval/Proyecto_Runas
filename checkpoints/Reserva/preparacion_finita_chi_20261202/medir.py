"""Finite preparation remainder on the existing short-window semi-discrete model."""
import hashlib,importlib.util,json
from pathlib import Path
import numpy as np
from numpy.polynomial import polynomial as P
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"propagacion_local_chi_20261202"
ss=importlib.util.spec_from_file_location("prop",OLD/"acotar.py")
z=importlib.util.module_from_spec(ss);ss.loader.exec_module(z)
a,p,r,m=z.a,z.p,z.r,z.m
SHA="a9e1663e2062345f472938131da496e8bd43953fe0e3ec61dd04ffbba0040e45"
SPHERE=(256,512,1024)
TOTAL=.01
REST=.001

def readout(g,d,b,x,env,t):
    e,ev,xe,xev,w,wv=env
    ts=t/r.T
    def trace(Y,O):return np.stack([O@y.reshape(-1,3) for y in Y])
    def normtr(Y):return P.polyval(ts,np.linalg.norm(Y,axis=-1))
    half,weights=np.polynomial.legendre.leggauss(4)
    results=[]
    for rad,center in ((60.,-d/2),(40.,d/2)):
        bounds=[];fl=[]
        for n in SPHERE:
            mu,wt=p.roots_legendre(n); wt*=2*np.pi*rad**2
            op,dop=p.stencil(g,rad*np.sqrt(1-mu*mu),center+rad*mu,mu)
            B=trace(b,op);Bn=trace(b,dop);X=trace(x,op);Xn=trace(x,dop)
            U=P.polyder(B,axis=0)/r.T;V=P.polyder(X,axis=0)/r.T
            def point(s):
                B0,Bg,X0,Xg,U0,V0=[P.polyval(s,v) for v in (B,Bn,X,Xn,U,V)]
                return np.array([-wt@(a.dot(V0,Bg)+a.dot(U0,Xg)),-wt@(a.wedge(X0,Bg)+a.wedge(B0,Xg))])
            fl.append((t/2*np.einsum("i,ij->j",weights,[point(ts*(h+1)/2) for h in half])).tolist())
            op=abs(op);dop=abs(dop)
            f=lambda op,x:op@x.ravel()
            bb,bg,bu=normtr(B)+f(op,e),normtr(Bn)+f(dop,e),normtr(U)+f(op,ev)
            dr,dg,dv=f(op,w),f(dop,w),f(op,wv)
            xx,xg,xv=normtr(X)+f(op,xe)+dr,normtr(Xn)+f(dop,xe)+dg,normtr(V)+f(op,xev)+dv
            # Linear observable acting on the remainder plus the direct quadratic flux.
            lin_E,lin_Q=dv*bg+bu*dg,dr*bg+bb*dg
            q_E,q_Q=xv*xg,xx*xg
            bounds.append((t*np.array([[wt@lin_E,wt@lin_Q],[wt@q_E,wt@q_Q]])).tolist())
        results.append(dict(resto_y_cuadratico=bounds,flujos_referencia=fl))
    return results

def remainder_bound(g,d,b,x,e,ev,xe,xev,t):
    ts=t/r.T
    larger=b.copy(); larger[0]=np.abs(larger[0])+TOTAL
    H,K=z.h_envelope(larger,ts)
    A,lam=z.positive(g,H)
    xabs=r.enclosure(x,ts)+xe
    force=.5*K*xabs*xabs
    w,wv,tail=z.series(A,lam,force,t)
    assert np.max(w)<REST
    assert np.max(e+xabs+w)<TOTAL
    return dict(s=t,max_d=float(np.max(w)),max_d_dot=float(np.max(wv)),tubo=float(np.max(e+xabs+w)),
                forzante=float(np.max(force)),cola=float(tail),
                medidas=readout(g,d,b,x,(e,ev,xe,xev,w,wv),t))

def run(g,D,R,d,ph):
    x0,v,H,base,rd,rr,_=p.setup(g,d,D,R,ph)
    ac=a.Accounting(g,H,base,rd,rr); B,U=ac.B,ac.U;T=r.T
    b=np.stack((B,T*U,T**2*ac.F/2,T**3*p.action(g,H,U)/6))
    x=np.stack((x0,T*v,T**2*p.action(g,H,x0)/2,T**3*(p.action(g,H,v)+p.action(g,ac.Hd,x0)-ac.lap(x0))/6))
    rb,rx=r.force_residual(ac,b,x)
    result=[]
    for t in r.WINDOWS:
        ts=t/T
        H,L=z.h_envelope(b,ts); A,lam=z.positive(g,H)
        e,ev,_=z.series(A,lam,r.enclosure(rb,ts),t); assert np.max(e)<z.EPS
        xe,xev,_=z.series(A,lam,r.enclosure(rx,ts)+L*r.enclosure(x,ts)*e,t)
        result.append(remainder_bound(g,d,b,x,e,ev,xe,xev,t))
    return result

def nonlinear_control():
    rng=np.random.default_rng(122)
    B=rng.uniform(-.1,.1,size=(1,5,7,3))
    x=rng.uniform(-.003,.003,size=B.shape)
    G,Hx=r.pot(B,x)
    Gp,_=r.pot(B+x,x)
    error=np.linalg.norm(Gp[0]-G[0]-Hx[0],axis=-1)
    tube=np.abs(B)+np.abs(x)
    _,K=z.h_envelope(tube,0.)
    bound=.5*K*np.sum(x[0]**2,axis=-1)
    assert np.all(error<=bound)
    return float(np.max(error/bound))

def main():
    z.control();r.control(); ratio=nonlinear_control()
    assert hashlib.sha256((OLD/"resultado.json.gz").read_bytes()).hexdigest()==SHA
    dep=json.loads((HERE.parent/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(rel):return p.by.State(p.by.ROOT/rel,dep[rel])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    rows=[]
    for c in ("gota_a010","gemelo"):
      D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{c}/tau300.npz")
      for d in (80,100,120):
       for ph in (1,-1):
        for dx in ([1.,.5] if d==80 else [.5]):
            g=p.by.Cylinder(160,224,dx)
            rows.append(dict(d=d,malla=dx,caso=c,fase=ph,ventanas=run(g,D,R,d,ph)))
            print(c,d,ph,dx,flush=True)
    cons=[]
    for d,dx in sorted({(q["d"],q["malla"]) for q in rows}):
        fam=[q for q in rows if (q["d"],q["malla"])==(d,dx)]
        mix=[.5*q["fase"]*(1 if q["caso"]=="gota_a010" else -1) for q in fam]
        f=lambda key:np.asarray([[[s[key] for s in w["medidas"]] for w in q["ventanas"]] for q in fam])
        f0=f("flujos_referencia"); fb=f("resto_y_cuadratico")
        cons.append(dict(d=d,malla=dx,flujo=np.einsum("i,ijklm->jklm",mix,f0).tolist(),
            cota=(.5*np.sum(fb,axis=0)).tolist()))
    result=dict(antecedente_sha256_gzip=SHA,nodos_angulo=SPHERE,ventanas=r.WINDOWS,
      canales=["E","Q"],superficies=["donante_r60","receptora_r40"],componentes=["resto_dinamico","termino_cuadratico"],
      control_max_fraccion_de_cota=ratio,radio_total=TOTAL,radio_resto=REST,alcance="semidiscreto, traza fija; comparación numérica de cuadraturas, no cota espacial",
      piloto=False,casos=rows,contrastes=cons)
    (HERE/"resultado.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
