"""Signed paired-force box on the already published polynomial trajectory."""
from pathlib import Path
import tempfile,ctypes,subprocess
import numpy as np
import auditar_fuente_prescrita as ledger
d,p,cont=ledger.d,ledger.p,ledger.cont
a=d.a
HERE=Path(__file__).resolve().parent
EARLY=80
CUT=d.bands[3].start
PLUS=lambda x:np.nextafter(x,np.inf)
MINUS=lambda x:np.nextafter(x,-np.inf)
class I:
    __array_priority__=1000
    def __init__(self,lo,hi=None):
        self.lo=np.asarray(lo);self.hi=self.lo if hi is None else np.asarray(hi)
    @staticmethod
    def lift(a):return a if isinstance(a,I) else I(a)
    def __add__(self,o):
        b=I.lift(o);return I(MINUS(self.lo+b.lo),PLUS(self.hi+b.hi))
    __radd__=__add__
    def __neg__(self):return I(-self.hi,-self.lo)
    def __sub__(self,o):return self+-I.lift(o)
    def __rsub__(self,o):return I.lift(o)+-self
    def __mul__(self,o):
        b=I.lift(o);a,b,c,e=self.lo*b.lo,self.lo*b.hi,self.hi*b.lo,self.hi*b.hi
        return I(MINUS(np.minimum(np.minimum(a,b),np.minimum(c,e))),PLUS(np.maximum(np.maximum(a,b),np.maximum(c,e))))
    __rmul__=__mul__
    def sq(self):
        a,b=self.lo**2,self.hi**2
        return I(np.maximum(0.,np.where(self.lo*self.hi<=0,0.,MINUS(np.minimum(a,b)))),
                 PLUS(np.maximum(a,b)))
    def abs(self):return np.maximum(abs(self.lo),abs(self.hi))

def hull(parts):
    return I(np.minimum.reduce([q.lo for q in parts]),np.maximum.reduce([q.hi for q in parts]))

def divide(v):
    x,y,z,u=v
    b=(x+y)*.5;c=(y+z)*.5;e=(z+u)*.5
    p=(b+c)*.5;q=(c+e)*.5
    r=(p+q)*.5
    return (x,b,p,r),(r,q,e,u)

def collars(bridge):
    out=[tuple(map(I,bridge))]
    for _ in range(4):out=[s for q in out for s in divide(q)]
    return [hull(v) for v in out]

def delta(T,N,i):
    c=[I(T[j])+I(N[j]) for j in range(3)]
    box=lambda t:c[0]+t*c[1]+t*t*c[2]
    # Quadratic restricted to either half. Tails are polynomial coefficients
    # of degree 3 through 22, widened before taking the triangle bound.
    lo=i*.5;hi=lo+.5
    nominal=hull([box(lo),box(lo)+.25*(c[1]+2*lo*c[2]),box(hi)])
    t=PLUS((T[3]+N[3])*(1+1e-12)*hi**3)
    return nominal+I(-t,t)

def components(q):return tuple(I(l,h) for l,h in zip(q.lo.T,q.hi.T,strict=True))

def force(q,v,f,z):
    A,B,Y=components(q);u,w,y=components(v)
    lam,mix,g=d.p.m.quartic,d.p.m.mixed,d.p.m.trilinear
    dz=I(g)+mix*I(z)
    dens=2*f*A+A.sq()+B.sq()
    d2=(2*A+u)*u+(2*B+w)*w
    dd=2*f*u+d2
    K=2*lam*dens+dz*Y+(.5*mix)*Y.sq()
    yd=(2*Y+y)*y
    D=2*lam*dd+dz*y+(.5*mix)*yd
    return np.stack([(f*(2*lam*d2+(.5*mix)*yd)+K*u+D*(A+u)).abs(),(K*w+D*(B+w)).abs(),
                      (dz*d2+mix*(dens*y+dd*(Y+y))).abs()],axis=1)

def controls():
    rng=np.random.default_rng(589)
    for _ in range(24):
        f,z=rng.uniform(-1,1,(2,32))
        q,s=rng.uniform(-.1,.1,(2,32,3))
        V,W=rng.uniform(0,.01,(2,32,3))
        ans=force(I(q-V,q+V),I(s-W,s+W),f,z)
        qt=q+V*rng.uniform(-1,1,q.shape);st=s+W*rng.uniform(-1,1,s.shape)
        lam,mix,g=d.p.m.quartic,d.p.m.mixed,d.p.m.trilinear
        def rest(x):
            aa,b,y=x.T;d2=aa*aa+b*b;den=2*f*aa+d2
            K=2*lam*den+(g+mix*z)*y+.5*mix*y*y
            return np.c_[f*(2*lam*d2+.5*mix*y*y)+K*aa,K*b,(g+mix*z)*d2+mix*den*y]
        assert np.all(abs(rest(qt+st)-rest(qt))<=ans)
    return 768

def replay(step,march,table,lib,install=False):
    from combinar_cajas import study as baseline
    sources0=d.sources
    advance0=d.p.advance
    sample0=a.sample
    bank=p.banks()
    weights,_=d.geometry()
    archive=ledger.BASE
    frames={}
    save={}
    last={"j":0}
    def sample(b,deg,temporal):
        if temporal and last["j"]<EARLY:save["bridge"]=b[:,CUT:].copy()
        return sample0(b,deg,temporal)
    def read(solver,native,values):
        if last["j"]>=EARLY:return advance0(solver,native,values)
        saved=[]; k=0
        def collect(n,deg,order,h,om,c,coeff,x,v,work,bound,ex,ev):
            nonlocal k
            buff=np.empty((4,n,3))
            if k==0:
                aa=[z.copy() for z in (x,v,work,bound,ex,ev)]
                native(n,deg,order,h,om,c,coeff,*aa)
            lib(n,deg,order,h,om,c,coeff,x,v,work,bound,ex,ev,buff)
            if k==0:
                for left,right in zip((x,v,bound,ex,ev),(aa[0],aa[1],*aa[3:]),strict=True):
                    np.testing.assert_array_equal(left,right)
            saved.append(buff[:,CUT:].copy());k+=1
        out=advance0(solver,collect,values)
        assert k==8
        save[solver.deg]=saved
        return out
    def sources(*args,**kw):
        for j,old in enumerate(sources0(*args,**kw)):
            assert last["j"]==j
            if j<EARLY:
                q=collars(save.pop("bridge"))
                t,n=save.pop(3),save.pop(9)
                ub=np.zeros_like(old[0][CUT:])
                for k,v in enumerate(q):
                    z=delta(t[k//2],n[k//2],k%2)
                    raw=force(v,z,d.p.f[CUT:],d.p.z[CUT:])
                    c=(raw*d.o.canon[CUT:])**2
                    ub=np.maximum(ub,np.sqrt(c.sum(axis=1))*(1+1e-12))
                alt=old[0].copy();alt[CUT:]=np.minimum(alt[CUT:],ub)
                O=np.linalg.norm(weights*old[0],axis=1);U=np.linalg.norm(weights*alt,axis=1)
                frames[j]=dict(t=old[2]["t"],reduccion=(O-U).tolist(),original=O.tolist(),nuevo=U.tolist())
                assert np.all(U<=O+1e-25)
                if install:old=(alt,*old[1:])
            last["j"]=j+1
            yield old
    d.sources,d.p.advance,a.sample=sources,read,sample
    try:run=baseline(step,march,table,False,preserve_prefix=not install)
    finally:d.sources,d.p.advance,a.sample=sources0,advance0,sample0
    if install:return run
    assert run==archive
    return frames

def study(step,march,table,install):
    with tempfile.TemporaryDirectory() as t:
        lib=Path(t)/"expr.so"
        subprocess.run(["cc","-O3","-std=c11","-ffp-contract=off","-shared","-fPIC",str(HERE/"polinomio_expuesto.c"),
                        "-o",str(lib),"-lm"],check=True)
        obj=ctypes.CDLL(str(lib))
        fn=obj.march_signed
        ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags="C_CONTIGUOUS")
        fn.argtypes=[ctypes.c_int]*3+[ctypes.c_double]*2+[ptr]*9;fn.restype=None
        run=replay(step,march,table,fn,install)
    if install:return run
    # Full jump sequence from the reconciled replay is recorded by ledger.
    import json
    base=json.loads((HERE/"auditoria.json").read_text())
    x=np.array(ledger.BASE["presupuestos"][-1]["X"]); e=np.array(ledger.BASE["presupuestos"][-1]["E"])
    w,r=d.geometry(); _,_,S,Q=d.floor_operator();st=d.Comparison("firmado",w,r,S,Q)
    hop=np.array(base["salto_por_fila"])
    fac=np.r_[np.cumprod(hop[:0:-1])[::-1],1.][:EARLY,None]
    src=np.array([v["reduccion"] for v in run.values()])
    dx=(src*fac*st.K[:ledger.N][::-1][:EARLY]).sum(axis=0)
    de=(src*fac*st.E[:ledger.N][::-1][:EARLY]).sum(axis=0)
    bank=p.banks()
    compare=lambda xx,ee:[float(max(p.env(bank,k,xx,ee))) for k in ledger.BANDS]
    res=compare(x-dx,e-de)
    return dict(controles=controls(),antes=compare(x,e),despues=res,deltaX=dx.tolist(),deltaE=de.tolist(),
                cierra=bool(max(res)<=d.tube),filas=list(run.values()))

if __name__=="__main__":
    import sys
    live="--causal" in sys.argv
    if live:
        import json
        q=json.loads((HERE/"cribado.json").read_text())
        assert q["cierra"]
    cont.main(lambda a,b,c:study(a,b,c,live),HERE/("causal.json" if live else "cribado.json"))
