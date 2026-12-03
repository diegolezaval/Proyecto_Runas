"""Sensibilidad finita por doble diferencia de flujos completos; no es un ensayo de descarga."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent
sys.path.insert(0, str(RES/"mision_extraccion_radial_20261124"))
import ejecutar as old

spec = importlib.util.spec_from_file_location("puerta_previa", RES/"retorno_radial_20261202/puerta.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

CONFIG = dict(principal=(512,.025,.0005), paso=(512,.025,.001),
              malla=(512,.05,.0005), caja=(576,.025,.0005))
DONORS = ("cargada", "gemela")
M = np.array([4.16036e-8,4.61906e-8])
ROUNDOFF = 1e-11
TIME = np.arange(1201)/4
BASE = "70e54c678630890f72150e792d3dcd579b8b4810"
COLS = ("s E Q E40 Q40 E60 Q60 FE40 FQ40 E40_positivo FE60 FQ60 E60_positivo"
        " Ecorona Qcorona").split()


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def state_sha(a):
    return hashlib.sha256(np.ascontiguousarray(a,dtype="<f8").tobytes()).hexdigest()


def put(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, allow_nan=False, indent=2)+"\n")


def grid(R,h):
    old.ensayo.RADIUS=R
    return old.ensayo.Grid(h)


def mean(a, lo, hi, k=1):
    return np.trapezoid(a[lo*4:hi*4+1:k], dx=k*.25,axis=0)/(hi-lo)


def measures(a):
    return dict(media=mean(a,260,300).tolist(), mitad_1=mean(a,260,280).tolist(),
                mitad_2=mean(a,280,300).tolist(), final=a[-1].tolist())


def envmax(a):
    return np.max(abs(a), axis=0)


def one(g, lib, name, k, case, pulse, state, out):
    R,h,dt=CONFIG[name]
    q,v=old.con_halo(state, g.n)
    profile=old.referencia(q).copy()
    initial=old.inventario(g,q,v,profile)
    q[:,1:-1]+=pulse[0]
    v[:,1:-1]+=pulse[1]
    p=old.inventario(g,q,v,profile)
    f=np.zeros(6)
    rows=np.empty((len(TIME),len(COLS)))
    n=round(.25/dt)
    for i,s in enumerate(TIME):
        if i:
            old.avanzar_libre(lib,g,q,v,dt,n,f)
            p=old.inventario(g,q,v,profile)
        rows[i]=[s,*p,*f,*(p[4:6]-p[2:4])]
    assert np.isfinite(rows).all() and np.isfinite(q).all() and np.isfinite(v).all()
    close40=rows[:,7:9]+(rows[:,3:5]-rows[0,3:5])
    close60=rows[:,10:12]+(rows[:,5:7]-rows[0,5:7])
    initial_applied=rows[0,1:7]-initial
    key=f"{name}_{k}_{case}"
    file=out/(key+".npy")
    np.save(file,rows,allow_pickle=False)
    final=out/(key+"_s300.npz")
    np.savez_compressed(final,s=300,R=R,h=h,dt=dt,q=q[:,1:-1],v=v[:,1:-1],F=f)
    info=dict(config=name,rampa=k,caso=case, pasos=n*(len(TIME)-1),
              sha256_serie=sha(file),sha256_q_final=state_sha(q[:,1:-1]),sha256_v_final=state_sha(v[:,1:-1]),
              sha256_npz_final=sha(final),sha256_pulso=state_sha(pulse),
              incremento_inicial_E_Q_E40_Q40_E60_Q60=initial_applied.tolist(),
              cierre_individual_max_r40=envmax(close40).tolist(),
              cierre_individual_max_r60=envmax(close60).tolist(),
              cambio_global_max_E_Q=envmax(rows[:,1:3]-rows[0,1:3]).tolist(),
              flujo_r40=measures(rows[:,7:9]), flujo_r60=measures(rows[:,10:12]))
    return rows,info


def evaluate(rows, ra, rb):
    obs={}
    vals={}
    for label in CONFIG:
        a,b=[{d:rows[label,k,d] for d in DONORS} for k in (ra,rb)]
        r={d:b[d][:,10:12]-a[d][:,10:12] for d in DONORS}
        I={d:b[d][:,5:7]-a[d][:,5:7] for d in DONORS}
        r40={d:b[d][:,7:9]-a[d][:,7:9] for d in DONORS}
        corona={d:b[d][:,13:15]-a[d][:,13:15] for d in DONORS}
        x=r["cargada"]-r["gemela"]
        j=I["cargada"]-I["gemela"]
        cl=x+(j-j[0])
        m=mean(x,260,300)
        vals[label]=m
        ortho={"media":m.tolist(),"max_desvio_final_280_300":envmax(x[1120:]-m).tolist(),
               "cambio_muestreo_media":abs(mean(x,260,300,2)-m).tolist()}
        obs[label] = dict(cargada=measures(r["cargada"]),gemela=measures(r["gemela"]),
                          diferencial=measures(x), inventario_menos_cambio=measures(j[0]-j),
                          diferencia_inicial_inventario_r60=j[0].tolist(),
                          diferencia_r40={d:measures(r40[d]) for d in DONORS},
                          diferencia_corona={d:measures(corona[d]) for d in DONORS},
                          cierre_diferencial_max=envmax(cl).tolist(),**{"observacion":ortho})
    nom=vals["principal"]
    var={k:abs(v-nom) for k,v in vals.items() if k!="principal"}
    closure=np.max([r["cierre_diferencial_max"] for r in obs.values()],axis=0)
    tails=np.max([abs(np.array(r["diferencial"][k])-vals[label])
                  for label,r in obs.items() for k in ("mitad_1","mitad_2","final")]
                 + [r["observacion"]["max_desvio_final_280_300"] for r in obs.values()],axis=0)
    quadrature=np.max([r["observacion"]["cambio_muestreo_media"] for r in obs.values()],axis=0)
    U=sum(var.values())+closure+tails+quadrature+ROUNDOFF
    lo=np.maximum(0.,abs(nom)-U)
    hi=abs(nom)+U
    verdict="negativo" if np.any(lo>M) else ("aprobado" if np.all(hi<=M) else "indeterminado")
    return dict(rampa_a=ra,rampa_b=rb,convencion="b−a; cargada−gemela", margen=M.tolist(),
                nominal=nom.tolist(), incertidumbre=U.tolist(), inferior_abs=lo.tolist(),
                superior_abs=hi.tolist(), dictamen=verdict,
                componentes_U=dict(**{k:v.tolist() for k,v in var.items()},balance=closure.tolist(),
                                   cola=tails.tolist(),cuadratura=quadrature.tolist(),redondeo=ROUNDOFF),
                controles=obs)


def diagnostico(out):
    out.mkdir(parents=True,exist_ok=False)
    inputs={p:s for s,p in (line.split(maxsplit=1) for line in (gate.OLD/"SHA256SUMS").read_text().splitlines())}
    evidence={}
    branches={}
    rows={}
    times={}
    pairs=[]
    tick=monotonic()
    with TemporaryDirectory() as cc:
        lib=old.compilar(cc)
        for first in (True,False):
            for label,(R,h,dt) in CONFIG.items():
                g=grid(R,h)
                l,sl=gate.read(R,h,"cargada",inputs)
                t,st=gate.read(R,h,"gemela",inputs)
                evidence[label]=dict(R=R,h=h,dt=dt,sha_cargada=sl,sha_gemela=st)
                raw=l-t
                for ramp in ((62,61) if first else (64,)):
                    w=gate.ramp(g.r,60,ramp)*(1-gate.ramp(g.r,350,360))
                    pulse=gate.reverse(raw*w)
                    assert not np.any(pulse[:,:,g.r<=60])
                    assert not np.any(pulse[:,:,g.r>=360])
                    # The same exact pulse goes on both distinct donor full fields.
                    for d,st in (("cargada",l),("gemela",t)):
                        stamp=monotonic()
                        x,info=one(g,lib,label,ramp,d,pulse,st,out)
                        rows[label,ramp,d]=x
                        branches[f"{label}_{ramp}_{d}"]=info
                        times[f"{label}_{ramp}_{d}"]=monotonic()-stamp
                        print(label,ramp,d,"s=300",f"{times[f'{label}_{ramp}_{d}']:.3f}s",flush=True)
            if first:
                pairs.append(evaluate(rows,62,61))
                p=pairs[0]
                print("ETAPA 1",p["dictamen"],p["nominal"],p["incertidumbre"],flush=True)
                if p["dictamen"]!="aprobado":
                    break
            else:
                pairs.extend([evaluate(rows,62,64),evaluate(rows,61,64)])
    states={p["dictamen"] for p in pairs}
    result="negativo" if "negativo" in states else ("indeterminado" if "indeterminado" in states else "aprobado")
    put(out/"RESULTADO.json",dict(base=BASE,protocolo_sha256=sha(HERE/"PROTOCOLO.md"),
                                  columnas=COLS,configuraciones=evidence,ramas=branches,parejas=pairs,
                                  se_ejecuto_64=len(pairs)>1,dictamen=result,fin_s=300,
                                  pasos_totales=sum(x["pasos"] for x in branches.values()),
                                  descarga_interpretada=False,captura=False,recarga=False,piloto=False))
    put(out/"COSTE.json",dict(segundos_por_rama=times,segundos_total=monotonic()-tick))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("salida", type=Path)
    diagnostico(p.parse_args().salida)
