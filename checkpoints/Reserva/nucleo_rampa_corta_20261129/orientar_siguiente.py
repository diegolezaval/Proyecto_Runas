"""First-cell control and frozen next targets on both archived ramps."""
import json
import numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent

def evaluate(a,metric):
    s=a["resultado"]
    c=[z["nucleo"] for z in s["filas"]]
    fr=np.array([e["cara"] for e in c])
    D=np.array([e["D"] for e in c])
    Q=np.array([e["Q"] for e in c])
    beta=np.array([e["beta"] for e in c])
    cutoff=[e["punto"][0] for e in s["filas"]]
    factors=np.array(metric["punto_term"])/np.array([metric["D"],metric["Q"],metric["beta"]])
    pad=1+2e-11
    cD,cQ,scale=metric["coef_fase"]
    calc=pad*(factors[0]*D+np.hypot(factors[1]*Q,factors[2]*beta))
    np.testing.assert_allclose(calc,cutoff,rtol=6e-12,atol=0)
    np.testing.assert_allclose(beta[1:],(beta[:-1]+.125*(cD*D[1:]+cQ*Q[1:]+
        np.array([e["cinematica"] for e in c[1:]])))*scale,rtol=6e-12,atol=0)
    E1=np.array([q["E"][1] for q in s["presupuestos"]])
    np.testing.assert_allclose(a["metric"]["gamma"]*E1,fr,rtol=6e-12,atol=0)
    I,Z=np.array([[e["trabajo_conjunto"]["interior"],e["trabajo_conjunto"]["transicion"]] for e in c]).T
    F=np.array([e["prescrita"] for e in c]); ln=np.array([e["no_lineal"] for e in c])
    def work(f):return np.minimum(F+ln+f,pad*(F+pad*np.hypot(I,Z+f)))
    target=work(fr)
    def cost(f):
        DD=np.cumsum(.125*(target-work(f)))
        B=0.
        for v in DD:B=scale*(B+.125*cD*v)
        return float(pad*(factors[0]*(D[-1]-DD[-1])+np.hypot(factors[1]*Q[-1],factors[2]*(beta[-1]-B))))
    def one(n):
        f=fr.copy(); f[:-n]=0.
        end=cost(fr-f)
        if end>1e-4:return [end,None]
        lo,hi=0.,1.
        for _ in range(53):
            m=(hi+lo)/2
            if cost(fr-m*f)>1e-4:lo=m
            else:hi=m
        return [end,hi]
    return dict(cota_original=cost(fr),E1=float(E1[-1]),cara=float(fr[-1]),punto_D=float(factors[0]*D[-1]),
        radios=s["ultima"]["radios"],recorte_fijo={str(i):one(i) for i in (1,8,16,32,len(fr))})

if __name__=="__main__":
    j=json.loads((HERE/"rampas.json").read_text())
    a=json.loads((HERE/"auditoria.json").read_text())
    out={k:evaluate(v["causal"],a["ultima"]) for k,v in j.items() if "causal" in v}
    a,b=out["0.12"],out["0.1"]
    g,h=[j[k]["causal"]["metric"]["gamma"] for k in ("0.12","0.1")]
    d_gamma=(g-h)*(a["E1"]+b["E1"])/2
    d_e=(a["E1"]-b["E1"])*(g+h)/2
    np.testing.assert_allclose(d_gamma+d_e,a["cara"]-b["cara"],rtol=6e-12)
    out["diferencia_caras_ultima"]={"gamma":d_gamma,"E1":d_e,"fraccion_gamma":d_gamma/(d_gamma+d_e)}
    print(json.dumps(out,separators=(",",":"),allow_nan=False))
