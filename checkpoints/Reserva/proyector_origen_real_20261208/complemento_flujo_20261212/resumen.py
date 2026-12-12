"""Summarize only finite-cut diagnostic claims, not a tail certificate."""
import json,sys
from pathlib import Path
root,out=map(Path,sys.argv[1:])
fields=['E','Q','M','borde_inicial','borde_final','diferencia_E_muestra','diferencia_Q_muestra','error_identidad_d']
W=[]
for i in (1,2,3):
 z=json.loads((root/f'phi_a_{i}.json').read_text())
 assert z['pulso']=='adelantada' and z['campo']=='Phi' and z['history']==984000
 cuts=z['fracciones']; e=max(v['diferencia_E_muestra'] for v in cuts.values())
 q=max(v['diferencia_Q_muestra'] for v in cuts.values())
 m=max(abs(v['M'][0]-sum(v['M'][1:])) for v in cuts.values())
 assert e<1e-13 and q<1e-13 and m<1e-13,(i,e,q,m)
 W.append(dict(N=z['N'],J=z['J'],M_min=min(x['M'][0] for x in cuts.values()),
   M_max=max(x['M'][0] for x in cuts.values()),
   corte_fraccional_medio={k:cuts['0.5'][k] for k in fields},
   max_diferencia_identidad_E_por_muestra=e,max_diferencia_identidad_Q_por_muestra=q,max_diferencia_identidad_M=m))
deltas=[abs(a['corte_fraccional_medio']['M'][0]-b['corte_fraccional_medio']['M'][0]) for a,b in zip(W,W[1:])]
r=dict(resoluciones=W,delta_M_entre_mallas=deltas,ventana=[900,900.1],cota_uniforme=False,cargo_nuevo=0)
out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
