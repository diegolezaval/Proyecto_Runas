"""Ventanas alternativas de prueba, con recálculo de todos los términos."""
import json
import numpy as np
from scipy.sparse import diags
import medir_sx as s

ext,old,cont,d,work=s.ext,s.old,s.cont,s.d,s.work
core=old.q.core
face=old.q.wj.face
assert face.core is core and work.gram.core is core

def change_window(ratio,fraction=.20):
    assert 0 < fraction <= .5
    t=np.clip((d.g.r-12)/26,0.,1.)
    z=np.minimum(t,1.-t)
    x=np.minimum(z/fraction,1.)
    p=np.where(z<fraction,fraction*(x**3-.5*x**4),(z-fraction/2))/(1.-fraction)
    w=(1.-ratio)*core.w+ratio*np.where(t<=.5,1.-p,p)
    assert np.all((w>=0)&(w<=1)) and np.all(np.diff(w)<=0)
    assert np.array_equal(w[(t==0)|(t==1)],core.w[(t==0)|(t==1)])
    D=diags(w)
    C=(core.o.T@D-D@core.o.T).tocsc()
    for a,b in zip(C.nonzero(),core.comm.nonzero(),strict=True):
        np.testing.assert_array_equal(a,b)
    return w,D,C

def run(step,march,table,blend,fraction=.20):
    before=(core.w,core.diag,core.comm)
    init=work.Model.__init__
    w=change_window(blend,fraction)
    core.w,core.diag,core.comm=w
    try:
        # Same scalar FV metric and positive residual-adjusted check.
        metric=face.metric()
        gamma=metric["gamma"]
        test=0.10132134229859249 if blend==.70 else 0.0956594271174881
        if fraction==.20:
            assert abs(gamma-test)<3e-13
        def constructor(self,unused):
            return init(self,gamma)
        work.Model.__init__=constructor
        ans,hist=ext.run(step,march,table,variant=1)
        assert ans["filas"][0]["t"]==d.h
        spans={str(q["t"]):q["punto"] for q in ans["filas"] if q["t"] in (24.875,25.,25.125,25.25,25.5,26.)}
        curvature=float(np.max(abs(d.g.A@w[0])))
        return dict(fraccion_rampa=blend,metrica=metric,curvatura=curvature,prefijo=ans["prefijo"],
                    comparacion=spans,ultima=ans["filas"][-1],filas=ans["filas"],presupuestos=hist)
    finally:
        work.Model.__init__=init
        core.w,core.diag,core.comm=before

def study(step,march,table):
    measured=json.loads((s.HERE/"sx.json").read_text())
    assert not measured["cribado"]["cierra"]
    result={}
    for label,blend in (("mezcla",.70),("rampa",1.)):
        q=run(step,march,table,blend)
        result[label]=q
        print(label,q["prefijo"],q["ultima"]["punto"],flush=True)
    return result

if __name__=="__main__":
    cont.main(study,s.HERE/"ventanas.json")
