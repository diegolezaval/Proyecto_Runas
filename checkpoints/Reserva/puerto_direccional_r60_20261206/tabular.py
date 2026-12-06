"""Tabla y centroides acumulados hasta el corte, sin calificarlos como cotas."""
import json
import sys
from pathlib import Path
p=Path(sys.argv[1])
r=json.loads((p/'RESUMEN.json').read_text())['contraste']
t=json.loads((p/'CONTRASTE.json').read_text())
def v(x):return ' / '.join(f'{a:+.6e}' for a in x)
k='entrada_incl_fuente_propagante'
orig='(256000, 0)'; ad='(640000, 0)'
for w,rows in t.items():
 print('\n### '+w+'\n')
 s=next(s for s in rows if s['definicion']==k and s['original']==orig and s['adelantada']==ad)
 print('| Contraste firmado | E / Q / momento centrado |\n|---|---|')
 for name, label in [
    ('sin_retorno','Adelantada − original, sin retorno'),
    ('orig_reponer','Cambio al reponer, original'),
    ('adel_reponer','Cambio al reponer, adelantada'),
    ('diferencia_del_retorno','Diferencia de los dos cambios'),
    ('solo_sumar_una_vez','Contraste total, sin doble conteo')]:
  print(f"| {label} | {v(s[name])} |")
 print()
 for key in ('entrada_libre',k):
  print(f"* {key}:")
  for q in ['diferencia_del_retorno','solo_sumar_una_vez','cruce_abs_max','residuo_total_abs_max']:
   x=r[w][key][q]
   print(f"  * {q}: min {v(x['min'])}; máx {v(x['max'])}.")
 print()
def lectura(pulso, trim, ventana, key):
 x=json.loads((p/'lecturas'/f'{pulso}_0.json').read_text())
 return x[trim][ventana][key]['firmado']
corig=lectura('original',orig,'0.001_240',k)
cadel=lectura('adelantada',ad,'-383.999_240',k)
C=lambda c: c[2]/c[0]
print(f"Centroide hasta τ240 (adelantada − original), método central: {C(cadel)-C(corig):+.8e}.")
for method in ['entrada_libre',k]:
 delta=[]
 for s in t['historia']:
  if s['definicion']==method:
   delta.append(C(lectura('adelantada',s['adelantada'],'-383.999_240',method))-C(lectura('original',s['original'],'0.001_240',method)))
 print(f"* {method}, Δcentroide prefijo: de {min(delta):+.8e} a {max(delta):+.8e}.")
