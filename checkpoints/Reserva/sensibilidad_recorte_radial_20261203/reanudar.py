"""Reanuda una ejecución interrumpida validando pares de serie/estado completos."""
import json
from pathlib import Path
import sys
from time import monotonic
import numpy as np
sys.path.remove(str(Path(__file__).resolve().parent))
import diagnostico as t

src_path=Path(sys.argv[1])
out=Path(sys.argv[2])
measurements=out.with_name(out.name+"_tiempos")
measurements.mkdir(exist_ok=True)
normal=t.one


def resume(g,lib,name,k,case,pulse,state,out):
    key=f"{name}_{k}_{case}"
    file=out/(key+".npy")
    final=out/(key+"_s300.npz")
    files=(file,final)
    previous_pair=tuple(src_path/p.name for p in files)
    if all(p.exists() for p in previous_pair):
        for s,p in zip(previous_pair,files):
            if s!=p: p.write_bytes(s.read_bytes())
    if not all(p.exists() for p in files):
        stamp=monotonic()
        result=normal(g,lib,name,k,case,pulse,state,out)
        t.put(measurements/(key+".json"),{"segundos":monotonic()-stamp})
        return result
    R,h,dt=t.CONFIG[name]
    rows=np.load(file,allow_pickle=False)
    assert rows.shape==(len(t.TIME),len(t.COLS))
    np.testing.assert_array_equal(rows[:,0],t.TIME)
    assert np.isfinite(rows).all()
    with np.load(final,allow_pickle=False) as z:
        assert (z["s"],z["R"],z["h"],z["dt"])==(300,R,h,dt)
        q,v,f=(z[k].copy() for k in ("q","v","F"))
        assert q.shape==v.shape==(3,g.n) and np.isfinite(q).all() and np.isfinite(v).all()
    np.testing.assert_array_equal(f,rows[-1,7:13])
    q0,v0=t.old.con_halo(state,g.n)
    profile=t.old.referencia(q0).copy()
    initial=t.old.inventario(g,q0,v0,profile)
    q0[:,1:-1]+=pulse[0]
    v0[:,1:-1]+=pulse[1]
    np.testing.assert_array_equal(t.old.inventario(g,q0,v0,profile),rows[0,1:7])
    qf,vf=t.old.con_halo((q,v),g.n)
    np.testing.assert_array_equal(t.old.inventario(g,qf,vf,profile),rows[-1,1:7])
    c40=rows[:,7:9]+(rows[:,3:5]-rows[0,3:5])
    c60=rows[:,10:12]+(rows[:,5:7]-rows[0,5:7])
    info=dict(config=name,rampa=k,caso=case,pasos=round(.25/dt)*(len(t.TIME)-1),
              sha256_serie=t.sha(file),sha256_q_final=t.state_sha(q),sha256_v_final=t.state_sha(v),
              sha256_npz_final=t.sha(final),sha256_pulso=t.state_sha(pulse),
              incremento_inicial_E_Q_E40_Q40_E60_Q60=(rows[0,1:7]-initial).tolist(),
              cierre_individual_max_r40=t.envmax(c40).tolist(),
              cierre_individual_max_r60=t.envmax(c60).tolist(),
              cambio_global_max_E_Q=t.envmax(rows[:,1:3]-rows[0,1:3]).tolist(),
              flujo_r40=t.measures(rows[:,7:9]),flujo_r60=t.measures(rows[:,10:12]))
    print(key,"recuperado sin repetir",flush=True)
    return rows,info


t.one=resume
t.diagnostico(out)
m={p.stem:json.loads(p.read_text())["segundos"] for p in measurements.glob("*.json")}
r=json.loads((out/"RESULTADO.json").read_text())
names=set(r["ramas"])
assert set(m)<=names
t.put(out/"COSTE.json",{"segundos_por_rama":m,"segundos_total":sum(m.values()),
                       "ramas_con_coste_medido":len(m),"ramas_totales":len(names),
                       "ramas_recuperadas_sin_coste_incluido":sorted(names-set(m)),
                       "nota":"Se informa el coste medido de la parte ejecutada por el reanudador; no se estima el tiempo perdido de las ramas recuperadas."})
