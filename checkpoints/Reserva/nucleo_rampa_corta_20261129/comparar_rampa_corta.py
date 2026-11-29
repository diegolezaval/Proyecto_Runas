"""Two alternative ramp widths, archived radii first, then adaptive replay."""
from pathlib import Path
import json,sys
import numpy as np
import auditar_nucleo_actual as audit
signed,cont,d=audit.signed,audit.cont,audit.d
mod=signed.ledger.mod
v=mod.s.m.v
BASE=audit.BASE
N=audit.N
START=mod.ext.FIRST

def run(step,march,table,fraction,fixed):
    native=v.run
    solver=cont.solve
    metrics={}
    ref=BASE["filas"]
    def selected(step,march,table,ratio):
        ans=native(step,march,table,ratio,fraction=fraction)
        metrics.update(metric=ans["metrica"],curvature=ans["curvatura"])
        return ans
    def solve(*args,**kw):
        policy=kw["radii_policy"]
        start,test=policy.start,policy.test
        def fixed_start(j,ladder,idx,log):
            proposed=start(j,ladder,idx,log)
            if j<START:return proposed
            c=ref[j-START]["radios"]
            idx=np.searchsorted(ladder,c)
            np.testing.assert_array_equal(ladder[idx],c)
            return idx
        def fixed_test(j,ladder,idx,entry,pt,cr,**ka):
            ok,out=test(j,ladder,idx,entry,pt,cr,**ka)
            return (True,idx) if j>=START else (ok,out)
        if fixed:
            policy.start,policy.test=fixed_start,fixed_test
            kw["limit"]=N
        try:return solver(*args,**kw)
        finally:policy.start,policy.test=start,test
    v.run=selected
    cont.solve=solve
    try:ans=signed.study(step,march,table,True)
    finally:cont.solve=solver; v.run=native
    if fixed:
        for i,r in enumerate(ans["filas"]):
            assert r["radios"]==ref[i]["radios"]
    key={.12:.08696348085,.10:.08503103794321328}
    assert abs(metrics["metric"]["gamma"]-key[fraction])<5e-10
    return dict(resultado=ans,**metrics)

def study(step,march,table):
    book=json.loads((audit.HERE/"auditoria.json").read_text())
    target=book["contrastes"]["solos_recortes_caras"]["32"]["fase_variable"]
    assert target is not None and abs(target-.081961)<1e-5
    out={}
    for fraction in (.12,.10):
        z=run(step,march,table,fraction,True)
        out[str(fraction)]=dict(fijo=z)
    for fraction in (.12,.10):
        z=out[str(fraction)]["fijo"]["resultado"]
        if z["prefijo"]>=BASE["ultima"]["t"]:
            out[str(fraction)]["causal"]=run(step,march,table,fraction,False)
    return out

if __name__=="__main__":
    cont.main(study,audit.HERE/"rampas.json")
