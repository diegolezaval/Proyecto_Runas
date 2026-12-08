import json,hashlib
from pathlib import Path
R=Path('trabajo')
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
with open('LIMPIA.sha256') as f:
    for line in f:
        h,p=line.split();assert sha(R/p)==h
s=read(R/'CALIBRACION.json'); d=read(R/'RETOMAS.json')
p=read('../PAR_RESULTADO.json')
def fmt(x):
    if isinstance(x,(tuple,list)):return ' / '.join(fmt(y) for y in x)
    return f'{x:.7g}'
def findmax(x):return max(abs(x[i]) for i in range(len(x)))
rows=[]
for case in ('nulo','positivo'):
    for T,b in zip((231,240),s['controles'][case]['cortes_231_240']):
        rows.append(f"| {case} | {T} | {fmt(b['entrada_oraculo_EQM'])} | {fmt(b['sin_separar_EQM'])} | {fmt(b['lectura_EQM'])} | {fmt(b['error_EQM'])} |")
snapshot=[]
for b in ('original','adelantada'):
    for T in ('600','700','800','900'):
        rr=d[b]['retomas'][T]
        snapshot.append(f"| {b} | {T} | {fmt(rr['radicando_amplitud_raiz'][2])} |")
score=[]
for b in ('original','adelantada'):
    for k,v in d[b]['bloques_libres'].items():
        score.append(f"| {b} | {k.replace('_',' a ')} | {fmt(v['libre_corregida'])} | {fmt(v['cambio'])} |")
lo,hi=s['modos']; init=p['margen_antes_de_colas_y_cota_fisica']
nom=[2.e-8-init[0],2.e-8-init[1],-(2.e-5-init[2])]
def maxpref():
    return max(findmax(b['cambio_prefijo_EQM']) for case in ('nulo','positivo') for b in s['controles'][case]['cortes_231_240'] if 'cambio_prefijo_EQM' in b)
txt=f"""# Reserva: separar el estado ligado físico antes de leer la entrada

> **Fe de erratas.** Retiré las proyecciones de fuerza de las retomas de esta entrega: usaban los ajustes de la portadora en lugar de los acoplamientos M2. La [corrección y su comprobación](FE_DE_ERRATAS.md) no alteran los controles ciegos, la lectura libre ni el dictamen.

**Pasa el control ciego. La igualdad de los dos pulsos sigue indeterminada.** La separación elimina una lectura espuria que excedía la tolerancia aun con Φ=0. En las retomas físicas permite descomponer estados y corregir la parte libre reconstruible. No sustituye una cota de la cola forzada ni acredita la entrada tardía de las donantes.

## Primer momento nativo con cortes arbitrarios

Sea u el modo espacial real de χ de norma FV uno, xₙ=θn+φ, qₙ=A u cos(xₙ), vₙ=−A u sin(xₙ) sin(θ)/dt, con cos(θ)=1−dt²(10000+λ)/2. Para la cara r, C=4πr²/h y K=C A²(u_R²−u_L²)/4. El flujo propio exacto es

`Fₙ=(Bₙ−Bₙ₋₁)/dt`, con `Bₙ=K cos(xₙ₊₁)cos(xₙ)`; `Qₙ=0`.

Con pesos gₙ=(τₙ−c) multiplicados por las medias pesas de los extremos, el momento nativo es `g_b B_b − g_a B_(a−1) − Σ(g_(n+1)−g_n) B_n`. La suma interior de B se evalúa como constante más una progresión geométrica de razón exp(2iθ). El cálculo integra exactamente los fragmentos fraccionarios de la interpolación lineal del flujo; para cortes nativos conserva el trapecio registrado. Los seis cortes, incluidos dos entre muestras y cortes que no completan ciclos, se contrastaron tanto en r=60 como en la primera cara radial. Defecto máximo normalizado por K: **{s['max_defecto_momento_normalizado']:.3g}**. En r=60 los campos físicos del modo alto son de orden 10^({hi['log10_face_phys'][0]:.2f}) y 10^({hi['log10_face_phys'][1]:.2f}) por unidad modal; se evaluó el momento antes de perderlos por subdesbordamiento. Un flujo propio sin media no acredita un primer momento en ventanas crecientes: el borde ponderado puede oscilar y crecer. No se elimina ese término ni los cruces del balance físico.

## Pruebas ciegas

Se proyectaron campo y velocidad totales del lanzamiento; el lector no leyó las fases reservadas ni la descomposición de la onda. Se retiró la contribución del modo tanto de las caras como del estado y fuerza efectivos del proyector auxiliar. En general, si el solapamiento con un vector auxiliar es b, el término que se retira de su fuerza efectiva es b·[(μ_aux−μ_fís)a+f_fís], con a la amplitud física y f_fís su fuerza proyectada. Para este modo de prueba la fuerza modal es nula en el control y el acoplamiento de las fuentes exteriores de la prueba positiva está suprimido por la cola espacial: el máximo de |u| más allá de r=54 es del orden de 10^({hi['log10_max_tail_r54']:.2f}). El positivo conserva retorno, onda de entrada y radiación de las fuerzas exteriores de Φ y χ; la verdad para puntuar se calcula antes de la mezcla en el control de origen real, no a partir de la salida del lector corregido.

Cada terna es E / Q / M centrado en 63,209155810178025 (E·τ), no centroide del control nulo.

| Prueba | Corte | Entrada de referencia | Sin separar | Corregida | Error corregido |
|---|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

Ambos cortes están dentro de las tolerancias registradas; mayor variación de cualquiera de las componentes al agregar muestras al prefijo: {maxpref():.3g} en sus unidades. `CALIBRACION.json` separa el cruce entre entrada directa y fuerza, y conserva el aporte propio de χ y su interferencia física, incluidos signo y logaritmo para números inferiores al rango de float64.

## Retomas y lectura libre, sin nuevas evoluciones M2

Se verificaron huellas y se proyectaron los estados **en cada retoma**. Las proyecciones de fuerza de esta entrega fueron retiradas; no se usan para ninguna conclusión. Los dos valores aislados del operador radial se sitúan cerca de {lo['lambda_']:.12f} y {hi['lambda_']:.12f}; el resto de la familia superior, si está sobre 6400, no se identifica con esos dos vectores. Los residuos físicos espaciales completos de los vectores prolongados, medidos con aritmética extendida, son {lo['full_residual_extended']:.3g} y {hi['full_residual_extended']:.3g}, respectivamente; no son cotas de intervalo. En particular, el componente interior del primer residuo no debe reemplazarse por el pequeño salto de prolongación. El filtro espectral del resto usa potencias de A/6400 y sólo diagnostica norma de estado en λ≥6400; no acota ni la traza temporal ponderada ni ambos umbrales. Los rangos de solapamiento tampoco equivalen a incertidumbre física del lector.

| Rama | τ | Amplitudes χ de los dos modos |
|---|---:|---:|
{chr(10).join(snapshot)}

En la continuación libre desde τ=600 ambos modos se retiraron con sus velocidades y fase, conservando la historia original anterior a la retoma. Los siguientes cambios incluyen la respuesta del lector a ese empalme; no los confundimos con una corrección desde el lanzamiento de la trayectoria M2 física.

| Rama | Ventana | Libre corregida E/Q/M | Cambio al separar E/Q/M |
|---|---:|---:|---:|
{chr(10).join(score)}

El archivo físico no contiene a paso nativo la proyección de la fuerza **sobre los modos físicos**. Las seis fuerzas archivadas corresponden a los vectores auxiliares y no permiten reconstruir esa proyección. La pieza libre no mide esa falta. Para la parte ligada forzada, la recurrencia necesita f_fís en cada paso (o una cota integral de su contribución), con los reinicios y el empalme preservados. El informe previo ya midió la diferencia física−libre y el cruce en tres bloques; aquí no se extrapola una envolvente de fuerza futura desde esas diferencias o desde las retomas.

## Dictamen de la puerta de vacío

El último prefijo **físico** publicado hasta τ=899,999 permanece en ΔE={nom[0]:.8g}, ΔQ={nom[1]:.8g}, Δcentroide={nom[2]:.8g} (adelantada menos original). Al acotar la cola hay que convertir el momento de cada rama con **su propia** energía total, `Cᵢ=c+Mᵢ/Eᵢ`; no dividir la diferencia de momentos por una energía común. El margen antes de sumar todos los restos e incertidumbres es **{fmt(init)}** en E / Q / centroide. Si se destinara todo el margen de centroide al momento, la escala combinada es ≈6,74×10⁻⁶ E·τ.

No se demostró sumabilidad de la parte propagante cerca de ambos bordes, ni se acotaron la excitación restante, la fuerza futura de Φ y χ, sus cruces y el error de atribución a la cara. La separación correctamente calibrada para un modo alto no cubre esa familia. No se publicó un nuevo centroide físico corregido, no se acreditó igualdad ni desacuerdo, y no se abrieron donantes, retención o piloto. La calibración y la auditoría de retomas se reprodujeron byte por byte. Los datos crudos permanecen locales.
"""
Path('INFORME.md').write_text(txt)
paths=['INFORME.md','PROTOCOLO.md','LIMPIA.sha256','ligado.py','retomas.py','control.sh','reproducir.sh','entregar.py']
files={f:sha(f) for f in paths}
files.update({f:sha(R/f) for f in ('CALIBRACION.json','RETOMAS.json')})
rec={'base':'aa9c5043a13c836bbef5a5fe1b72a7fe435c71c5','reproduccion_limpia_byte_a_byte':True, 'alcance':'calibración y campos conservados de retomas; verificar errata y control de fuerza por separado',
     'puerta':'indeterminada','M2_pasos_nuevos':0,'trabajadores':1,'sha256':files}
Path('RECIBO.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n')
