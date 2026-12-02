import ctypes as ct
import gzip,hashlib,importlib.util,json,subprocess,tempfile,time,sys
from pathlib import Path
import numpy as np
from numpy.polynomial import polynomial as P
from scipy.linalg import expm
HERE=Path(__file__).resolve().parent
RES=HERE.parent
sp=importlib.util.spec_from_file_location("firmado",RES/"oscilador_signado_chi_20261202/comparar.py")
sg=importlib.util.module_from_spec(sp);sp.loader.exec_module(sg)
q,p,a,r,z,m=sg.q,sg.p,sg.a,sg.r,sg.z,sg.m
DT=.0005; STEPS=10; W=DT*STEPS; BLOCKS=80; TUBE=.001
BUDGET=np.array([1.66414371e-7,1.84762579e-7])
PROTO="06fc326d1a2c9f15d8b7ab6e968a85fcb604e846df0a018f1a84a451d421875d"
OLDHASH="158c59b528f4f33bfc277c504c87a72e1a6803be93b68698b77337951d141223"
prep=RES/"reinicio_local_chi_20261202/resultado.json.gz"

class Kernel:
    def __init__(self,lib,g):
        self.g=g;self.lib=lib
        self.args=(len(g.r),len(g.z),1/g.dx**2)
        self.par=(m.mass2,m.mediator**2,m.trilinear,m.mixed,m.quartic)
        lib.rhs.argtypes=[ct.c_int]*2+[ct.c_double]*6+[ct.c_void_p]*2
        lib.residual.argtypes=[ct.c_int]*2+[ct.c_double]*7+[ct.c_void_p]*5
        lib.rhs.restype=None;lib.residual.restype=None
    def rhs(self,x):
        o=np.empty_like(x)
        self.lib.rhs(*self.args,*self.par,x.ctypes.data,o.ctypes.data)
        return o
    def advance(self,x,v):
        dt=DT
        a=self.rhs(x)
        b=self.rhs(x+dt/2*v)
        c=self.rhs(x+dt/2*(v+dt/2*a))
        d=self.rhs(x+dt*(v+dt/2*b))
        return x+dt/6*(v+2*(v+dt/2*a)+2*(v+dt/2*b)+(v+dt*c)),v+dt/6*(a+2*b+2*c+d)
    def residual(self,h,all=None):
        e=np.empty_like(h[0]); c=np.empty((10,6)); hashes=np.empty(2,dtype=np.uint64)
        self.lib.residual(*self.args,DT,*self.par,h.ctypes.data,e.ctypes.data,c.ctypes.data,
             hashes.ctypes.data,all.ctypes.data if all is not None else None)
        return e,c,[f"{int(v):016x}" for v in hashes]

def hermite(x,v,y,w):
    dx=y-x
    return np.stack((x,DT*v,3*dx-DT*(2*v+w),-2*dx+DT*(v+w)))

class History:
    # Force envelopes from all preceding panels. The exact majorant kernel is uncapped
    # for Phi; for chi only the most recent two panels can feel the ramp at the next end.
    def __init__(self,shape):
        self.sum=np.zeros(shape);self.moment=np.zeros(shape);self.recent=[]
    def sources(self,n):
        t=n*W
        e=(t*self.sum-self.moment)*W
        e[...,2]=W/sg.OMEGA[2]*self.sum[...,2]
        for j,h in self.recent:
            e[...,2]+=(sg.weights((n-j)*W,(n-j+1)*W)[2]-W/sg.OMEGA[2])*h
        return np.maximum(0,e),W*self.sum
    def push(self,j,f):
        self.sum+=f;self.moment+=(j-.5)*W*f
        self.recent.append((j,f[...,2].copy()))
        if len(self.recent)>2:self.recent.pop(0)

def close(op,norm,source):
    w=sg.weights(0,W); beta=float(np.max(w*norm))
    assert beta<1
    x=source.copy();t=source
    for _ in range(18):t=w*op(t);x+=t
    return x+beta/(1-beta)*np.max(t)

class Sphere:
    def __init__(self,g,rad,zc):
        mu,w=p.roots_legendre(512);self.w=w*2*np.pi*rad*rad
        self.A,self.N=p.stencil(g,rad*np.sqrt(1-mu*mu),zc+rad*mu,mu)
        self.Aa,self.Na=abs(self.A),abs(self.N)
        self.nodes,self.tw=p.roots_legendre(4)
    def step(self,h):
        flat=h.reshape(4,-1,6)
        f=np.stack([self.A@v for v in flat]); gn=np.stack([self.N@v for v in flat])
        v=P.polyder(f,axis=0)/DT
        vmax=lambda u:abs(u).sum(axis=0)
        moment=np.zeros(2)
        for theta,mw in zip((self.nodes+1)/2,self.tw):
            B,X=np.split(P.polyval(theta,f),2,axis=-1);Bn,Xn=np.split(P.polyval(theta,gn),2,axis=-1)
            U,V=np.split(P.polyval(theta,v),2,axis=-1)
            moment+=mw*np.array([-self.w@(a.dot(V,Bn)+a.dot(U,Xn)),
                                 -self.w@(a.wedge(X,Bn)+a.wedge(B,Xn))])
        return .5*DT*moment,np.stack((*np.split(vmax(f),2,axis=-1),*np.split(vmax(gn),2,axis=-1),*np.split(vmax(v),2,axis=-1)))
    def bound(self,nom,err):
        B,X,Bn,Xn,U,V=nom
        e,d,x,f=(v.reshape(-1,3) for v in err)
        e,en,d=self.Aa@e,self.Na@e,self.Aa@d
        x,xn,f=self.Aa@x,self.Na@x,self.Aa@f
        def j(A,B):return A[:,0]*B[:,1]+A[:,1]*B[:,0]
        E=a.dot(f,Bn+en)+a.dot(V,en)+a.dot(d,Xn+xn)+a.dot(U,xn)
        Q=j(x,Bn+en)+j(X,en)+j(e,Xn+xn)+j(B,xn)
        return W*np.array([self.w@E,self.w@Q])

def controls(lib):
    g=p.by.Cylinder(3,4,1.); k=Kernel(lib,g)
    rng=np.random.default_rng(709)
    pol=rng.normal(size=(4,len(g.r),len(g.z),6))*.01
    full=np.empty((10,*pol.shape[1:]))
    e,st,hs=k.residual(pol,full)
    B,X=np.split(pol,2,axis=-1)
    G,Y=r.pot(B,X)
    mat=np.concatenate((G,Y),axis=-1)
    for t in range(4):mat[t]-=np.stack([g.lap(pol[t,...,i]) for i in range(6)],axis=-1)
    mat[:2]+=P.polyder(pol,2,axis=0)/DT**2
    np.testing.assert_allclose(full,mat,rtol=4e-14,atol=2e-11)
    assert np.all(e>=abs(full).sum(axis=0))
    np.testing.assert_allclose(st,np.max(abs(full),axis=(1,2)))
    s1,x1=pol[0],pol[1];s2,x2=k.advance(s1,x1)
    H=hermite(s1,x1,s2,x2)
    np.testing.assert_allclose(P.polyval(1.,H),s2,atol=1e-16)
    np.testing.assert_allclose(P.polyval(1.,P.polyder(H,axis=0))/DT,x2,atol=1e-14)
    hist=History((1,1,3)); fs=[]
    for j in range(1,8):
        f=rng.uniform(size=(1,1,3)); fs.append(f)
        got=hist.sources(j)[0]
        expected=sum((sg.weights((j-i)*W,(j-i+1)*W)*q for i,q in enumerate(fs[:-1],1)),np.zeros_like(f))
        np.testing.assert_allclose(got,expected,atol=1e-18)
        hist.push(j,f)
    return dict(max_coef_no_nulos=np.max(abs(full),axis=(1,2,3)).tolist(),control_oscilador=sg.control())

class Case:
    def __init__(self,g,k,D,R,c,ph,old):
        x,v,H,base,rd,rr,_=p.setup(g,80,D,R,ph)
        ac=a.Accounting(g,H,base,rd,rr)
        self.x=np.concatenate((ac.B,x),axis=-1);self.v=np.concatenate((ac.U,v),axis=-1)
        self.g=g;self.k=k;self.name=c;self.ph=ph;self.old=np.asarray(old)
        self.hist=[History(x.shape) for _ in (0,1)]
        self.sp=[Sphere(g,60,-40),Sphere(g,40,40)]
        self.total=np.zeros((2,2));self.flow=np.zeros((2,2))
        self.rows=[]; self.tk=self.tv=0.
    def block(self,n):
        rmax=np.zeros_like(self.x); ymax=np.zeros_like(self.x)
        stats=np.zeros((10,6)); hashes=[]; flux=np.zeros((2,2)); nom=np.zeros((2,6,512,3))
        for j in range(STEPS):
            t=time.perf_counter()
            x,v=self.k.advance(self.x,self.v)
            self.tk+=time.perf_counter()-t;t=time.perf_counter()
            h=hermite(self.x,self.v,x,v)
            cert,cs,digest=self.k.residual(h)
            np.maximum(rmax,cert,out=rmax);np.maximum(stats,cs,out=stats)
            np.maximum(ymax,abs(h).sum(axis=0),out=ymax)
            hashes.append(digest)
            for i,s in enumerate(self.sp):
                z,sc=s.step(h);flux[i]+=z;np.maximum(nom[i],sc,out=nom[i])
            self.x,self.v=x,v;self.tv+=time.perf_counter()-t
        t=time.perf_counter()
        op,L,row=sg.operator(self.g,ymax[None,...,:3])
        w=sg.weights(0,W)
        rb,rx=np.split(rmax,2,axis=-1)
        br,vr=self.hist[0].sources(n)
        e=close(op,row,br+w*rb);fe=op(e)+rb
        ue=vr+W*fe
        e_new=close(op,row,w*rb); u_new=W*(op(e_new)+rb)
        mix=L[...,None]*np.linalg.norm(ymax[...,3:],axis=-1,keepdims=True)
        rt=rx+mix*e.sum(axis=-1,keepdims=True)
        rn=rx+mix*e_new.sum(axis=-1,keepdims=True)
        xr,xvr=self.hist[1].sources(n)
        err=close(op,row,xr+w*rt);fx=op(err)+rt; vv=xvr+W*fx
        err_new=close(op,row,w*rn); vv_new=W*(op(err_new)+rn)
        states=(e,ue,err,vv);fresh=(e_new,u_new,err_new,vv_new)
        inherited=[np.maximum(0,u-v) for u,v in zip(states,fresh)]
        cumul=np.array([sp.bound(no,states) for sp,no in zip(self.sp,nom)])
        inh=np.array([sp.bound(no,inherited) for sp,no in zip(self.sp,nom)])
        new=np.array([sp.bound(no,fresh) for sp,no in zip(self.sp,nom)])
        cross=np.maximum(0,cumul-inh-new)
        tube=float(np.max(np.linalg.norm(e,axis=-1)))
        self.total+=cumul;self.flow+=flux
        self.hist[0].push(n,fe);self.hist[1].push(n,fx)
        rec=dict(s=n*W,flujo=flux.tolist(),cota=cumul.tolist(),heredado=inh.tolist(),
                 nuevo=new.tolist(),cruzados=cross.tolist(),tubo=tube,
                 max_por_grado_y_campo=stats.tolist(),huellas_coeficientes_por_paso=hashes)
        if n==8:
            err=abs(self.flow-self.old)
            rec.update(prefijo_rk_archivado=self.old.tolist(),prefijo_diferencia=err.tolist(),
                       prefijo_pasa=bool(np.all(err<=self.total+1e-22)))
        self.rows.append(rec);self.tv+=time.perf_counter()-t
        return tube

def main():
    assert hashlib.sha256((HERE/"PROTOCOLO.md").read_bytes()).hexdigest()==PROTO
    arc=gzip.decompress(prep.read_bytes())
    assert hashlib.sha256(arc).hexdigest()==OLDHASH
    old=json.loads(arc)
    dep=json.loads((RES/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(rel):return p.by.State(p.by.ROOT/rel,dep[rel])
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    g=p.by.Cylinder(160,224,.5)
    with tempfile.TemporaryDirectory() as td:
        so=Path(td)/"residuo.so"
        subprocess.run(["cc","-O3","-ffp-contract=off","-shared","-fPIC",str(HERE/"residuo.c"),"-o",str(so)],check=True)
        lib=ct.CDLL(str(so)); ctrl=controls(lib);k=Kernel(lib,g)
        cases=[]
        for c in ("gota_a010","gemelo"):
            D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{c}/tau300.npz")
            for ph in (1,-1):
                rep=next(o for o in old["casos"] if o["caso"]==c and o["fase"]==ph)
                cases.append(Case(g,k,D,R,c,ph,rep["rk"][1]))
        rows=[];last_flux=np.zeros((2,2));last_bound=np.zeros((2,2)); accepted=0
        for n in range(1,BLOCKS+1):
            tubes=[case.block(n) for case in cases]
            bound=.5*sum(case.total for case in cases)
            flow=.5*sum(case.ph*(1 if case.name=="gota_a010" else -1)*case.flow for case in cases)
            reasons=[]
            if max(tubes)>=TUBE:reasons.append("tubo_base_invalido")
            if np.any(bound>.5*BUDGET):reasons.append("presupuesto_temporal_agotado")
            if n==8 and not all(c.rows[-1]["prefijo_pasa"] for c in cases):reasons.append("prefijo_no_reproduce_rk4")
            rows.append(dict(bloque=n,s=n*W,pasa=not reasons,causas=reasons,flujo=flow.tolist(),cota=bound.tolist(),max_tubo=max(tubes)))
            print(n,n*W,reasons,max(tubes),bound.tolist(),flush=True)
            if reasons:break
            accepted=n;last_flux=flow;last_bound=bound
        obj=dict(protocolo_sha256=PROTO,control=ctrl,d=80,malla=.5,paso=DT,bloque=W,
                 presupuesto=BUDGET.tolist(),fraccion_reserva=[.25,.25],canales=["E","Q"],
                 superficies=["donante_r60","receptora_r40"],residuos_campos=["base_u","base_v","base_chi","tang_u","tang_v","tang_chi"],
                 s_acreditado=accepted*W,flujo_firmado=last_flux.tolist(),cota_temporal=last_bound.tolist(),
                 margen_temporal=(.5*BUDGET-last_bound).tolist(),bloques=rows,
                 casos=[dict(caso=c.name,fase=c.ph,bloques=c.rows) for c in cases],piloto=False)
        (HERE/"resultado.json").write_text(json.dumps(obj,separators=(",",":"),allow_nan=False)+"\n")
        perf={f"{t.name}_{t.ph}":dict(integracion=t.tk,verificacion=t.tv) for t in cases}
        (HERE/"tiempos.json").write_text(json.dumps(perf,indent=2)+"\n")

if __name__=="__main__":main()
