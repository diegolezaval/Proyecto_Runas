"""Short polynomial reference and residual envelopes; not an evolved M2 pilot."""
import hashlib,importlib.util,json
from pathlib import Path
import numpy as np
from numpy.polynomial import polynomial as P
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"balance_chi_congelado_20261201"
sp=importlib.util.spec_from_file_location("balance",OLD/"auditar.py")
a=importlib.util.module_from_spec(sp);sp.loader.exec_module(a)
p=a.p;m=a.m
T=.04
WINDOWS=(.005,.01,.02,.04)

def mul(x,y):
    z=np.zeros((len(x)+len(y)-1,*x.shape[1:]))
    for i,xi in enumerate(x):
        for j,yj in enumerate(y):z[i+j]+=xi*yj
    return z

def add(x,y):
    z=np.zeros((max(len(x),len(y)),*x.shape[1:]))
    z[:len(x)]+=x;z[:len(y)]+=y
    return z

def const(v,shape):return np.full((1,*shape),v)

def pot(b,x):
    u,v,z=np.moveaxis(b,-1,0)
    r,s,y=np.moveaxis(x,-1,0)
    U=lambda n:const(n,u.shape[1:])
    dens=.5*add(mul(u,u),mul(v,v))
    ds=add(mul(u,r),mul(v,s))
    K=add(add(add(U(m.mass2),2*m.quartic*dens),m.trilinear*z),.5*m.mixed*mul(z,z))
    C=add(U(m.trilinear),m.mixed*z)
    W=add(U(m.mediator**2),m.mixed*dens)
    dK=add(2*m.quartic*ds,mul(C,y))
    G=np.stack([mul(K,u),mul(K,v),add(mul(W,z),m.trilinear*dens)],axis=-1)
    # G for neutral component has lower degree; pad to expected cubic degree.
    dG=np.stack([add(mul(K,r),mul(dK,u)),add(mul(K,s),mul(dK,v)),
                 add(mul(W,y),mul(C,ds))],axis=-1)
    return G,dG

def force_residual(ac,b,x):
    G,J=pot(b,x)
    def coeff(y,field):
        return add(add(P.polyder(y,2,axis=0)/T**2,-np.stack([ac.lap(u) for u in y])),field)
    return coeff(b,G),coeff(x,J)

def norms(q,w):
    mag=np.sqrt(np.sum(q*q,axis=-1))
    return np.array([np.max(mag),np.sqrt(np.sum(w*mag*mag))])

def enclosure(q,ts):
    return sum(np.linalg.norm(ci,axis=-1)*ts**i for i,ci in enumerate(q))

def projections(ac,b,x,Rbase,Rtan,d):
    surf=[]
    for radius,center in ((60.,-d/2),(40.,d/2)):
        mu,w=p.roots_legendre(512)
        op,dop=p.stencil(ac.g,radius*np.sqrt(1-mu*mu),center+radius*mu,mu)
        def trace(Y,op):return np.stack([op@y.reshape(-1,3) for y in Y])
        surf.append((trace(b,op),trace(b,dop),trace(x,op),trace(x,dop),w*2*np.pi*radius*radius))
    def flux(u,data):
        b,bn,x,xn,w=data
        B=P.polyval(u,b);Bn=P.polyval(u,bn)
        X=P.polyval(u,x);Xn=P.polyval(u,xn)
        U=P.polyval(u,P.polyder(b,axis=0))/T
        V=P.polyval(u,P.polyder(x,axis=0))/T
        return [-w@(a.dot(V,Bn)+a.dot(U,Xn)), -w@(a.wedge(X,Bn)+a.wedge(B,Xn))]
    B= b;X=x
    def osc(t):
        u=t/T
        B0=P.polyval(u,B);X0=P.polyval(u,X)
        U=P.polyval(u,P.polyder(B,axis=0))/T
        V=P.polyval(u,P.polyder(X,axis=0))/T
        R=P.polyval(u,Rbase);r=P.polyval(u,Rtan)
        source=ac.sum_(ac.w[...,None]*np.stack((a.dot(V,R)+a.dot(U,r),a.wedge(X0,R)+a.wedge(B0,r)),axis=-1))
        return np.stack((source,np.asarray([flux(u,t) for t in surf])))
    nodes,w=np.polynomial.legendre.leggauss(7)
    vals=[]
    for t in WINDOWS:
        out=np.einsum("i,ijkl->jkl",w,np.stack([osc(t*(n+1)/2) for n in nodes]))*(t/2)
        vals.append(out.tolist())
    return vals

def one(g,D,R,d,phase):
    x0,v0,H,base,rd,rr,el=p.setup(g,d,D,R,phase)
    ac=a.Accounting(g,H,base,rd,rr)
    B,U=ac.B,ac.U
    F=ac.F;K=p.action(g,H,U)
    A=p.action(g,H,x0)
    Kx=p.action(g,H,v0)+(p.action(g,ac.Hd,x0)-ac.lap(x0))
    builders={
        "deriva_lineal":(np.stack((B,T*U,np.zeros_like(B),np.zeros_like(B))),
                        np.stack((x0,T*v0,T*T*A/2,T**3*p.action(g,H,v0)/6))),
        "local_cubica":(np.stack((B,T*U,T*T*F/2,T**3*K/6)),
                        np.stack((x0,T*v0,T*T*A/2,T**3*Kx/6)))}
    results={}
    for mode,(b,x) in builders.items():
        Rb,Rx=force_residual(ac,b,x)
        if mode=="local_cubica":
            for i,atol in ((0,2e-12),(1,2e-12)):
                assert np.max(abs(Rb[i]))<atol and np.max(abs(Rx[i]))<atol, (i, np.max(abs(Rb[i])), np.max(abs(Rx[i])))
        table=[]
        for t in WINDOWS:
            q=t/T
            env=np.stack([enclosure(Rb,q),enclosure(Rx,q)])
            inf=np.max(env,axis=(1,2))
            l2=np.sqrt(np.sum(ac.w*env*env,axis=(1,2)))
            vals=np.stack([norms(P.polyval(q,v),ac.w) for v in (Rb,Rx)])
            assert np.all(vals<=np.stack((inf,l2),axis=1)*(1+1e-12)+1e-100)
            table.append(dict(s=t,envolvente=np.stack((inf,l2),axis=1).tolist(),extremo=vals.tolist()))
        both=np.array(projections(ac,b,x,Rb,Rx,d))
        results[mode]=dict(residuos=table,fuentes_integradas=both[:,0].tolist(),flujos_integrados=both[:,1].tolist())
    return results

def control():
    rng=np.random.default_rng(4428)
    b=rng.uniform(-.01,.01,(4,2,3,3))
    x=rng.uniform(-.01,.01,b.shape)
    u=.19
    G,H=pot(b,x)
    def gv(b):
        q,r,z=np.moveaxis(b,-1,0)
        s=.5*(q*q+r*r)
        K=m.mass2+2*m.quartic*s+m.trilinear*z+.5*m.mixed*z*z
        return np.stack((K*q,K*r,(m.mediator**2+m.mixed*s)*z+m.trilinear*s),axis=-1)
    bu=P.polyval(u,b);xu=P.polyval(u,x)
    np.testing.assert_allclose(P.polyval(u,G),gv(bu),rtol=1e-13,atol=1e-15)
    e=1e-5
    np.testing.assert_allclose(P.polyval(u,H),(gv(bu+e*xu)-gv(bu-e*xu))/(2*e),rtol=1e-8,atol=1e-9)

def main():
    control()
    expected="9e14be959aa2e870e5e7f735dbe5e7f378ee0fcafcda64453241cea3dd9c7a52"
    assert hashlib.sha256((OLD/"resultado.json.gz").read_bytes()).hexdigest()==expected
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
                    rows.append(dict(d=d,malla=dx,caso=c,fase=phi,referencias=one(g,D,R,d,phi)))
                    print(c,d,phi,dx,flush=True)
    contrasts=[]
    for d,dx in sorted({(r["d"],r["malla"]) for r in rows}):
        group=[r for r in rows if (r["d"],r["malla"])==(d,dx)]
        assert len(group)==4
        mix=[.5*r["fase"]*(1 if r["caso"]=="gota_a010" else -1) for r in group]
        contrast={k:np.einsum("i,ijkl->jkl",mix,[r["referencias"][k]["fuentes_integradas"] for r in group]).tolist()
                  for k in ("deriva_lineal","local_cubica")}
        fc={k:np.einsum("i,ijkl->jkl",mix,[r["referencias"][k]["flujos_integrados"] for r in group]).tolist()
                  for k in ("deriva_lineal","local_cubica")}
        contrasts.append(dict(d=d,malla=dx,fuentes=contrast,flujos=fc))
    result=dict(antecedente_sha256_gzip=expected,ventanas=WINDOWS,normas=["max_celda","L2_pesada"],residuos=["base","tangente"],
        medidas=["E","Q"],superficies=["donante_r60","receptora_r40"],m2_evolucionado=False,piloto=False,cota_de_flujo=False,casos=rows,contrastes=contrasts)
    (HERE/"resultado.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
