"""Read and contrast completed R1024 products."""
import json,sys
from pathlib import Path
import numpy as np
p=Path(sys.argv[1])
documents=[json.loads((p/f'{n}_lectura.json').read_text()) for n in ('original','adelantada')]
states=[json.loads((p/f'{n}_completo.json').read_text()) for n in ('original','adelantada')]
ref, adv=(o['resultados'][0] for o in documents)
ref2,adv2=(o['resultados'][1] for o in documents)
def v(data,k,stat='firmado'):
    return np.array(data['entrada'][k][stat])
windows={}
for lo,hi in ((240,300),(300,540),(540,600),(600,700),(700,800),(800,900),(600,900)):
 k=f'{lo:.3f}_{hi}'
 windows[k]={"diferencia_firmada":(v(adv,k)-v(ref,k)).tolist(),
             "original":ref['entrada'][k],"adelantada":adv['entrada'][k],
             "sensibilidad_doble_radio_complejo":np.abs(v(adv,k)-v(ref,k)-v(adv2,k)+v(ref2,k)).tolist()}
total={}
for h in (105,125,156,240,300,540,600,700,800,900):
 a,b=v(ref,f'0.001_{h}'),v(adv,f'-383.999_{h}')
 aa,bb=v(ref2,f'0.001_{h}'),v(adv2,f'-383.999_{h}')
 total[str(h)]={'diferencia_EQ_momento':(b-a).tolist(),'diferencia_centroide':float(b[2]/b[0]-a[2]/a[0]),
                'efecto_doble_radio_complejo':abs((b-a)-(bb-aa)).tolist()}
summary={'convencion':'E,Q,momento centrado en 63.209155810178025',
 'tramos':windows,'acumulados':total,
 'traza_fisica_lectura_300_540':{n:d['resultados'][0]['sondas_intervalo_lectura'] for n,d in zip(('original','adelantada'),documents)},
 'guardas_header':{n:{k:d[k] for k in ('meshes_prefix','guardas_magnitud','nota_guarda','segundos')} for n,d in zip(('original','adelantada'),documents)},
 'recibos':states,'alcance':'Cola observada hasta 900; no extrapola infinito ni mide respuesta de donante.'}
print(json.dumps(summary,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False))
