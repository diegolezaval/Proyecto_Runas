"""Upper bound using original field and nonnegative certificate charge."""
import gzip,json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"resto_segunda_caja_20261129"))
import combinar_cajas as mod
s,p,d,ext,cont=mod.s,mod.p,mod.d,mod.ext,mod.cont
with gzip.open(s.HERE/"causal.json.gz","rt") as stream: BASE=json.load(stream)
N=BASE["presupuestos"][-1]["j"]+1
PAD=np.longdouble("4e-12")
def controls():
    K=np.array([[1.189,-1],[-1,1.189]])
    x=np.array([2.,2.]); c=np.array([1.,1.]); d0=np.array([.1,4.]); q=np.array([-1.,1.])
    assert np.linalg.eigvalsh(2*K-np.diag(q))[0]>0
    bad=2*(x@K@x)+np.maximum(c-q,0)@(d0/c)
    truth=np.minimum(c*x*x,d0).sum()
    assert abs(bad-3.224)<1e-12 and truth==4.1 and bad<truth
    rng=np.random.default_rng(610)
    err=0.
    for _ in range(300):
        C,D=rng.uniform(.01,10,(2,256))
        U=rng.uniform(0,10,256)
        Q=rng.uniform(-20,20,256)
        A=np.minimum(U,D/C)
        r=np.maximum(C-np.maximum(Q,0),0)*A+np.maximum(-Q,0)*U
        exact=np.maximum.reduce([U*0,np.minimum(C*U,D)-Q*U,(C-Q)*A])
        err=max(err,np.max(abs(r-exact)))
        np.testing.assert_allclose(r,exact,rtol=1e-12,atol=3e-14)
        z=rng.uniform(.999,1.01,8); f=rng.uniform(.3,10,7)
        T=np.diag(np.r_[0,f]+np.r_[f,0])-np.diag(f,1)-np.diag(f,-1)
        T+=np.eye(8)*.189
        val=T@z/z
        a=rng.uniform(-10,10,8)
        np.testing.assert_allclose(a@(T-np.diag(val))@a,
            np.sum(f*z[1:]*z[:-1]*np.diff(a/z)**2),rtol=1e-11,atol=1e-10)
    return dict(diagonal_insegura=bad,fuente_factible=truth,manufacturados=300*256,max_error_formula=err)

def profiles():
    sl=d.bands[4]
    r=np.asarray(d.g.r[sl],np.longdouble)
    mr=np.asarray(d.o.W[sl],np.longdouble)
    f=4*np.longdouble(np.pi)*np.asarray(d.loc.face[sl],np.longdouble)
    f[-1]=0
    r=r-(r[0]-np.longdouble(".0125"))
    for center in (0.,4.,8.):
        for width in (1.5,3.,6.):
            a=np.exp(-((r-center)/width)**2)+np.exp(-((r+center)/width)**2)
            for amp in (.125,.375,.875):
                z=np.exp(amp*a)
                right=np.r_[f[:-1]*(z[:-1]-z[1:]),0.]
                left=np.r_[0.,-right[:-1]]
                # z in physical coordinates: sqrt(M) z is the normalized anchor.
                diag=np.longdouble(".189")+(right+left)/(mr*z)
                scale=np.longdouble(".189")+2*(f+np.r_[0.,f[:-1]])/mr
                guard=PAD*scale
                yield (center,width,amp), np.asarray(diag-guard,np.longdouble)

def cap(w,g,L,x,e,bank):
    sl=d.bands[4]; i=sl.start
    c=(np.asarray(w[4],np.longdouble)*g)**2*(1+PAD)
    W=np.asarray(w[4],np.longdouble)**2*(1-PAD)
    u=np.divide(np.asarray(L,np.longdouble)**2,np.asarray(g,np.longdouble)**2,out=np.zeros_like(c),where=g>0)*(1+PAD)
    B=np.longdouble(x)**2*(1+PAD)
    E=np.longdouble(e)**2*(1+PAD)
    if e<=0 or x<=0:return np.inf,None
    # Optimize lambda for fixed mu. Quantile only proposes a candidate:
    # re-evaluate q and the upper bound at that candidate in extended precision.
    cf,wf,uf=map(lambda a:np.asarray(a,float),(c,W,u))
    capmass=wf*uf
    n=np.arange(len(W))
    ans=np.inf
    best=None
    for profile,k in bank:
        kf=np.array(k,float)
        for mu in float(c.max())*np.geomspace(.002,3.,10):
            shear=mu*kf
            red=cf.copy()
            red[sl]-=shear
            b=np.maximum(red/wf,0.)
            order=np.argsort(-b)
            at=np.searchsorted(np.cumsum(capmass[order]),float(B),side="left")
            lm=max(0.,float((-shear).max()),b[order[at]] if at<len(order) else 0.)
            h=np.longdouble(mu)*k
            # Preserve q>=0 on the original field, including all outer cells.
            lm=max(np.longdouble(lm),np.max(-h/W[sl]))
            lm=np.nextafter(lm*(1+PAD),np.longdouble(np.inf))
            q=lm*W; q[sl]+=h
            assert np.all(q>=0)
            val=lm*B+np.longdouble(mu)*E+(np.maximum(c-q,0)*u).sum(dtype=np.longdouble)
            val=float(np.sqrt(val*(1+PAD)))
            if val<ans:ans=val;best=[*profile,float(mu),float(lm)]
    return ans,best

def witness(w,g,L,x,e):
    """Feasible points of this scalar-FV relaxation, not physical error fields."""
    sl=d.bands[4]; r=d.g.r[sl]
    M=d.o.W[sl]; root=np.sqrt(M)
    F=4*np.pi*d.loc.face[sl.start-1:sl.stop]
    ma=np.divide(L[sl],g[sl],out=np.zeros_like(M),where=g[sl]>0)
    centers=(161.,164.,166.,170.,176.,float(r[np.argmax(g[sl])]))
    values=[]
    for a in centers:
        for sig in (1.,2.,4.,6.,8.,12.,20.):
            raw=np.exp(-.5*((r-a)/sig)**2)*root
            if np.linalg.norm(raw)==0:continue
            for b in (.85,1.15,1.6,2.5):
                q=np.minimum(ma,b*x[4]*raw/np.linalg.norm(raw))
                phys=q/root
                nv=np.linalg.norm(w[:,sl]*q,axis=1)
                En=np.sqrt(.189*(q@q)+F@np.diff(np.r_[0.,phys,0.])**2)
                if En<=0:continue
                factor=min(1.,e/En,min(np.divide(x,nv,out=np.full_like(x,np.inf),where=nv>0)))*(1-2e-10)
                assert En*factor<=e and np.all(nv*factor<=x)
                act=q*factor
                assert np.all(act<=ma)
                values.append(float(np.linalg.norm(g[sl]*act))*(1-2e-10))
    return max(values,default=0.)

def study(step,march,table):
    bank=list(profiles()); small=controls()
    j0=ext.joint; init=cont.solve
    pair={}; out={}
    def joint(w,g,x):
        pair.update(w=w,g=g)
        return j0(w,g,x)
    def solve(*args,**kw):
        obs0=kw["budget_observer"]
        def obs(state,best,rem,jump,op,row,cr,ok):
            obs0(state,best,rem,jump,op,row,cr,ok)
            j=len(state.rows)-1
            if j<N-32:return
            e=state.rows[-1]["energia"][4]
            w=pair["w"]; g,L=pair["g"]; parts=[]
            for k in (2,3):
                x,old=state.fb_captures[k]
                v=min(max(rem)*x[4],np.linalg.norm(state.mask*(rem*x),axis=1)[4],state.feedback_terms["celular"][4],old[4])
                val,t=cap(w,g,L,x[4],e,bank)
                lower=witness(w,g,L,x,e)
                assert lower<=val*(1+5e-10)
                parts.append([v,min(v,val),val,t,lower])
            out[j]=dict(t=row["t"],j=j,partes=parts)
        kw["budget_observer"]=obs
        return init(*args,**kw)
    ext.joint,cont.solve=joint,solve
    try: run=mod.study(step,march,table,False)
    finally: ext.joint,cont.solve=j0,init
    assert run==BASE
    rows=BASE["presupuestos"][-32:]
    assert [z["j"] for z in rows]==list(out)
    np.testing.assert_array_equal([q["partes"][1][0] for q in out.values()],[r["aplicada"][4] for r in rows])
    hops=np.array([u["salto"] for u in rows])
    f=np.r_[np.cumprod(hops[:0:-1])[::-1],1.]
    w,r=d.geometry(); _,_,S,Q=d.floor_operator()
    co=d.Comparison("firmado",w,r,S,Q)
    chosen=np.array([q["partes"][1][:2] for q in out.values()]); pen=np.array(out[N-1]["partes"][0][:2])
    diff=chosen[:,0]-chosen[:,1]
    dx=diff.copy(); dx[-1]=pen[0]-pen[1]
    de=f@(co.E[:32,4][::-1]*diff); dx=f@(co.K[:32,4][::-1]*dx)
    x,e=np.array(rows[-1]["X"]),np.array(rows[-1]["E"])
    sp=p.banks(); before=float(max(p.env(sp,4,x,e)))
    x[4]-=dx; e[4]-=de
    after=float(max(p.env(sp,4,x,e)))
    assert before==BASE["ultima"]["punto"][4]
    lb=np.array([q["partes"][1][4] for q in out.values()])
    assert np.all(lb<=chosen[:,0]*(1+5e-10))
    dl=f@(co.E[:32,4][::-1]*(chosen[:,0]-lb))
    xx,ee=np.array(rows[-1]["X"]),np.array(rows[-1]["E"])
    ee[4]-=dl
    # The active conversion has lambda=0, but also remove all recent X in the
    # diagnostic lower envelope so other lambda forms do not spoil the claim.
    xx[4]-=f@(co.K[:32,4][::-1]*np.r_[chosen[:-1,0],pen[0]])
    witness_point=float(max(p.env(sp,4,xx,ee)))
    return dict(cribado_testigo=dict(recorte_max_E4=float(dl),punto_optimo_E4_solo_mayor_igual=witness_point,
                menor_fraccion_techo=float(np.min(lb/chosen[:,0]))),
        controles=small,n_perfiles=len(bank),n_mu=10,antes=before,despues=after,
        descuento_E4=float(de),descuento_X4=float(dx),cierra=bool(after<=d.tube),filas=list(out.values()))

if __name__=="__main__":
    cont.main(study,HERE/"cribado.json")
