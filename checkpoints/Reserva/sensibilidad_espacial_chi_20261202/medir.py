"""Compare mesh and independent trace at the same geometry and times."""
import hashlib,importlib.util,json
from pathlib import Path
import numpy as np
from numpy.polynomial import polynomial as P
from scipy.sparse import csr_matrix
HERE=Path(__file__).resolve().parent
PRE=HERE.parent/"preparacion_finita_chi_20261202"
s=importlib.util.spec_from_file_location("finita",PRE/"medir.py")
f=importlib.util.module_from_spec(s);s.loader.exec_module(f)
a,p,r,m=f.a,f.p,f.r,f.m
SHA="3e4661d06e2129c44bb8f7322e35c47698e6f51e47bc555290ce7acd5b27e4dc"

def segmented(g,R,z0,n):
    # Cells for centered interpolation have their boundaries at the data abscissae.
    rv=g.r[:,0]; rv=rv[(rv>0)&(rv<R)]
    positive=np.sqrt(1-(rv/R)**2)
    axial=(g.z-z0)/R
    b=np.unique(np.r_[-1.,-positive,0.,positive,axial[(axial>-1)&(axial<1)],1.])
    q,w=p.roots_legendre(n)
    width=np.diff(b)/2
    mu=(.5*(b[1:]+b[:-1])[:,None]+width[:,None]*q).ravel()
    wt=(width[:,None]*w).ravel()*2*np.pi*R*R
    return mu,wt

def linear(g,rad,ax,mu):
    def line(x,x0):
        k=(x-x0)/g.dx
        i=np.floor(k).astype(int)
        v=k-i
        return np.stack((i,i+1),axis=1), np.stack((1-v,v),axis=1),np.array([-1.,1.])/g.dx
    I,R,DR=line(rad,g.r[0,0]);J,Z,DZ=line(ax,g.z[0])
    I=np.where(I<0,-1-I,I); nz=len(g.z);nr=len(g.r)
    assert np.min(J)>=0 and np.max(J)<nz and np.max(I)<nr
    col=(I[:,:,None]*nz+J[:,None,:]).ravel()
    row=np.repeat(np.arange(len(mu)),4)
    v=R[:,:,None]*Z[:,None,:]
    der=(np.sqrt(1-mu*mu)[:,None,None]*DR[None,:,None]*Z[:,None,:]+mu[:,None,None]*R[:,:,None]*DZ[None,None,:])
    return tuple(csr_matrix((u.ravel(),(row,col)),shape=(len(mu),nr*nz)) for u in (v,der))

def eval_flux(B,Bn,U,X,Xn,V):
    return np.stack((-(a.dot(V,Bn)+a.dot(U,Xn)),-(a.wedge(X,Bn)+a.wedge(B,Xn))),axis=-1)

def surface(g,b,x,R,zc,mode):
    if mode=="cubic512":
        mu,wt=p.roots_legendre(512)
        wt*=2*np.pi*R*R
    else:
        mu,wt=segmented(g,R,zc,16 if mode.endswith("16") else 8)
    xyz=(g,R*np.sqrt(1-mu*mu),zc+R*mu,mu)
    A,N=(linear if mode.startswith("lin") else p.stencil)(*xyz)
    def tr(Y,O):return np.stack([O@y.reshape(-1,3) for y in Y])
    B,Bn,X,Xn=tr(b,A),tr(b,N),tr(x,A),tr(x,N)
    U,V=P.polyder(B,axis=0)/r.T,P.polyder(X,axis=0)/r.T
    nod,w=p.roots_legendre(4)
    out=[]
    for t in r.WINDOWS:
        v=[]
        for nu in nod:
            u=t*(nu+1)/(2*r.T)
            j=eval_flux(*(P.polyval(u,T) for T in (B,Bn,U,X,Xn,V)))
            v.append(wt@j)
        out.append((t/2*np.einsum("i,ij->j",w,v)).tolist())
    return out

MODES=("cubic512","cubic8","cubic16","linear8","linear16")
def measure(g,D,R,d,phase):
    x0,v,H,base,rd,rr,_=p.setup(g,d,D,R,phase)
    ac=a.Accounting(g,H,base,rd,rr); B,U=ac.B,ac.U;T=r.T
    b=np.stack((B,T*U,T**2*ac.F/2,T**3*p.action(g,H,U)/6))
    x=np.stack((x0,T*v,T**2*p.action(g,H,x0)/2,T**3*(p.action(g,H,v)+p.action(g,ac.Hd,x0)-ac.lap(x0))/6))
    readout={k:np.stack([surface(g,b,x,rad,zc,k) for rad,zc in ((60.,-d/2),(40.,d/2))],axis=1).tolist() for k in MODES}
    # Volume-matched coarse versus fine FV Laplacians on the stored/constructed start.
    def lap(Y):return ac.lap(Y)
    return readout,B,x0,lap(B),lap(x0),rd,rr

def inner(A,h):
    # Restrict four fine annular averages onto the coarse control volume.
    nr,nz,c=A.shape
    w=(np.arange(nr)+.5)*h
    y=(A*w[:,None,None]).reshape(nr//2,2,nz//2,2,c).sum(axis=(1,3))
    return y/(2*w.reshape(-1,2).sum(axis=1)[:,None,None])

def discrepancy(fine,coarse):
    rd,rr=coarse[-2:]
    regions=(abs(rd-60)<=2,abs(rr-40)<=2,(rd<=12)|(rr<=12))
    vals=[]
    for x,y in zip(fine[:4],coarse[:4]):
        err=np.linalg.norm(inner(x,.25)-y,axis=-1)
        vals.append([float(np.max(err[w])) for w in regions])
    return vals

def controls():
    g=p.by.Cylinder(6.,7.,.5)
    rr,zz=np.broadcast_arrays(g.r,g.z[None,:])
    b=np.zeros((4,len(g.r),len(g.z),3));x=b.copy()
    b[0,...,0]=rr**2+zz**2
    x[1,...,0]=r.T
    x[0,...,1]=1.
    results={}
    # On a sphere centered at zero: energy -8*pi*R^3*t; charge +8*pi*R^3*t.
    for const in (1,2):
        out=np.asarray(surface(g,b,x,float(const),0.,"cubic16"))
        ex=8*np.pi*const**3*np.array(r.WINDOWS)
        np.testing.assert_allclose(out,np.stack((-ex,ex),axis=-1),rtol=1e-12,atol=1e-14)
        results[str(const)]=float(np.max(abs(out-np.stack((-ex,ex),axis=-1))))
    # Linear basis with axial data on an off-centered sphere, tests derivative and area.
    mu,wt=segmented(g,2.,.67,8)
    op,dop=linear(g,2*np.sqrt(1-mu*mu),.67+2*mu,mu)
    np.testing.assert_allclose(op@zz.ravel(),.67+2*mu,rtol=0,atol=3e-15)
    np.testing.assert_allclose(dop@zz.ravel(),mu,rtol=0,atol=3e-15)
    np.testing.assert_allclose(wt.sum(),16*np.pi,rtol=0,atol=1e-12)
    return results

def main():
    control=controls()
    assert hashlib.sha256((PRE/"resultado.json.gz").read_bytes()).hexdigest()==SHA
    dep=json.loads((HERE.parent/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(rel):return p.by.State(p.by.ROOT/rel,dep[rel])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    rows=[]
    for c in ("gota_a010","gemelo"):
      D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{c}/tau300.npz")
      for d in (80,120):
       for ph in (1,-1):
        C=measure(p.by.Cylinder(160,224,.5),D,R,d,ph)
        F=measure(p.by.Cylinder(160,224,.25),D,R,d,ph)
        rows.append(dict(d=d,caso=c,fase=ph,trazas={"0.5":C[0],"0.25":F[0]},restriccion=discrepancy(F[1:],C[1:])))
        print(c,d,ph,flush=True)
        del C,F
    cons=[]
    for d in (80,120):
        fam=[q for q in rows if q["d"]==d]
        mix=[.5*q["fase"]*(1 if q["caso"]=="gota_a010" else -1) for q in fam]
        traces={h:{k:np.einsum("i,ijkl->jkl",mix,[q["trazas"][h][k] for q in fam]).tolist() for k in MODES}
                for h in ("0.5","0.25")}
        cons.append(dict(d=d,trazas=traces))
    result=dict(antecedente_sha256_gzip=SHA,control=control,
        ventanas=r.WINDOWS,metodos=MODES,canales=["E","Q"],superficies=["donante_r60","receptora_r40"],
        regiones_de_restriccion=["caparazon_donante_r60_pm2","caparazon_receptora_r40_pm2","union_nucleos_r12"],
        campos_de_restriccion=["base","perturbacion","laplaciano_base","laplaciano_perturbacion"],
        alcance="sensibilidad espacial de la referencia, no cota de error al continuo",
        piloto=False,casos=rows,contrastes=cons)
    (HERE/"resultado.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
