"""Reconstrucción espacial y objetivo de presupuesto a caja fija; no cambia la marcha."""
import json
import numpy as np
import medir_sx as s
from formas import coefficient

d,old=s.d,s.old
a=json.loads((s.HERE/"ventanas.json").read_text())
par=np.array(old.rep.params[4],np.longdouble)
arr=np.stack([coefficient(4,*v)[0] for v in old.rep.params[4]])
shapes,rates=d.geometry()
_,_,S,q=d.floor_operator()
c=d.Comparison("firmado",shapes,rates,S,q)
result={}
for k,z in a.items():
    history=z["presupuestos"]
    last=history[-1]
    x,e=np.array(last["X"]),np.array(last["E"])
    def evaluate(energy):
        m=np.sqrt(np.longdouble(energy[4])**2+par[:,1]*np.longdouble(x[4])**2+par[:,2]*np.longdouble(energy[3])**2)
        bank=arr*np.asarray(m,float)[:,None]*(1+2e-12)
        env=bank.min(axis=0)
        at=env.argmax()
        return float(env[at]),float(d.g.r[d.bands[4]][at]),np.asarray(par[bank[:,at].argmin()],float).tolist()
    point,r,param=evaluate(e)
    assert point==z["ultima"]["punto"][4]
    lo,hi=0.,e[4]
    for _ in range(52):
        mid=(lo+hi)/2
        candidate=e.copy()
        candidate[-1]-=mid
        if evaluate(candidate)[0]>d.tube:lo=mid
        else:hi=mid
    hops=np.array([u["salto"] for u in history])
    weights=np.r_[np.cumprod(hops[1:][::-1])[::-1],1.]*c.E[:len(history),4][::-1]
    applied=np.array([u["aplicada"][4] for u in history])*weights
    accumulated=float(applied[-32:].sum())
    result[k]=dict(t=last["t"],forma=param,r=r,cota=point,X=last["X"],E=last["E"],
                   reduccion_E4_necesaria=float(hi),realimentacion_E4_32=accumulated,
                   recorte_relativo_E4_diag=float(hi/e[4]),recorte_relativo_realimentacion_32_diag=float(hi/accumulated))
(s.HERE/"orientacion.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
