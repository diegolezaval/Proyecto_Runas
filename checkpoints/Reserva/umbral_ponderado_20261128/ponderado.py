"""Umbral ponderado en la comparación, sin tocar el inicializador."""
from pathlib import Path
from decimal import Decimal,localcontext
import json,gzip,sys,numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"integracion_desde_cero_20261128"))
import desde_cero as prior
band,d,cont=prior.old,prior.d,prior.cont
old,first=band.old,0
with gzip.open(prior.HERE/"resultado.json.gz","rt") as stream:
    archive=json.load(stream)
target=archive["filas"][-1]
last=round(target["t"]/d.h)-1

def threshold(rho,mask,x):
    r,m,v=(np.asarray(t,np.longdouble) for t in (rho,mask,x))
    levels=np.r_[np.longdouble(0),r]
    gap=np.maximum(r[None,:]-levels[:,None],0)*(r[None,:]+levels[:,None])
    sq=levels[:,None]**2*v[None,:]**2+gap@(m*v[None,:]).T**2
    k=sq.argmin(axis=0)
    raw=np.sqrt(sq[k,np.arange(len(v))])
    # All terms are nonnegative. Widen relative to rounding of the
    # binary input values, even on hosts where longdouble is binary64.
    rounded=np.asarray(raw*(1+np.longdouble("2e-12")),float)
    return np.where(rounded>0,np.nextafter(rounded,np.inf),0.),np.asarray(levels[k],float)

def controls():
    rng=np.random.default_rng(20261128)
    highest=0.
    for case in range(256):
        r=rng.random(5) if case%7 else np.full(5,.125)
        m=rng.random((5,5))
        m[m<.3]=0
        np.fill_diagonal(m,1)
        x=rng.random(5) if case%11 else np.zeros(5)
        co,win=threshold(r,m,x)
        np.testing.assert_allclose(threshold(np.full(5,.125),m,x)[0],.125*x,rtol=3e-12,atol=0.)
        with localcontext() as ctx:
            ctx.prec=70
            R=list(map(lambda a:Decimal.from_float(float(a)),r))
            X=list(map(lambda a:Decimal.from_float(float(a)),x))
            for i in range(5):
                W=[Decimal.from_float(float(y)) for y in m[i]]
                v=min(t*t*X[i]**2+sum(max(a*a-t*t,0)*(w*b)**2 for a,w,b in zip(R,W,X))
                    for t in [Decimal(0),*R]).sqrt()
                assert Decimal.from_float(float(co[i]))>=v
                if v:highest=max(highest,float(Decimal.from_float(float(co[i]))/v-1))
        # Manufactured disjoint masses with admissible weighted budgets.
        a=rng.random(5)
        local_mask=m*rng.random((5,5))
        np.fill_diagonal(local_mask,1)
        budgets=np.linalg.norm(local_mask*a,axis=1)*(1+4e-15)
        got,_=threshold(r,m,budgets)
        exact=np.linalg.norm(local_mask*(r*a),axis=1)
        assert np.all(got>=exact)
    return dict(casos=256,max_exceso_relativo=highest)

def run(step,march,table,activation,limit=None,force=False):
    solve0=cont.solve
    records={}
    memo={}
    def solve(*args,**kw):
        policy=kw["radii_policy"]
        start=policy.start
        observer=kw["budget_observer"]
        def start_at(j,ladder,idx,log):
            idx=start(j,ladder,idx,log)
            if force and j==last:return np.searchsorted(ladder,target["radios"])
            return idx
        def averaged(j,c,w,b,rem):
            return band.integrated_bands(c,w,b,rem)
        def cap(j,rho,mask,x):
            if j<activation:return None
            val,k=threshold(rho,mask,x)
            memo[j]=(val,k)
            return val
        def observe(state,best,rem,jump,op,row,cr,ok):
            observer(state,best,rem,jump,op,row,cr,ok)
            j=len(state.rows)-1
            t=state.feedback_terms
            prev=np.minimum.reduce([t["global_"],t["mascara"],t["celular"]])
            if j in memo:
                val,k=memo[j]
                np.testing.assert_array_equal(np.minimum(prev,val),t["aplicada"])
            else:
                val,k=prev,np.zeros(len(prev))
                np.testing.assert_array_equal(prev,t["aplicada"])
            final=state.rows[-1]
            records[j]=dict(t=row["t"],X=final["volumen"],E=final["energia"],salto=jump,
                            prev_en_iter=prev.tolist(),umbral=k.tolist(),
                            valor_ponderado=val.tolist(),aplicada=t["aplicada"].tolist(),rho=rem.tolist())
        policy.start=start_at
        kw.update(energy_remainder_refiner=averaged,feedback_diagnostic=True,
                  iterative_feedback_refiner=cap,budget_observer=observe)
        return solve0(*args,**kw)
    cont.solve=solve
    try:
        replay,_=old.run(step,march,table,0,limit=limit)
        return replay,records
    finally:cont.solve=solve0

def study(step,march,table):
    verified=controls()
    ctrl,tr0=run(step,march,table,last+1,limit=last+1,force=True)
    assert ctrl["filas"]==archive["filas"] and ctrl["prefijo"]==archive["prefijo"]
    fixed,tr1=run(step,march,table,last,limit=last+1,force=True)
    assert fixed["filas"][:-1]==ctrl["filas"][:-1] and fixed["filas"][-1]["radios"]==target["radios"]
    f=fixed["filas"][-1]
    print("fijo",f["aceptado"],f["punto"],flush=True)
    # Causal replay justified only if the fixed comparison closes the row.
    if f["aceptado"]:
        marched,trace=run(step,march,table,0)
    else:
        marched,trace=fixed,tr1
    print("marcha",marched["prefijo"],marched["filas"][-1]["punto"],flush=True)
    return dict(controles=verified,control=target,fijo=f,presupuestos=[tr0[last],tr1[last]],
        prefijo=marched["prefijo"],causal=bool(f["aceptado"]),filas=marched["filas"],
        detalle_final=trace[max(trace)])
if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
