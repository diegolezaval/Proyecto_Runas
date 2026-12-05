"""Render report from saved base-pair diagnostic; no integration."""
import json,sys
from pathlib import Path
import numpy as np
raw,folder,receipt=map(Path,sys.argv[1:])
r=json.loads((folder/'RESULTADO.json').read_text()); d=json.loads((raw/'ADQUISICION.json').read_text())
v=json.loads(receipt.read_text())
o,b=(r['ramas'][n] for n in ['original','recalibrado']); k=r['primario']
a,z=(n['diagnosticos'][k] for n in (o,b))
def f(x):return f'{x:.10g}'
def p(x):return ' / '.join(f(j) for j in x)
def win(x,k,i,j=800):
    z=x[k]
    return np.asarray(z[str(j)],float)-z[str(i)]
U=np.array(r['U_diagnostico']); diff=np.array(r['diferencia']);tol=np.array(r['tolerancia'])
if np.all(abs(diff)+U<=tol):
    outcome='Las diferencias de ventana entran con el margen diagnóstico, pero falta certificar la separación y la cola.'
elif np.any(abs(diff)-U>tol):
    outcome='El presupuesto de ventana no coincide en el cribado diagnóstico; la interpretación fuera de ese margen sigue condicionada por la separación y la cola.'
else:
    outcome='Indeterminado: el par base no acredita igualdad de presupuesto.'
print(f"""# Paso 3 · par base en vacío R576, hasta τ=800

**{outcome}** No se presentó el residuo de separación ni el refinamiento de postprocesado como certificación física del error. No se lanzó otra evolución. [Protocolo](PROTOCOLO.md) · [Resultado](RESULTADO.json.gz) · [Recibo](RECIBO.json).

## Entrada en r=60

Los pulsos fueron el original y el recalibrado congelado. Malla h=0,025, paso nativo 0,001, 1,6 millones de pasos en serie. El mismo flujo FV reconstruido de los seis canales en las dos celdas contiguas se aplica a la componente entrante, a la saliente y a su término cruzado. Signo positivo hacia dentro. «Retorno» identifica la componente saliente compatible con el regreso desde el centro, no demuestra que cada contribución saliente proceda del centro. El espectro subumbral y el residuo del ajuste se conservan como no asignados, no se transforman en entrada por recorte de signo.

| Medida hasta τ800 | Original | Recalibrado |
|---|---:|---:|
| Energía entrante | {f(a['resumen'][0])} | {f(z['resumen'][0])} |
| Carga entrante | {f(a['resumen'][1])} | {f(z['resumen'][1])} |
| Centroide energético | {f(a['resumen'][2])} | {f(z['resumen'][2])} |
| Retorno firmado E / Q | {p(a['salida']['800'][:2])} | {p(z['salida']['800'][:2])} |
| Interferencia E / Q | {p(a['cruce']['800'][:2])} | {p(z['cruce']['800'][:2])} |
| Neto no asignado E / Q | {p(a['sin_asignar']['800'][:2])} | {p(z['sin_asignar']['800'][:2])} |

La primera entrada, antes del retorno central, puede contrastarse directamente sobre el flujo firmado (τ105 original E/Q = {p(o['neto']['105'][:2])}). La estimación direccional emplea sondas en ambas caras de r60, abre solo bandas propagantes y usa la dispersión temporal de Verlet y recurrencia espacial FV. Se comparan aperturas, taper de 32/96 unidades, corte espectral, recurrencia plana y tres cierres causales tempranos. Las diferencias de E, Q y centroide, en ese orden, son **{p(diff)}**. El margen diagnóstico conservador es **{p(U)}**. Incluye dispersión entre separaciones y un cargo por flujo y momento no reconstruidos en la cara. No es una validación de la asignación del flujo no lineal ni del error común de malla y paso.

| Entrada restante hasta τ800 | Original E / Q | Recalibrado E / Q |
|---|---:|---:|
| Después de τ105 | {p(win(a,'entrada',105)[:2])} | {p(win(z,'entrada',105)[:2])} |
| Después de τ240 | {p(win(a,'entrada',240)[:2])} | {p(win(z,'entrada',240)[:2])} |
| Después de τ300 | {p(win(a,'entrada',300)[:2])} | {p(win(z,'entrada',300)[:2])} |
| τ600…800 | {p(win(a,'entrada',600)[:2])} | {p(win(z,'entrada',600)[:2])} |

El tramo 600…800 cambia el centroide en {f(r['cola_600_800'][0]['centroide_800_menos_600'])} (original) y {f(r['cola_600_800'][1]['centroide_800_menos_600'])} (recalibrado). Después de 800 no hay traza: el resultado no ofrece una cota para energía o carga entrante residual ni para su **primer momento**, más sensible a componentes lentas. La velocidad de grupo máxima de las bandas de vacío sitúa el primer retorno de pared típico más allá de 800 para el soporte inicial; esto no demuestra ausencia matemática de precursores numéricos.

## Coste y reproducción

Adquisición medida: **{d['segundos_total']/60:.2f} min**. El postprocesamiento desde copia limpia reprodujo los resultados byte a byte en {v['copia_limpia_segundos']:.2f} s, sin repetir evolución. Las trazas nativas y estados de corte quedan locales; están identificados por sus huellas en el recibo. La segunda variación, los refinamientos, las donantes, la receptora, el piloto y la automatización quedan en pausa.
""")
