"""Activa los dos mayorantes integrados desde la primera fila, con control."""
import json
from pathlib import Path
from importlib.util import module_from_spec,spec_from_file_location
import numpy as np
HERE=Path(__file__).resolve().parent
pb=HERE.parent/"realimentacion_bandas_20261128"
spec=spec_from_file_location("bandas_integradas_publicadas",pb/"comparar.py")
old=module_from_spec(spec)
spec.loader.exec_module(old)
d,cont=old.d,old.cont
previous=json.loads((pb/"resultado.json").read_text())
begin=round(previous["activacion"]/d.h)-1

def summarize(row,detail):
    r=detail["ramas"]
    names=("global_","mascara","celular")
    winners=np.argmin(np.asarray([r[k] for k in names]),axis=0)
    return dict(t=row["t"],aceptado=row["aceptado"],punto=row["punto"],radios=row["radios"],
                rama=[names[i] for i in winners],banda_global=int(np.argmax(r["rem"])),
                coef_global=max(r["rem"]),X=detail["X"],E=detail["E"])

def candidate(row,detail):
    shape,_=d.geometry()
    masks=np.array([[max(w[s]) for s in d.bands] for w in shape],np.longdouble)
    x=np.asarray(detail["X"],np.longdouble)
    r=np.asarray(detail["ramas"]["rem"],np.longdouble)
    t=np.r_[np.longdouble(0),r]
    candidates=np.sqrt(t[:,None]**2*x[None,:]**2+
        np.maximum(0,r[None,:]**2-t[:,None]**2)@(masks*x[None,:]).T**2)
    np.testing.assert_allclose(candidates[0],detail["ramas"]["mascara"],rtol=2e-14,atol=1e-29)
    np.testing.assert_allclose(candidates[1+r.argmax()],detail["ramas"]["global_"],rtol=2e-14,atol=1e-29)
    idx=candidates.argmin(axis=0)
    supply=np.asarray(candidates[idx,np.arange(len(x))],float)*(1+2e-12)
    nominal=np.asarray(detail["ramas"]["aplicada"])
    return dict(t=row["t"],umbral=np.asarray(t[idx],float).tolist(),
                estimativo=np.minimum(supply,nominal).tolist(),previo=nominal.tolist())

def study(step,march,table):
    control,_,trace=old.trial(step,march,table,begin)
    assert control["filas"][begin:]==previous["filas"] and control["prefijo"]==previous["prefijo"]
    assert trace[max(trace)]==previous["ramas_final"]
    start=old.cell_first
    try:
        old.cell_first=0
        full,_,book=old.trial(step,march,table,0)
    finally:
        old.cell_first=start
    assert full["filas"][0]["t"]==d.h
    assert len(book)==len(full["filas"])
    idx=len(full["filas"])-1
    assert (full["filas"][-1]["t"]==40 or not full["filas"][-1]["aceptado"])
    history=[summarize(r,book[j]) for j,r in enumerate(full["filas"])]
    by_time={r["t"]:r for r in control["filas"]}
    compare=[]
    for r in full["filas"]:
        if r["t"] in (20.,21.,22.,23.,23.25,23.375) and r["t"] in by_time:
            compare.append(dict(t=r["t"],control=by_time[r["t"]]["punto"],nuevo=r["punto"]))
    print("marcha",full["prefijo"],history[-1],flush=True)
    return dict(control=control["filas"][-1],prefijo=full["prefijo"],comparacion=compare,
                historial=history,filas=full["filas"],detalle_final=book[idx],
                cribado_condicional=candidate(full["filas"][-1],book[idx]))

if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
