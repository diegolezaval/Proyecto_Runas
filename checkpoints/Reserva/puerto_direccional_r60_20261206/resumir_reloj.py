"""Compare archived and paired runs; no M2 evolution."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
p=Path(sys.argv[1]); archive=Path(sys.argv[2])
KEY='entrada_incl_fuente_propagante'
basekey={'original_0':'0.001_240','original_384000':'-383.999_240','adelantada_0':'-383.999_240'}
def vec(row, key=KEY):return np.asarray(row[key]['firmado'],dtype=float)
def measure(row, key=KEY):
    a=vec(row,key)
    return np.r_[a[:2],a[2]/a[0],a[2]]
def mxv(z):
    out={}
    for fld,q in z.items():
        ns=2  # first two entries go to face r60; remaining entries are held out
        V=np.array(q['v_max']); A=np.array(q['v_max_nativa']); B=np.array(q['v_bordes'])
        out[fld]={'v_max_reservadas':max(V[ns:]), 'v_max_reservadas_relativa_a_max_nativa':max(V[ns:])/max(max(A[ns:]),1e-300),
                  'v_max_r60':max(V[:ns]), 'v_borde_velocidad_reconstruida':B.max(axis=1).tolist(),
                  'v_borde_velocidad_centrada_nativa':np.array(q['v_nativa_bordes']).max(axis=1).tolist()}
    return out
r={(n,b):json.loads((p/f'{n}_{b}.json').read_text()) for n in basekey for b in [0,1]}
def row(n,b,c):return r[n,b][c][basekey[n]]
def M(n,b,c):return measure(row(n,b,c))
def contrast(c,on,ad):
    h=M(ad,0,c); g=M(ad,1,c); x=M(on,0,c); y=M(on,1,c)
    return {'adelantada_menos_referencia':(h-x).tolist(),'sin_retorno':(g-y).tolist(),
            'reponer_en_referencia':(x-y).tolist(),'reponer_en_adelantada':(h-g).tolist(),
            'diferencia_de_reponer':((h-g)-(x-y)).tolist(),
            'residuo_flujo_abs_E_Q_max':np.max([np.asarray(r[n,b][c][basekey[n]]['residuo_flujo']['L1'])[:2] for n in (on,ad) for b in (0,1)],axis=0).tolist()}
base='(640000, 0)';wide='(672000, 0)';narrow='(640000, 1)'
effects={}
for b in (0,1):
    o='original_0'; q='original_384000'; a='adelantada_0'
    effects[b]={
     'efecto_rejilla_en_referencia_reloj_original':(M(o,b,base)-M(o,b,'(256000, 0)')).tolist(),
     'efecto_reloj_en_referencia_misma_rejilla_y_collar':(M(q,b,base)-M(o,b,base)).tolist(),
     'flujo_falso_en_tramo_antes_de_0':r[q,b][base]['solo_extension_nula'],
     'efecto_solo_rejilla_672000_menos_640000':{n:(M(n,b,wide)-M(n,b,base)).tolist() for n in (q,a)},
     'efecto_solo_collar_estrecho_menos_ancho':{n:(M(n,b,narrow)-M(n,b,base)).tolist() for n in (q,a)},
     'velocidades_misma_rejilla':{n:mxv(r[n,b][base]['sondas_q_v']) for n in basekey}}
closed='(624000, 0)'
if all((p/f'original_ciclico_{b}.json').exists() for b in (0,1)):
    for b in (0,1):
        r['original_384000',b][closed]=json.loads((p/f'original_ciclico_{b}.json').read_text())[closed]
        r['adelantada_0',b][closed]=json.loads((archive.parent/'lecturas'/f'adelantada_{b}.json').read_text())[closed]
    extra={closed:contrast(closed,'original_384000','adelantada_0')}
else:
    extra={}
legacy=json.loads(archive.read_text()); former={}
for window, rows in legacy.items():
    v=[a for a in rows if a['definicion']==KEY]
    assert len(v)==9
    former[window]=v
fixture=json.loads((p/'control_finito.json').read_text())
out=dict(orden='E,Q,centroide_desplazado,momento_centrado', referencial=effects,
   comparacion_homogenea={**{c:contrast(c,'original_384000','adelantada_0') for c in (base,narrow,wide)},**extra},
   nueve_contrastes_sin_modificar=former, archivo_anterior_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
   duraciones_s={f'{n}_{b}':d['segundos'] for (n,b),d in r.items()},
   control_finito=dict(verdad=fixture['verdad'],segundos=fixture['segundos'],
     resultados={key:dict(i=d['60.001_240'][KEY],sin_fuente=d['60.001_240']['entrada_libre'],
                          velocidades=mxv(d['sondas_q_v'])) for key,d in fixture['lectura'].items()}))
print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))
