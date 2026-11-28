"""Integra el radio solo en el resto de la comparación de bandas."""
from pathlib import Path
import sys,json
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"jacobiano_integrado_20261128"))
import medir_integral as old
d,cont=old.d,old.cont
saved=json.loads((old.HERE/"resultado.json").read_text())
end=saved["filas"][-1]["t"]
last=round(end/d.h)-1
cell_first=round(saved["activacion"]/d.h)-1

def integrated_bands(centre,width,cells,rem):
    # The signed centre is unchanged. Component radii majorize each entry
    # of the integrated residual; its symmetric majorant gives a row norm.
    result=rem.copy()
    rad=d.blocks(old.integrated(centre,width,cells))
    result[2:]=np.minimum(rem[2:],[(1+2e-12)*rad[s].sum(axis=2).max() for s in d.bands[2:]])
    return result

def trial(step,march,table,first,limit=None,force=False,screen=False):
    solve0=cont.solve
    data={}
    def solve(*args,**kw):
        policy=kw["radii_policy"]
        start=policy.start
        limits=kw["budget_observer"]
        evaluated={}
        def start_at(j,ladder,idx,log):
            idx=start(j,ladder,idx,log)
            if force and j==last:
                return np.searchsorted(ladder,saved["filas"][-1]["radios"])
            return idx
        def refiner(j,c,w,b,rem):
            if j<min(first,last-31) and screen:return rem
            if j<first and not screen:return rem
            avg=integrated_bands(c,w,b,rem)
            evaluated[j]=(rem.copy(),avg)
            return rem if screen else avg
        def observe(state,best,rem,jump,op,row,cr,ok):
            limits(state,best,rem,jump,op,row,cr,ok)
            j=len(state.rows)-1
            if j in evaluated:
                before,after=evaluated[j]
                t=state.feedback_terms
                assert t["celular"] is not None
                np.testing.assert_array_equal(t["aplicada"],np.minimum.reduce([t["global_"],t["mascara"],t["celular"]]))
                X=np.array(state.rows[-1]["volumen"])
                alternate=np.minimum.reduce([max(after)*X,np.linalg.norm(state.mask*(after*X),axis=1),t["celular"]])
                assert np.all(alternate<=t["aplicada"]*(1+2e-12)+1e-30)
                data[j]=dict(t=row["t"],salto=jump,rho_antes=before.tolist(),rho_media=after.tolist(),
                             ramas={k:v.tolist() for k,v in t.items()},realimentacion_proyectada=alternate.tolist(),
                             X=X.tolist(),E=state.rows[-1]["energia"])
        policy.start=start_at
        kw.update(energy_remainder_refiner=refiner,feedback_diagnostic=True,budget_observer=observe)
        return solve0(*args,**kw)
    cont.solve=solve
    try:return *old.run(step,march,table,cell_first,limit=limit),data
    finally:cont.solve=solve0

def bounds(X,E):
    out=[]
    for b,ps in old.rep.params.items():
        a=np.array(ps,dtype=np.longdouble)
        cof=np.array([old.coefficient(b,*p)[0] for p in ps])
        X,E=np.asarray(X,np.longdouble),np.asarray(E,np.longdouble)
        budget=np.sqrt(E[b]**2+a[:,1]*X[b]**2+a[:,2]*E[7-b]**2)
        out.append(float((cof*np.asarray(budget,float)[:,None]*(1+2e-12)).min(axis=0).max()))
    return out

def study(step,march,table):
    controls=old.controls()
    control,_,raw=trial(step,march,table,last+1,limit=last+1,force=True,screen=True)
    assert control["filas"][cell_first:]==saved["filas"]
    prior=control["filas"]
    fixed,_,d1=trial(step,march,table,last,limit=last+1,force=True)
    assert fixed["filas"][:-1]==prior[:-1] and fixed["filas"][-1]["radios"]==prior[-1]["radios"]
    print("control y fijo",prior[-1]["punto"],fixed["filas"][-1]["punto"],flush=True)
    rows=list(raw.values())
    delta=np.array([np.array(a["ramas"]["aplicada"])-a["realimentacion_proyectada"] for a in rows])
    jumps=np.array([a["salto"] for a in rows])
    mult=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]
    shapes,rates=d.geometry()
    _,_,S,r=d.floor_operator()
    obj=d.Comparison("firmado",shapes,rates,S,r)
    ES=delta*mult[:,None]*obj.E[:len(rows)][::-1]
    XS=delta*mult[:,None]*obj.K[:len(rows)][::-1]
    X,E=(np.array(rows[-1][key]) for key in ("X","E"))
    screen=[]
    for n in [1,4,8,16,32]:
        de,dx=ES[-n:].sum(axis=0),XS[-n:].sum(axis=0)
        screen.append(dict(emisiones=n,cota=bounds(X-dx,E-de),dE=de.tolist(),dX_estimativo=dx.tolist()))
    if fixed["filas"][-1]["aceptado"]:
        begin=last
    else:
        begin=last+1-next((p["emisiones"] for p in screen[1:] if max(p["cota"])<=d.tube),32)
    causal,_,series=trial(step,march,table,begin)
    assert causal["filas"][:begin]==prior[:begin]
    print("marcha",causal["prefijo"],"inicio",(begin+1)*d.h,flush=True)
    return dict(controles=controls,control=prior[-1],fijo=fixed["filas"][-1],
                contabilidad_fija=[raw[last],d1[last]],historial_fijo=rows,
                sensibilidad_no_certificada=screen,activacion=(begin+1)*d.h,
                prefijo=causal["prefijo"],filas=causal["filas"][begin:],
                ramas_final=series[max(series)])
if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
