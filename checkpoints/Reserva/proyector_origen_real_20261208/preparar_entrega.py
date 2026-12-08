from pathlib import Path
import hashlib,json,re
import numpy as np
here=Path(__file__).resolve().parent
def load(p): return json.loads((here/p).read_text())
def fmt(a): return ', '.join(f'{v:.7g}' for v in a)
def sha(p): return hashlib.sha256((here/p).read_bytes()).hexdigest()
def dur(p):
    text=(here/p).read_text()
    m,s=re.search(r'real\s+(\d+)m([\d.]+)s', text).groups()
    return int(m)*60+float(s)
x=load('PAR_RESULTADO.json')
dig=sha('PAR_RESULTADO.json')
assert (here/'PAR_LIMPIA.sha256').read_text().split()[0]==dig
assert (here/'SALIDA').read_text().strip()=='0'
R={}
for d in ('abierto','R1024'):
    R[d]={n:load(f'par_datos/{d}_{n}/COMPLETO.json') for n in ('original','adelantada')}
    assert all(v['fin']==900 for v in R[d].values())
base=x['abierto'];box=x['R1024'];tt='900-0.001'
take=lambda r:np.array(r['contrastes'][tt])[[0,1,3]]
delta=take(base);contrast=take(base)-take(box)
checks=np.max(np.array([r[n]['sensibilidad_numerica_ramo'] for r in (base,box)
    for n in ('original','adelantada')]),axis=0)[[0,1,3]]
# This subtraction is only an error-allocation screen, not uncertainty.
m=np.array([2e-8,2e-8,2e-5])-abs(delta)
ma=m-abs(contrast)-2*abs(checks)
aux='\n'.join(f"- {n.capitalize()}: "+("idéntica byte por byte." if box[n]['traza_historica_identica'] else
    "huella distinta de la histórica; se usó el contraste nuevo, no se declaró identidad.") for n in ('original','adelantada'))
moment_equiv=ma[2]*(min(base[n]['21'][tt][0] for n in ('original','adelantada'))-max(0.,ma[0]))
source_files=['PAR_PROTOCOLO.md','crecer.c','par.py','leer_par.py','verificar_par.sh','finalizar.sh','preparar_entrega.py','R1024_HISTORICO.json','PAR_RESULTADO.json']
dd={'relectura_limpia_identica':True,'max_trabajadores':1,'adquisicion_s':sum(k['segundos'] for s in R.values() for k in s.values()),
    'lectura_s':dur('PAR_COSTE_NEGRA.txt'),'reproduccion_limpia_s':dur('PAR_COSTE_LIMPIA.txt'),
    'huellas_y_tiempos':R,'sha256':{p:sha(p) for p in source_files},'corte_direccional':899.999,
    'entradas_delta_EQC':delta.tolist(),'delta_abierto_menos_R1024_EQC':contrast.tolist(),
    'sensibilidad_max_por_rama_EQC':checks.tolist(),
    'margen_equivalente_momento_si_reserva_entera_E_tau':float(moment_equiv),'margen_bruto_EQC':m.tolist(),'margen_tras_reservas_empiricas_EQC':ma.tolist()}
blocks=[]
for t in base['original']['bloques_reservados']:
    a=base['original']['bloques_reservados'][t]; b=base['adelantada']['bloques_reservados'][t]
    blocks.append(f"| {t.replace('_',' a ')} | {fmt(a['EQM'])} | {fmt(b['EQM'])} |")
defobs=lambda n:fmt(base[n]['21'][tt])
report=f"""# Reserva: par físico en dominio creciente

**El presupuesto incidente no se da por igualado.** Las dos preparaciones en el dominio creciente y el contraste físico R1024 terminaron en τ=900 con un trabajador. La lectura desde copia limpia dio exactamente el mismo JSON. La última muestra de los flujos entrantes con derivada centrada es τ=899,999; no se omitió la retoma completa a τ=900.

## Contraste medido

En r=60, el orden es E, Q, primer momento energético centrado en 63,209155810178025 y centroide propio:

- Original, dominio creciente: {defobs('original')}.
- Adelantada, dominio creciente: {defobs('adelantada')}.

La diferencia adelantada−original en E, Q y centroide fue **{fmt(delta)}**. Al contrastar esa diferencia contra R1024, el cambio abierto−R1024 fue **{fmt(contrast)}**. El mayor defecto en la evolución de las proyecciones de estado frente a su registro fue 4,94×10⁻²¹ en Φ y 1,59×10⁻²⁴ en χ. Esto mide consistencia del registro, no la separación de la radiación física. El contraste mide el efecto de cambiar de caja y volver a leer las trayectorias hasta el corte; no es una cota de la cola. La mayor sensibilidad observada por trayectoria al usar las dos radios complejas del inverso numérico, en los cortes registrados, fue {fmt(checks)}.

Cotejo de los dos registros R1024 con las huellas de la adquisición publicada, sin la fila de lanzamiento:
{aux}

## Tramos reservados

Estos tres bloques no fijaron una ley de decaimiento. Se informan por separado, en E, Q y primer momento firmado:

| τ | Original abierto | Adelantada abierta |
| --- | --- | --- |
{chr(10).join(blocks)}

Lo observado no demuestra que la cola posterior a τ=900 sea sumable con el peso del primer momento. El dominio creciente elimina la pared hasta τ=900 para la dependencia del stencil y conserva la fuerza proyectada, pero eso no acota las componentes propagantes cerca de los bordes espectrales, la fuerza exterior futura en Φ y χ, ni la interferencia de éstas con la traza ya presente. Tampoco la coincidencia entre las dos radios complejas cuantifica por sí sola el sesgo del lector en una trayectoria física.

**Margen bruto para todos los errores y restos no certificados**, después de descontar sólo la diferencia medida al corte: {fmt(m)} en E, Q y centroide. Reservar además el contraste abierto/R1024 y dos veces la sensibilidad numérica por trayectoria dejaría {fmt(ma)}; esto es una cuenta conservadora sobre observaciones empíricas, no una incertidumbre total. Los márgenes son algebraicos; un valor negativo no se convierte en prueba de desacuerdo sin una cota de la contribución que falta.

## Coste y continuidad

Cuatro trayectorias, 4.368.000 pasos en serie, {dd['adquisicion_s']:.2f} s de cálculo y conservación de retomas; lectura {dd['lectura_s']:.2f} s; relectura desde copia limpia {dd['reproduccion_limpia_s']:.2f} s. Los datos crudos se conservaron localmente y se publican sus huellas. El próximo dato decisivo es una cota de la traza incidente, propagante y forzada, posterior a τ=900 y de su primer momento ponderado, que incluya los cruces y el error de atribución. Para cada rama, con E y C del prefijo, el cambio de centroide se calcula como (δM−(C−c)δE)/(E+δE), usando su propia energía. Si se asignara todo el margen restante de centroide a la cola, la escala equivalente sería {moment_equiv:.7g} E·τ para el error combinado de primer momento. No es una medida de la cola, y compartir ese presupuesto con errores de lectura reduce el objetivo disponible. No se abrió la comprobación sobre las donantes ni la retención, descarga, captura, recarga o piloto.
"""
(here/'PAR_INFORME.md').write_text(report)
dd['sha256']['PAR_INFORME.md']=sha('PAR_INFORME.md')
(here/'PAR_RECIBO.json').write_text(json.dumps(dd,indent=2,sort_keys=True)+'\n')
