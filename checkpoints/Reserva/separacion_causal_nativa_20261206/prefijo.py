"""Envelope for the registered causal finite-prefix estimand, not the infinite tail."""
import json,sys
from pathlib import Path
import numpy as np
p=Path(sys.argv[1]); names=['original','adelantada']; win=['0.001','-383.999']
d=[json.loads((p/f'{n}_face.json').read_text()) for n in names]
g=[json.loads((p/f'{n}_alpha30.json').read_text()) for n in names]
cal=json.loads((p/'CONTROL.json').read_text())
def val(z,k,field,m,o='firmado'):
    return np.asarray(z['ramas'][k]['resultados'][m][field][win[z['inicio']<0]][o])
rows=[]
for b in (0,1):
    cf=[val(a,b,'total_causal',0) for a in d]
    undef=sum(x for x in [val(a,b,'chi_sola_causal',0,'L1') for a in d])
    modo=sum(np.max([val(a,b,'diferencia_del_metodo_base',i,'L1') for i in (1,2,3)],axis=0) for a in d)
    fft=sum(abs(val(a,b,'total_causal',0)-val(c,b,'total_causal',0)) for a,c in zip(d,g))
    U=undef+modo+fft+np.asarray(cal['margenes'])
    dc=(cf[1][2]/cf[1][0]-cf[0][2]/cf[0][0])
    delta=(cf[1]-cf[0]).tolist()
    minE=min(x[0] for x in cf)
    # Quotient perturbation bound; separate centered-moment and E effects.
    cent=(U[2]+U[0]*max(abs(x[2]/x[0]) for x in cf))/(minE-U[0])
    row=dict(estimando='entrada causal firmada del puerto FV–Verlet y sus cotas finitas',
      contraste=delta,centroide=dc,reserva_control=cal['margenes'],
      cotas_componentes=dict(reconstruccion_y_modelo_collar=modo.tolist(),contorno=fft.tolist(),chi_entera_L1=undef.tolist()),
      U_EQ_momento=U.tolist(),U_centroide=cent,
      acepta_prefijo_causal=bool(cal['pasa'] and np.all(abs(np.r_[delta[:2],dc])+np.r_[U[:2],cent]<[2e-8,2e-8,2e-5])),
      comprobaciones=[a['ramas'][b]['comprobacion'] for a in d])
    rows.append(row)
print(json.dumps(dict(ramas=rows,nota='Puerta para el estimando causal de prefijo y un control de extensión en vacío, no cierre de cola o de respuesta donante.'),indent=2,ensure_ascii=False,sort_keys=True))
