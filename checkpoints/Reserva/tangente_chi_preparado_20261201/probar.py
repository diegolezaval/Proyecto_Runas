"""Pantalla tangente congelada del arranque, no trayectoria física M2."""
import ctypes,json,subprocess,tempfile
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np
from scipy.linalg import expm
from scipy.special import roots_legendre
from scipy.sparse import csr_matrix
HERE=Path(__file__).resolve().parent
RES=HERE.parent
PRE=RES/"preparacion_chi_20261201"
SHA="4eea3dc6296f8fd583ab3905492e427d9fd3eb88b41479ab0d8937f2f6d4ff7b"
sp=spec_from_file_location("preparacion_publicada",PRE/"medir.py");ini=module_from_spec(sp);sp.loader.exec_module(ini)
by,m=ini.by,ini.m
S2=np.sqrt(2.)

def action(grid,H,x):
    p,q,z=np.moveaxis(x,-1,0)
    a,b,c,ab,az,bz=np.moveaxis(H,-1,0)
    return np.stack((grid.lap(p)-a*p-ab*q-az*z,
              grid.lap(q)-b*q-ab*p-bz*z,
              grid.lap(z)-c*z-az*p-bz*q),axis=-1)

def setup(grid,d,D,R,phase):
    rd=np.hypot(grid.r,grid.z+d/2);rr=np.hypot(grid.r,grid.z-d/2)
    a,z=by.isolated(D,rd)
    if R is not None:b,y=by.isolated(R,rr)
    else:b=tuple(np.zeros_like(s) for s in a);y=tuple(np.zeros_like(s) for s in z)
    rot=1j*phase if phase else 1.
    f,fd,fa=tuple(x+rot*y for x,y in zip(a,b))
    chi,chit,_=tuple(x+y for x,y in zip(z,y))
    s=by.density_jet(f,fd,fa)
    Dp,Rp=by.density_jet(*a),by.density_jet(*b)
    I=tuple((2*rot*x).real for x in by.product(tuple(t.conj() for t in a),b))
    zl=tuple(x+y for x,y in zip(z,y))
    src=tuple(-m.trilinear*i-m.mixed*(p+q+r)
        for i,p,q,r in zip(I,by.product(Dp,y),by.product(Rp,z),by.product(I,zl)))
    V=m.mediator**2+m.mixed*s[0]
    w,ew=grid.solve(V,src[0]);wt,evt=grid.solve(V,src[1]-m.mixed*s[1]*w)
    bnorm=m.trilinear+m.mixed*chi
    K=m.mass2+2*m.quartic*s[0]+m.trilinear*chi+.5*m.mixed*chi**2
    fr,fi=f.real,f.imag
    H=np.stack((K+4*m.quartic*fr*fr,K+4*m.quartic*fi*fi,V,4*m.quartic*fr*fi,S2*bnorm*fr,S2*bnorm*fi),axis=-1)
    x=np.zeros_like(H[...,:3],order='C'); x[...,2]=w
    v=np.zeros_like(x);v[...,2]=wt
    return x,v,H,(f,fd,chi,chit),rd,rr,max(ew,evt)

def stencil(grid,rad,ax,mu):
    # Four-point local interpolation with analytic radial and axial derivative.
    h=grid.dx
    def axis(x,x0):
        q=(x-x0)/h; start=np.floor(q).astype(int)-1
        ids=start[:,None]+np.arange(4)
        z=q[:,None]-ids
        vals=np.ones_like(z);ders=np.zeros_like(z)
        for i in range(4):
            k=[j for j in range(4) if j!=i]
            vals[:,i]=np.prod(z[:,k],axis=1)/np.prod([i-j for j in k])
            ders[:,i]=sum(np.prod(z[:,[u for u in k if u!=j]],axis=1) for j in k)/np.prod([i-j for j in k])/h
        return ids,vals,ders
    ri,rv,rg=axis(rad,grid.r[0,0]);zi,zv,zg=axis(ax,grid.z[0])
    ri=np.where(ri<0,-1-ri,ri)
    nr,nz=len(grid.r),len(grid.z)
    assert np.all((ri>=0)&(ri<nr)) and np.all((zi>=0)&(zi<nz))
    loc=(ri[:,:,None]*nz+zi[:,None,:]).reshape(-1)
    w=(rv[:,:,None]*zv[:,None,:]).reshape(-1)
    grad=((np.sqrt(1-mu*mu)[:,None,None]*rg[:,:,None]*zv[:,None,:])+mu[:,None,None]*rv[:,:,None]*zg[:,None,:]).reshape(-1)
    ind=np.repeat(np.arange(len(mu)),16)
    return [csr_matrix((a,(ind,loc)),shape=(len(mu),nr*nz)) for a in (w,grad)]

def face(grid,D,R,d,phase,donor=True,nodes=512):
    q=60. if donor else 40.
    mu,wt=roots_legendre(nodes)
    r=q*np.sqrt(1-mu**2);z=q*mu+(-d/2 if donor else d/2)
    op,dop=stencil(grid,r,z,mu)
    rd=np.hypot(r,z+d/2);rr=np.hypot(r,z-d/2)
    nD=(r*np.sqrt(1-mu**2)+(z+d/2)*mu)/rd
    nR=(r*np.sqrt(1-mu**2)+(z-d/2)*mu)/rr
    fd,vd,gd,zd,zdt=D.sample(rd)
    fr,vr,gr,zr,zrt=R.sample(rr)
    def neutral(p,r):return np.where(r<p.edge,p.neutral(np.minimum(r,p.edge),1)[0],0.)
    rot=1j*phase if phase else 1.
    A=fd+rot*fr;Ad=vd+rot*vr;An=gd*nD+rot*gr*nR
    Z=zd+zr;Zd=zdt+zrt;Zn=neutral(D,rd)*nD+neutral(R,rr)*nR
    wt*=2*np.pi*q*q
    def flux(x,v):
        xp=x.reshape(-1,3); vp=v.reshape(-1,3)
        tx=op@xp;tv=op@vp;tn=dop@xp
        f=(tx[:,0]+1j*tx[:,1])/S2
        ft=(tv[:,0]+1j*tv[:,1])/S2
        fn=(tn[:,0]+1j*tn[:,1])/S2
        Jq=-2*(f.conj()*An+A.conj()*fn).imag
        Je=-2*(ft.conj()*An+Ad.conj()*fn).real-tv[:,2]*Zn-Zd*tn[:,2]
        return np.array([wt@Je,wt@Jq])
    def jets(x,v,acc):
        q0=flux(x,v)
        ax=acc.reshape(-1,3); ap=op@ax; an=dop@ax
        jdd=-2*(((ap[:,0]-1j*ap[:,1])/S2)*An+A.conj()*((an[:,0]+1j*an[:,1])/S2)).imag
        Wx=op@x.reshape(-1,3)[:,2];Wt=op@v.reshape(-1,3)[:,2];Wn=dop@x.reshape(-1,3)[:,2]
        j=-2*(A.conj()*An).imag
        analytic=-2*(m.trilinear+m.mixed*Z)*Wx*j
        fullq=-m.mixed*Wx*Wx*j
        return dict(inicio=q0.tolist(),qdd_discreto=float(wt@jdd),qdd_continuo=float(wt@analytic),
                    qdd_cuadratico=float(wt@fullq),e_cuadratico=float(wt@(-Wt*Wn)))
    return flux,jets

def inventory(grid,H,base,x,v,rd,rr):
    A,Ad,chi,chit=base
    u=(x[...,0]+1j*x[...,1])/S2;ud=(v[...,0]+1j*v[...,1])/S2
    b,bd=x[...,2],v[...,2]
    q=2*(u.conj()*Ad+A.conj()*ud).imag
    K=m.mass2+2*m.quartic*abs(A)**2+m.trilinear*chi+.5*m.mixed*chi*chi
    e=(2*(Ad.conj()*ud+K*A.conj()*u).real+chit*bd+((m.mediator**2+m.mixed*abs(A)**2)*chi+m.trilinear*abs(A)**2)*b)*grid.weight
    h=grid.dx
    def cross(axis):
        return 2*(np.diff(A,axis=axis).conj()*np.diff(u,axis=axis)).real+np.diff(chi,axis=axis)*np.diff(b,axis=axis)
    r=2*np.pi*(grid.r[:-1]+h/2)*cross(0);z=grid.weight/h**2*cross(1)
    e[:-1]+=.5*r;e[1:]+=.5*r;e[:,:-1]+=.5*z;e[:,1:]+=.5*z
    surface=2*(A.conj()*u).real+chi*b
    e[-1]+=4*np.pi*(grid.r[-1,0]+h/2)*surface[-1]
    for k in (0,-1):e[:,k]+=2*grid.weight[:,0]/h**2*surface[:,k]
    q=q*grid.weight
    D,R=rd<60.,rr<40.;masks=(D&~R,D&R,R&~D,~D&~R)
    items=np.array([[e[i].sum(),q[i].sum()] for i in masks])
    np.testing.assert_allclose(items.sum(axis=0),[e.sum(),q.sum()],rtol=1e-10,atol=1e-20)
    return items

def load_c(p):
    subprocess.run(["cc","-O3","-std=c11","-ffp-contract=off","-shared","-fPIC",str(HERE/"marchar.c"),"-o",str(p)],check=True)
    lib=ctypes.CDLL(str(p));f=lib.march
    ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags="C_CONTIGUOUS")
    f.argtypes=[ctypes.c_int]*3+[ctypes.c_double]*2+[ptr]*4;f.restype=None
    return f

def control(f):
    g=by.Cylinder(2,2,1.)
    size=len(g.r)*len(g.z)*3; shape=(len(g.r),len(g.z),3)
    H=np.zeros((*shape[:-1],6));H[...,:3]=[4,5,6];H[...,3:]=[.4,-.6,.3]
    K=np.column_stack([action(g,H,np.eye(size)[i].reshape(shape)).ravel() for i in range(size)])
    mat=np.block([[np.zeros_like(K),np.eye(size)],[K,np.zeros_like(K)]])
    rng=np.random.default_rng(85)
    x=rng.normal(size=shape);v=rng.normal(size=shape);a=np.empty_like(x)
    ref=expm(.4*mat)@np.r_[x.ravel(),v.ravel()]
    errors=[]
    for dt in (.02,.01):
        u=x.copy();vel=v.copy()
        f(*shape[:2],round(.4/dt),dt,g.dx,H,u,vel,a)
        errors.append(float(np.linalg.norm(np.r_[u.ravel(),vel.ravel()]-ref)))
    assert 3.9<errors[0]/errors[1]<4.1
    return errors

def run(f,grid,D,R,d,phase,dt):
    x,v,H,base,rd,rr,el=setup(grid,d,D,R,phase)
    a0=action(grid,H,x)
    rng=np.random.default_rng(4118)
    u=rng.normal(size=x.shape);z=rng.normal(size=x.shape)
    def dot(u,v):return np.sum(grid.weight[...,None]*u*v,dtype=np.longdouble)
    lhs,rhs=dot(u,action(grid,H,z)),dot(action(grid,H,u),z)
    scale=np.sqrt(dot(u,u)*dot(z,z))*max(1,np.max(abs(H)))
    assert abs(lhs-rhs)<=1e-13*scale
    if R is None:
        assert not x.any() and not v.any() and not a0.any()
        return dict(aislado=True)
    # Stability check for both velocity-Verlet steps on the constant linear operator.
    diagmax=np.max(np.max(abs(H[...,:3]),axis=-1)+np.sum(abs(H[...,3:]),axis=-1))
    assert dt*np.sqrt(diagmax+10/grid.dx**2)<1.9
    fd,jd=face(grid,D,R,d,phase);fr,jr=face(grid,D,R,d,phase,False)
    jets=[jd(x,v,a0),jr(x,v,a0)]
    e0=.5*(dot(v,v)-dot(x,a0))
    I0=inventory(grid,H,base,x,v,rd,rr)
    j0=np.array([fd(x,v),fr(x,v)])
    assert np.all(j0[:,1]==0)
    jprev=j0; integrated=np.zeros_like(j0); rows=[]
    a=np.empty_like(x)
    stride=4
    for itr in range(1,round(4/(dt*stride))+1):
        t=itr*dt*stride
        f(*x.shape[:2],stride,dt,grid.dx,H,x,v,a)
        j=np.asarray([fd(x,v),fr(x,v)])
        integrated+=.5*(jprev+j)*dt*stride
        jprev=j
        if itr in (1,2) or any(abs(t-q)<1e-12 for q in [.2,1.,2.,4.]):
            ep=.5*(dot(v,v)-dot(x,a))
            rows.append(dict(s=t,flujo=j.tolist(),integrado=integrated.tolist(),deriva_cuadratica=float((ep-e0)/max(abs(e0),1e-80))))
    I4=inventory(grid,H,base,x,v,rd,rr)
    e=np.asarray(I4)-np.asarray(I0)
    return dict(dt=dt,malla=grid.dx,eliptico=el,reciproco=float(abs(lhs-rhs)/scale),arranque=jets,
                energia_cuadratica_inicial=float(e0),inventario0=I0.tolist(),inventario4=I4.tolist(),
                balance_QE=[(e[:2].sum(axis=0)+integrated[0]).tolist(),(e[1:3].sum(axis=0)+integrated[1]).tolist()],
                registros=rows)

def main():
    assert by.digest(PRE/"resultado.json")==SHA
    dep=json.loads((RES/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(p):return by.State(by.ROOT/p,dep[p])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        f=load_c(Path(tmp)/"marchar.so"); err=control(f)
        for who in ("gota_a010","gemelo"):
            D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{who}/tau300.npz")
            for sep in (80,100,120):
                for phase in (1,-1,0):
                    if phase==0 and sep!=80:continue
                    for mesh,step in ((1.,.005),(.5,.005),(.5,.0025)):
                        if phase==0 and step!=.005:continue
                        grid=by.Cylinder(160,224,mesh)
                        rows.append(dict(d=sep,donante=who,fase=phase,**run(f,grid,D,R,sep,phase,step)))
                    print(who,sep,phase,flush=True)
        g=by.Cylinder(160,224,1.)
        assert run(f,g,D,None,80,1,.005)["aislado"]
        assert run(f,g,R,None,80,1,.005)["aislado"]
    cases={}
    for r in rows:cases[(r["donante"],r["d"],r["fase"],r["malla"],r["dt"])]=r
    contrasts=[]
    for sep in (80,100,120):
      for mesh,step in ((1.,.005),(.5,.005),(.5,.0025)):
        assign=[cases[(c,sep,p,mesh,step)] for c,p in (("gota_a010",1),("gota_a010",-1),("gemelo",1),("gemelo",-1))]
        coef=np.array([.5,-.5,-.5,.5])
        f=lambda getter: np.einsum("i,i...->...",coef,np.asarray([getter(r) for r in assign])).tolist()
        contrasts.append(dict(d=sep,malla=mesh,dt=step,superficies=f(lambda a:a["registros"][-1]["integrado"]),
            inventario=f(lambda r:np.asarray(r["inventario4"])-np.asarray(r["inventario0"])),
            residuos=f(lambda r:r["balance_QE"])))
    out=dict(control_inicio_sha256=SHA,alcance="tangente congelada s<=4",m2_completo=False,piloto=False,
             inventario_orden=["solo_donante","interseccion","solo_receptora","exterior_de_ambas"],
             superficies_orden=["donante_r60_saliente","receptora_r40_saliente"],canales=["E","Q"],
             controles=dict(exponencial=err,aislados_nulos=2),casos=rows,contrastes=contrasts)
    (HERE/"resultado.json").write_text(json.dumps(out,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":main()
