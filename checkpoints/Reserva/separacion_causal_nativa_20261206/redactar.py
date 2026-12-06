"""Build the finite-vacuum report after reading and independent gates."""
import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1])
pref=json.loads((p/'PREFIJO.json').read_text())
cal=json.loads((p/'CONTROL.json').read_text())
e=json.loads((p/'COLA.json').read_text())
gu=json.loads((p/'GUARDA.json').read_text())
s=json.loads((p/'ESTADO_FINAL.json').read_text())
names=['original','adelantada']
def v(x):return ' / '.join('%+.6e'%a for a in x)
def u(x):return ' / '.join('%.3e'%a for a in x)
a=pref['ramas'][0]
b=pref['ramas'][1]
receipt=f"""# Reserva · lector causal FV–Verlet y extensión comprobada en vacío

**{s['titular']}**

## Calibración independiente

Se inicializó la memoria del control manufacturado con un período **anterior** completo de campos, velocidades y fuerzas totales. Las componentes conocidas se reservaron para puntuar. En τ231 se recuperó **{v(cal['controles']['mixto']['estimado']['231'])}** (E/Q/primer momento centrado en 63,209155810178025) y en τ240 **{v(cal['controles']['mixto']['estimado']['240'])}**. Se incluye coherentemente la contribución Φ exterior, y se conserva la respuesta forzada de χ. Añadir τ231…240 no cambió el prefijo, ni siquiera con una perturbación de campo sólo posterior al corte. El mayor error del control positivo fue {u(cal['controles']['mixto']['error'][1])}; el falso ingreso del control nulo fue {u(cal['controles']['nulo']['error'][1])}. [Protocolo](PROTOCOLO.md) · [Control](CONTROL.json).

## Prefijo físico y cara exterior

Las cuatro trazas antiguas se procesaron sin una extensión periódica, al paso nativo. Se resolvió el operador causal FV–Verlet para los campos y para la influencia exterior equivalente: la celda que flanquea r62 representa la condición medida y, entre r60 y r62, se incluye la fuerza observada. Reproducir la extracción de r60 con la cara de r62 fue una comprobación aparte, con la semilla exacta de campos y velocidades y la fuerza del collar. Fuera de r62, la influencia sobre el collar queda incorporada por la cara en el problema discreto; ello no equivale a conocer las fuentes remotas ni a poder darles una envolvente tras τ900.

Con retorno: Δ(E/Q/centroide) **{v(a['contraste'][:2]+[a['centroide']])}**; sin retorno {v(b['contraste'][:2]+[b['centroide']])}. Para el prefijo causal con retorno se reservó **{u(a['U_EQ_momento'][:2]+[a['U_centroide']])}** (envolvente de las comprobaciones de collar y contorno, contribución χ íntegra en L¹ y margen de calibración). No se sumó de nuevo la contribución del retorno; las ramas ya la incluyen. El presupuesto de prefijo permite el control de vacío extendido, no garantiza la igualdad completa. [Datos agregados del prefijo](PREFIJO.json).

## Extensión verificada

Se ejecutaron en serie la referencia y la adelantada intactas, congeladas, en R1024 hasta τ900. No se repitieron las ramas sin retorno ni se usaron donantes. Hubo {e['recibos'][0]['n']+e['recibos'][1]['n']:,} pasos nativos en total y {sum(o['segundos_tramo'] for o in e['recibos']):.2f} s de tramos registrados (menos si hubo recuperación, véase el recibo). Se cotejaron ambas historias guardadas en las mismas sondas hasta τ240; máximos en campos/velocidades:
""" .replace(',184,000',' 184 000')
for n in names:
 r=e['guardas_header'][n]['meshes_prefix']
 receipt+=f"\n- {n}: {r['rows']:,} muestras; máximo {r['max_campo_y_velocidad']:.3e}; igualdad exacta: {'sí' if r['eq_exacto'] else 'no'}."
receipt+="\n"
receipt+=f"""\nLa respuesta desde la pared queda contrastada con las tres sondas de guarda. Para el **lead lineal homogéneo** y el muro rígido frente a una salida radiativa, los mayores límites (E/Q/momento) hasta τ900 son {u([max(gu[n]['900']['E_Q_momento_abs'][k] for n in names) for k in range(3)])}. Se usó el módulo del núcleo causal en un círculo de Z, no la velocidad de grupo como una frontera estricta. Este control no certifica por sí solo la corona FV no lineal ni retornos que lleguen después de τ900. [Modelo de guarda](EXTENSION.md).

| Intervalo | Entrada original L¹ E/Q/momento | Entrada adelantada L¹ E/Q/momento | Diferencia firmada E/Q/momento |
|---|---|---|---|
"""
for k,t in e['tramos'].items():
 receipt+=f"| {k.replace('_','…')} | {u(t['original']['L1'])} | {u(t['adelantada']['L1'])} | {v(t['diferencia_firmada'])} |\n"
receipt+="\n| Hasta τ | ΔE/ΔQ/Δcentroide firmados |\n|---|---|\n"
for key in ('240','540','600','700','800','900'):
 t=e['acumulados'][key]
 receipt+=f"| {key} | {v(t['diferencia_EQ_momento'][:2]+[t['diferencia_centroide']])} |\n"
receipt+="\n## Dictamen y condición de continuación\n\n"+s['dictamen']+"\n\n"
receipt+="**Cola durante la lectura.** "+s['lectura']+"\n\n"
receipt+="**Siguiente medida, no ejecutada.** "+s['siguiente']+"\n\n"
receipt+="[Recibo](RECIBO.json). Los campos, retomas, trazas y lecturas detalladas permanecen locales.\n"
(p/'INFORME.md').write_text(receipt)
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
out=dict(resultado=s,modelo_guarda=gu,cotejo_prefijo={n:e['guardas_header'][n]['meshes_prefix'] for n in names},
          recibos_vacio=e['recibos'],cola_tramos=e['tramos'],acumulados=e['acumulados'],
          sondas_300_540=e['traza_fisica_lectura_300_540'],
          reproducibilidad_limpia={'segundos':float((p/'segundos_copia.txt').read_text()),'reevoluciona':False,
                   'sha256_COLA':sha(p/'COLA.json'),'sha256_GUARDA':sha(p/'GUARDA.json')},
          sha256_informe=sha(p/'INFORME.md'))
(p/'RECIBO.json').write_text(json.dumps(out,indent=2,ensure_ascii=False,sort_keys=True,allow_nan=False)+'\n')
