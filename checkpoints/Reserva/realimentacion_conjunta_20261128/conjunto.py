"""Cotas de realimentación con cinco normas ponderadas y restricciones celulares."""
from pathlib import Path
import gzip,json,sys
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"umbral_ponderado_20261128"))
import ponderado as p
from formas import profile

d,cont,old=p.d,p.cont,p.old
with gzip.open(p.HERE/"resultado.json.gz","rt") as stream:
    BASE=json.load(stream)
N=len(BASE["filas"])
FIRST=N-32
BANDS=(3,4)
UROUND=np.longdouble("2e-12")
UP=lambda a: np.nextafter(a,np.longdouble(np.inf))

def evaluate_dual(weights,budget,c,cap,lam):
    """Return sqrt of a conservative dual objective; feasibility is not delegated."""
    W=np.asarray(weights,np.longdouble)*(1-UROUND)
    B=UP(np.asarray(budget,np.longdouble)*(1+UROUND))
    a=UP(np.asarray(c,np.longdouble)*(1+UROUND))
    C=UP(np.asarray(cap,np.longdouble)*(1+UROUND))
    t=np.asarray(lam,np.longdouble)
    assert np.all(t>=0)
    # W lower, a and box cap higher than evaluated coefficients;
    # left rounds downward, residual upper and positive.
    left=(t@W)*(1-UROUND)
    v=UP(np.maximum(a-left,0)+UROUND*a)
    objective_round=max(UROUND,8*np.finfo(np.longdouble).eps*(len(a)+len(t)+16))
    dual=UP(((t@B)+v@C)*(1+objective_round))
    assert np.all(left+v>=a)
    value=np.nextafter(float(np.sqrt(dual)),np.inf)
    margin=float(np.min((left+v-a)/a)) if len(a) else 0.
    return value,margin

def dual(weights,budget,objective,cap,target):
    inds=(cap>0)&(objective>0)
    if not inds.any():return 0.,0.
    W=weights[:,inds]; b=budget; c=objective[inds]; u=cap[inds]
    order=[target,*sorted([i for i in range(len(W)) if i!=target],key=lambda i:abs(i-target))]
    lam=np.zeros(len(W))
    best_obj=np.inf; best=lam.copy()
    for rep in range(6):
        for i in order if rep%2==0 else order[::-1]:
            lam[i]=0.
            r=c-lam@W
            keep=(r>0)&(W[i]>0)
            ratios=r[keep]/W[i,keep]
            gain=W[i,keep]*u[keep]
            s=np.argsort(-ratios,kind="stable")
            k=np.searchsorted(np.cumsum(gain[s]),b[i],side="left")
            if k<len(s):lam[i]=ratios[s[k]]
        val=float(lam@b+np.maximum(c-lam@W,0)@u)
        if val<best_obj:
            best_obj=val;best=lam.copy()
    return evaluate_dual(W,b,c,u,best)

def mixed_radius(centre,width):
    # Same as jac_box with the pure trilinear coefficient g removed.
    x,b,y=centre.T; dx,db,dy=width.T
    m=d.p.m; f=d.p.f
    lam,h=m.quartic,m.mixed
    gz=h*d.p.z
    da=2*abs(f+x)*dx+dx**2
    dbb=2*abs(b)*db+db**2
    dk=2*lam*(da+dbb)+abs(gz+h*y)*dy+.5*h*dy**2
    sq=np.sqrt(2)
    return np.array([dk+4*lam*da,4*lam*(abs(f+x)*db+abs(b)*dx+dx*db),
        sq*(abs(gz+h*y)*dx+h*abs(f+x)*dy+h*dx*dy),
        dk+4*lam*dbb,sq*(abs(gz+h*y)*db+h*abs(b)*dy+h*dy*db),h*(da+dbb)])

def split_gain(centre,width,box,tube,units):
    part=[mixed_radius(centre,width+s*box) for s in [0.,.5,1.]]
    M=d.blocks((part[0]+4*part[1]+part[2])/6)
    mixed=np.sqrt(M.sum(axis=2).max(axis=1)*M.sum(axis=1).max(axis=1))
    return (mixed+abs(d.p.m.trilinear)/np.sqrt(3)*(2*np.linalg.norm(width*units,axis=1)+tube))*(1+2e-11)

def checks():
    rng=np.random.default_rng(20261128)
    min_margin=1.
    errors=[]
    for k in range(100):
        n=17; W=rng.uniform(.005,1,(5,n)); c=rng.uniform(.001,1,n)
        cap=rng.uniform(0,1,n); cap[k%n]=0.
        x=rng.uniform(0,1,5)
        ans=linprog(-c,A_ub=W,b_ub=x,bounds=list(zip(np.zeros(n),cap)),method="highs")
        assert ans.success
        b,margin=dual(W,x,c,cap,k%5)
        assert b*b>=-ans.fun-2e-12
        errors.append(b*b+ans.fun)
        feasible=cap*rng.uniform(0,1,n)
        feasible*=min(1.,np.min(x/(W@feasible)))
        assert b*b>=c@feasible
        min_margin=min(min_margin,margin)
    units=np.array([np.sqrt(2),np.sqrt(2),1.])
    n=d.g.n
    centre=rng.normal(0,1e-5,(n,3))
    W=rng.uniform(0,2e-5,(n,3))
    B=np.full(n,1e-4)
    cap=split_gain(centre,W,B[:,None],B,units)
    for k in range(12):
        v=rng.normal(size=(n,3))
        v*= (B*rng.random(n)/np.linalg.norm(v,axis=1))[:,None]
        z=centre+rng.uniform(-1,1,(n,3))*W
        a=[d.columnas.jac_box(z+s*v/units,np.zeros_like(W))[0]
           for s in (.5-1/np.sqrt(12),.5+1/np.sqrt(12))]
        H=d.blocks((a[0]+a[1])/2-d.columnas.jac_box(centre,np.zeros_like(W))[0])
        assert np.all(abs(np.linalg.eigvalsh(H)).max(axis=1)<=cap)
    return dict(lp=100,max_holgura_sobre_optimo=float(max(errors)),margen_relativo_minimo=min_margin,
                muestras_matriciales=12*n)

def cells(ref,radii,cr):
    m=ref.m
    ext=d.bands[2].start
    box=np.repeat(radii,np.diff(d.indices))[:,None]*np.ones((1,3))
    sl=d.bands[0]
    pd=old.pad
    box[sl]=np.minimum(box[sl],pd*(m.diag*cr["D"]+m.kr*cr["Q"]+m.ur*cr["beta"])/ref.units)
    box=m.transition_box(box,cr["D"]*pd,cr["Q"]*pd,cr["beta"]*pd)
    R=np.minimum(d.columnas.jac_box(m.centre,m.width+box)[1],m.rad)
    mean=old.integrated(m.centre,m.width,box)
    R[:,ext:]=np.minimum(R[:,ext:],mean[:,ext:])
    M=d.blocks(R)
    M[:ext]+=abs(d.blocks(m.signed)[:ext])
    q=box*d.o.sw[:,None]*ref.units
    local=np.linalg.norm(np.einsum("nij,nj->ni",M,q),axis=1)
    gain=np.sqrt(M.sum(axis=2).max(axis=1)*M.sum(axis=1).max(axis=1))
    bb=np.repeat(radii,np.diff(d.indices))
    split=split_gain(m.centre,m.width,box,bb,ref.units)
    G=gain.copy();L=local.copy();outer=slice(d.bands[3].start,None)
    G[outer]=np.minimum(G[outer],split[outer])
    L[outer]=np.minimum(L[outer],G[outer]*np.minimum(np.linalg.norm(q[outer],axis=1),d.o.sw[outer]*bb[outer]))
    return ref.shapes,((gain,local),(G,L))

def cell_baseline(w,data,x):
    g,lc=data
    pd=old.pad
    out=[]
    for sl,X in zip(d.bands,x):
        out.append([pd*np.sqrt(old.q.wj.squared_dual(pd*wi*lc[sl],pd*wi*g[sl],pd*X)[0]) for wi in w[:,sl]])
    return pd*np.linalg.norm(out,axis=0)

def joint(w,data,x):
    g,lc=data
    # Error mass is canonical and already mass-normalized. Clipping its mass
    # loses no output: beyond local²/gain², the local cap is active.
    W=w*w
    u=np.divide(lc*lc,g*g,out=np.zeros_like(g),where=g>0)
    values=np.full(5,np.inf); margins=[]
    for i in BANDS:
        values[i],m=dual(W,x*x,W[i]*g*g,u,i)
        margins.append(m)
    return values,min(margins)

def run(step,march,table,variant=None):
    C=d.Comparison
    advance=C.advance
    init=cont.solve
    logs=[]
    data={}
    tcache=[]
    def solve(*args,**kw):
        obs0=kw["budget_observer"]
        cap_old=kw["feedback_refiner"]
        ref=cap_old.__self__
        def hook_ref(j,radii,current,cr):
            oldcap=cap_old(j,radii,current,cr)
            if j>=FIRST:
                if variant is None:
                    data[j]=(ref,np.array(radii),np.array(current["volumen"]),cr.copy(),oldcap.copy())
                else:
                    data[j]=cells(ref,radii,cr)
            return oldcap
        def instrument(self,*argv,**ka):
            tcache.clear()
            flags["cap"]=ka.get("feedback_cap")
            advance(self,*argv,**ka)
            if len(self.rows)-1>=FIRST and flags["cap"] is not None:
                self.fb_captures=[(x.copy(),value.copy()) for x,value in tcache]
        def cap(j,rho,mask,x):
            local,k=p.threshold(rho,mask,x)
            if j>=FIRST and flags["cap"] is not None:
                if variant is not None:
                    w,sets=data[j]
                    bound,margin=joint(w,sets[variant],x)
                    local=np.minimum(local,bound)
                tcache.append((x.copy(),local))
            return local
        def observe(state,best,rem,jump,op,row,cr,ok):
            obs0(state,best,rem,jump,op,row,cr,ok)
            j=len(state.rows)-1
            if j<FIRST:return
            x=np.array(state.rows[-1]["volumen"])
            e=np.array(state.rows[-1]["energia"])
            prev=state.feedback_terms
            assert len(state.fb_captures)==4
            entry=dict(j=j,t=row["t"],X=x.tolist(),E=e.tolist(),salto=jump,
                       aplicada=prev["aplicada"].tolist())
            if variant is None:
                ref,radii,initial_x,core,applied=data[j]
                w,sets=cells(ref,radii,core)
                np.testing.assert_allclose(cell_baseline(w,sets[0],initial_x),applied,rtol=4e-12,atol=1e-29)
                actualX,thresholdX=state.fb_captures[-2]
                appliedX=np.minimum.reduce([max(rem)*actualX,np.linalg.norm(state.mask*(rem*actualX),axis=1),
                                           prev["celular"],thresholdX])
                candidates=[]
                for combo in sets:
                    a,ma=joint(w,combo,x)
                    b,mb=joint(w,combo,actualX)
                    candidates.append(dict(nuevaE=np.minimum(a,prev["aplicada"]).tolist(),
                          nuevaX=np.minimum(b,appliedX).tolist(),margen_minimo=min(ma,mb)))
                entry.update(radii=radii.tolist(),anteriorX=appliedX.tolist(),candidatos=candidates)
            logs.append(entry)
        flags={}
        kw.update(energy_remainder_refiner=lambda j,c,w,b,r:p.band.integrated_bands(c,w,b,r),
                  feedback_diagnostic=True,iterative_feedback_refiner=cap,budget_observer=observe,feedback_refiner=hook_ref)
        C.advance=instrument
        try:return init(*args,**kw)
        finally:
            C.advance=advance
    cont.solve=solve
    try:
        march0,_=old.run(step,march,table,0,limit=N if variant is None else None)
    finally:cont.solve=init
    return march0,logs

def screening(log):
    x=np.array(log[-1]["X"]);e=np.array(log[-1]["E"])
    shapes,rates=d.geometry()
    _,_,S,r=d.floor_operator()
    obj=d.Comparison("firmado",shapes,rates,S,r)
    jumps=np.array([a["salto"] for a in log])
    mult=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.][:,None]
    K,E=obj.K[:32][::-1],obj.E[:32][::-1]
    def get(xx,ee):
        return [profile(i,old.rep.params[i],dict(X=xx,E=ee))[1]["cota"] for i in BANDS]
    np.testing.assert_allclose(get(x,e),BASE["filas"][-1]["punto"][3:],rtol=3e-12)
    results=[]
    for v in (0,1):
        dE=np.array([np.array(a["aplicada"])-a["candidatos"][v]["nuevaE"] for a in log])
        dX=dE.copy()
        dX[-1]=np.array(log[-1]["anteriorX"])-log[-1]["candidatos"][v]["nuevaX"]
        savingX=(K*mult*dX).sum(axis=0)
        savingE=(E*mult*dE).sum(axis=0)
        assert np.all(savingX>=0) and np.all(savingE>=0)
        limit=get(x-savingX,e-savingE)
        report=dict(cotas=limit,ahorro_X=savingX.tolist(),ahorro_E=savingE.tolist(),
                emisiones_con_ahorro=(dE>0).sum(axis=0).tolist(),
                cierra=bool(max(limit)<=d.tube))
        results.append(report)
    return results

def study(step,march,table):
    verify=checks()
    baseline,log=run(step,march,table)
    assert baseline["filas"]==BASE["filas"]
    assert baseline["prefijo"]==BASE["prefijo"]
    assert log[-1]["X"]==BASE["detalle_final"]["X"] and log[-1]["E"]==BASE["detalle_final"]["E"]
    assert all(a["radii"]==BASE["filas"][a["j"]]["radios"] for a in log)
    diag=screening(log)
    print("Cribado",json.dumps(diag),flush=True)
    choice=next((i for i,a in enumerate(diag) if a["cierra"]),None)
    result=dict(control=verify,frontera_previa=baseline["prefijo"],cribado=diag,observaciones=log,
                variante_causal=choice)
    if choice is not None:
        replay,actual=run(step,march,table,variant=choice)
        assert replay["filas"][:FIRST]==BASE["filas"][:FIRST]
        result.update(prefijo=replay["prefijo"],ultima=replay["filas"][-1],
                      marcha=replay["filas"][FIRST:],presupuestos=actual)
        print("Marcha",result["prefijo"],result["ultima"]["punto"],flush=True)
    return result

if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
