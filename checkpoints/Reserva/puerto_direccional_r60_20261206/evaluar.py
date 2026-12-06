"""Signed contrasts, calibrations, and conservative numerical scales (not certificates)."""
import json,sys,numpy as np
from pathlib import Path
base=Path(sys.argv[1])
z=json.loads((base/'CONTRASTE.json').read_text())
a=json.loads((base/'CONTROLES.json').read_text())
x={}; y={}; allowed=np.array([1.31e-8,1.72e-8, .33801702457011273*2e-5])
for key,L in z.items():
    rows={}
    for d in ('entrada_libre','entrada_incl_fuente_propagante'):
        V=[r for r in L if r['definicion']==d]
        row={}
        for k in ('solo_sumar_una_vez','sin_retorno','orig_reponer','adel_reponer','diferencia_del_retorno','cruce_abs_max','residuo_total_abs_max','trabajos_y_carga_del_retorno','absorcion_flujo_total'):
            m=np.array([r[k] for r in V])
            row[k]={'min':m.min(axis=0).tolist(),'max':m.max(axis=0).tolist(),'dispersion':np.ptp(m,axis=0).tolist()}
        rows[d]=row
    x[key]=rows
for k,v in a.items():
    e=np.array(v['entrada_verdadera'])
    y[k]={'verdad':e.tolist(),'estimado':v['entrada_corregida'],'error_absoluto':abs(np.array(v['entrada_corregida'])-e).tolist(),
          'error_sin_particular':abs(np.array(v['entrada_sin_fuente'])-e).tolist(),
          'max_en_probes_reservadas':v['residuo_indep_max_Fourier_Phi_chi']}
print(json.dumps({'contraste':x,'control_conocido':y,'margenes_extra_y_momento_inicial':allowed.tolist()},indent=2,sort_keys=True))
