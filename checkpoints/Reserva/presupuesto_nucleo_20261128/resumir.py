"""Resumen y sensibilidad de las emisiones Sx y realimentación en la primera celda."""
import json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
a=json.loads((HERE/"resultado.json").read_text())
q=a["core"]
f=a["ultima"]
h=q[1]["t"]-q[0]["t"]
pad=1+2e-11
faces=np.array([r["caras"] for r in q])
I,Z=np.array([r["trabajo"] for r in q]).T
F=np.array([r["F"] for r in q])
NL=np.array([r["no_lineal"] for r in q])
gamma=f["gamma"]
assert all(r["r_max"]==f["r_max"] for r in q)
assert all(r["rama_cara"]=="E" for r in q)
base=np.minimum(F+NL+faces,pad*(F+pad*np.hypot(I,Z+faces)))
m=np.array(f["punto_term"])/[f["D"],f["Q"],f["beta"]]
def effect(source,scale, rows):
    ceiling=faces-scale*gamma*source
    ceiling[:-rows]=faces[:-rows]
    bound=np.minimum(F+NL+ceiling,pad*(F+pad*np.hypot(I,Z+ceiling)))
    dd=h*np.cumsum(base-bound)
    db=0.
    for r,v in zip(q,dd):
        c,_,s=r["coef_fase"]
        db=0. if r["rama_beta"]=="volumen" else s*(db+h*c*v)
    return float(pad*(m[0]*(f["D"]-dd[-1])+np.hypot(m[1]*f["Q"],m[2]*(f["beta"]-db))))
out={}
for i,name in ((1,"realimentacion"),(2,"Sx")):
    b=np.array([r["ultimas_32"][i] for r in a["E1_historial"]])
    lo,hi=0.,1.
    assert abs(effect(b,0,32)-f["punto"])<1e-19
    assert effect(b,1,32)<1e-4
    for _ in range(52):
        md=(lo+hi)/2
        if effect(b,md,32)>1e-4:lo=md
        else:hi=md
    out[name]=dict(fraccion_en_celda_maxima=hi, cota_celda_con_recorte_25pct=effect(b,.25,32))
r={k:a[k] for k in ["prefijo","n_filas","radios","ultima","contrastes","orden_D","orden_Q","orden_fase","orden_E1","E1_retardos"]}
r["historial_final"]=a["acumulado"][-1]
r["E1_final"]=a["E1_historial"][-1]
r["contraste_fuentes_celda_maxima"]=out
(HERE/"resumen.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n")
print(out)
