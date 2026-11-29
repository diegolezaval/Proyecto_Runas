"""Optimistic test at fixed history: allow neighboring recent E to vanish too."""
import json
import numpy as np
import cribar_dual_fv as v

h=v.BASE["presupuestos"][-32:]
s=h[-1]
result=json.loads((v.HERE/"cribado.json").read_text())
x,e=np.array(s["X"]),np.array(s["E"])
f=np.array([q["salto"] for q in h])
f=np.r_[np.cumprod(f[:0:-1])[::-1],1.]
weights,r=v.d.geometry()
_,_,S,Q=v.d.floor_operator()
co=v.d.Comparison("firmado",weights,r,S,Q)
x4=f@(co.K[:32,4][::-1]*np.r_[[q["aplicada"][4] for q in h[:-1]],result["filas"][-1]["partes"][0][0]])
e3=f@(co.E[:32,3][::-1]*np.array([q["aplicada"][3] for q in h]))
x[4]-=x4
e[4]-=result["cribado_testigo"]["recorte_max_E4"]
bank=v.p.banks()
env=lambda:float(max(v.p.env(bank,4,x,e)))
assert env()==result["cribado_testigo"]["punto_optimo_E4_solo_mayor_igual"]
e[3]-=e3
good=env()
assert good>v.d.tube
print(json.dumps(dict(recorte_total_X4_reciente=float(x4),recorte_total_E3_reciente=float(e3),
    cota_optimista_mixta=good,cierra=False),separators=(",",":")))
