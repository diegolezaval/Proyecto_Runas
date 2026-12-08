from pathlib import Path
import hashlib,json,re
import numpy as np
D=Path('.')
def read(f):return json.loads((D/f).read_text())
def sha(p):return hashlib.sha256((D/p).read_bytes()).hexdigest()
def duration(f):
    a=re.search(r'real\s+(\d+)m([\d.]+)s',(D/f).read_text())
    return float(a[1])*60+float(a[2])
def fmt(a):return ', '.join(f'{b:.7g}' for b in a)
assert (D/'RELECTURA.sha256').read_text().split()[0]==sha('RESULTADO.json')
for line in (D/'LIBRE_LIMPIA.sha256').read_text().splitlines():
    h,f=line.split()
    with (D/f).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h
p=read('../PAR_RESULTADO.json')
res=read('RESULTADO.json')
names=['original','adelantada']; bd={n:read(f'calculo/{n}_bordes.json') for n in names}
margin=p['margen_antes_de_colas_y_cota_fisica']
max_sbp=max(abs(w[c]['primer_momento']['defecto']) for d in res.values() for w in d['bloques'].values() for c in ('libre','total','fuerza_reconstruida_por_diferencia','interferencia'))
max_cross=np.max([abs(np.array(w['cierre_EQM'])) for d in res.values() for w in d['bloques'].values()],axis=0)
max_prefix=max(d['prefijo_defecto_max'] for d in res.values())
rows=[]
for n in names:
    for T,w in res[n]['bloques'].items():
        rows.append(f"| {n} | {T.replace('_',' a ')} | {fmt(w['libre']['EQM'])} | {fmt(w['fuerza_reconstruida_por_diferencia']['EQM'])} | {fmt(w['interferencia']['EQM'])} | {fmt(w['total']['EQM'])} |")
edge=[]
for n in names:
    b=bd[n]
    low=res[n]['borde_inferior_regular'][0]
    hi=b['alto']['32']
    far=res[n]['exterior_R1024_control']['2400']
    amplitudes=[]
    for z in b['cajas']['320']:
        # Native velocity projection divided by modal sinθ/dt to compare to q amplitude.
        g=np.array(z['q_v']);lam=z['lambda_'];mu=np.array([1,1,10000])+lam
        sigma=np.sqrt(mu)*np.sqrt(1-.001**2*mu/4)
        max_read=np.max(np.maximum(np.array(z['lectura'])[0,-1],0)) if 'lectura' in z else 0.
        amplitudes.append(f"λ−6400={lam-6400:.8g}, residual al prolongar {z['residuo_prolongacion']:.2g}, " 
            f"máxima ganancia de cara de Φ {max_read:.3g} por unidad modal y escala armónica de lectura Φ {(np.linalg.norm(g[:2,0])+np.linalg.norm(g[:2,1]/sigma[:2]))*max_read:.3g} para ese diagnóstico")
    edge.append(f"- **{n.capitalize()}**: forma regular, q en el borde inferior ({fmt(low['regular_q'])}), v ({fmt(low['regular_v'])}); "
        f"normas filtradas altas k=32 más su reserva de redondeo ({fmt(np.array(hi['norma'])+hi['allow_float_conservador'])}; q y luego v). "
        f"Modos de R320: {'; '.join(amplitudes)}. Fuerza exterior más allá de R1024, efecto directo en v de la cara exterior antes de pasar por el lector ({fmt(far['v_max_hasta899999'])}).")
cost={"evolucion_libre_s":duration('corrida_libre.log'),"reproduccion_libre_s":duration('coste_libre_limpia.txt'),
      "lectura_s":duration('coste_lectura.txt'),"reproduccion_lectura_s":duration('coste_limpia.txt')}
s=f"""# Reserva: auditoría de la cola libre de dominio creciente

**Igualdad incidente indeterminada.** El cálculo libre desde las dos retomas exactas de τ=600 es causal desde cada lanzamiento. La separación libre, forzada y cruzada se comprobó contra los tres bloques reservados, sin usarlos para fijar el método. La continuación lineal hasta τ=1000 no se extrapoló como cota física ni abrió las donantes.

## Qué llega al lector

Tras la retoma se integra con la no linealidad apagada y el mismo FV–Verlet, origen, paso y dependencia espacial completa. Se proyecta el estado libre en los dos vectores auxiliares (con su prolongación impar), conservando la historia previa del lector y el estado a ambos lados del empalme en τ=0. Para la rama física se emplea el estado proyectado almacenado; no se reentrena el lector. El defecto de comparación del prefijo causal fue {max_prefix:.3g} en campos leídos.

El borde inferior se midió con la solución radial regular de la recurrencia discretizada, además del peso decreciente de Green. No hay espectro físico por debajo del borde de masa: la forma espacial FV es no negativa. Exactamente en λ=0 la solución regular constante no es normalizable en el dominio abierto. Los fasores de umbral no son densidades espectrales normalizadas de la traza entrante. En el borde superior de la banda espacial continua (λ=6400), el filtro polinómico acota la norma de estado proyectada sobre λ≥6400 al utilizar el operador exacto; se incluye un margen de aritmética para el diagnóstico. Los modos localizados de prueba en cajas R160/R320 no son un censo de la acumulación al borde. Sus residuos, pesos en cara y ganancias del lector se registran por separado. Una ganancia no nula demuestra que no cabe descartar automáticamente esos modos al leerlos, pero no prueba que una señal tardía física esté dominada por ellos.
{chr(10).join(edge).replace('ganho','ganancia')}

## Controles reservados y primer momento

Las ternas son energía, carga y primer momento centrado (E·τ) en r=60. La respuesta forzada es física menos libre después del mismo lector; se incluye su flujo propio y **dos veces** la forma polarizada libre × forzada. No se atribuye toda esta diferencia a fuerza fuera de una única corona.

| Rama | τ | Libre | Forzada | Interferencia | Física |
| --- | --- | --- | --- | --- | --- |
{chr(10).join(rows)}

Para cada autoaporte y cruce, con la ponderación nativa de Φ y χ, se escribe el flujo de energía como (Bₙ−Bₙ₋₁)/dt más la parte oblicua de las dos caras, con B proporcional a la diferencia Re(qₙ₊₁* qₙ) entre caras. Se sumó por partes en los pesos del momento centrado y la regla del trapecio: g_b B_b−g_a B_(a−1)−Σ(g_(n+1)−g_n)B_n. Se conservó el término de borde, también para los cruces. Máxima diferencia respecto de integrar el momento directamente: {max_sbp:.3g} E·τ. Cierre de libre + forzada + interferencia en E/Q/M: {fmt(max_cross)}. En un modo ligado aislado y real en espacio, su carga propia es cero y la oblicua propia de energía se cancela, no necesariamente su borde ponderado; tampoco se cancelan automáticamente los cruces entre modos o con lo propagante.

La pieza libre observada entre τ=900 y 999,999 dio ({fmt(res['original']['libres_despues900']['EQM'])}) para la original y ({fmt(res['adelantada']['libres_despues900']['EQM'])}) para la adelantada. Son integrales de la continuación **sin** fuerza posterior a τ=600, no cotas del futuro completo. La fuerza archivada más allá de R1024 se propagó como cota de campo por el cono de Verlet; no se convirtió esa cota bruta en error de flujo sin controlar la ganancia causal y los cruces. Los momentos de fuente del collar r60…62 son controles con fase, no una medida autónoma del flujo incidente.

## Qué falta para abrir las donantes

Falta una cota del continuo físico a ambos bordes, de la fuerza futura exterior de Φ y χ y de su respuesta en el lector direccional. La estimación de energía de Verlet para Duhamel sólo acota la norma con la integral de la norma de fuerza; una cota uniforme no hace sumable el primer momento. Hace falta controlar la traza ponderada en tiempo (o justificar, con espectros físicos y fuerzas, regularidad de media derivada en frecuencia más control de los modos ligados y sus términos de borde). Los bloques reservados sirven como contraste de una cota propuesta y como medición de la diferencia forzada, pero aquí no se fijó una envolvente que se pudiera extrapolar más allá de ellos.

Una condición suficiente que se podría verificar sin ajustar una ley de potencia a esos tres bloques es acotar, en cada cara, las normas `ℓ²(w)` de los campos y velocidades leídos (libre y Duhamel), con `wₙ=dt·(1+|τₙ−c|)`. Por Cauchy–Schwarz cada producto cruzado queda acotado por el producto de esas normas y los coeficientes del flujo nativo; no basta integrar el módulo de la fuerza sin el peso. Para la parte ligada separada, hay que acotar la diferencia de bordes y la suma interior tras sumar por partes, no aplicar esa condición de decaimiento a un modo estacionario. Si el término de borde no converge, habría que demostrar cancelación en la magnitud física antes de definir el primer momento. El dato que falta no es una cuarta integral finita, sino una envolvente de las proyecciones de estado y fuerza cerca de ambos umbrales y su transferencia a la traza, o una cota equivalente directamente en esas normas ponderadas.

Después de la diferencia medida antes del corte quedan **{fmt(margin)}** para todos los errores y restos combinados (E, Q y centroide, respectivamente). Para cada pulso, (δM−(C−c)δE)/(E+δE) usa su propia energía. Si todo el margen del centroide se destinara al primer momento, la escala máxima combinada sería aproximadamente **6,74×10⁻⁶ E·τ**; cualquier incertidumbre de atribución lo reduce. No se certificó esa precisión ni se abrieron donantes, retención o descarga.

Una ejecución serial. Coste libre {cost['evolucion_libre_s']:.3f} s (800.000 pasos lineales); lectura {cost['lectura_s']:.3f} s; reproducción limpia libre {cost['reproduccion_libre_s']:.3f} s y lectura {cost['reproduccion_lectura_s']:.3f} s. Huellas y código publicados; trazas crudas locales.
"""
(D/'INFORME.md').write_text(s)
files=['PROTOCOLO.md','INFORME.md','RESULTADO.json','cola_libre.py','cola_lectura.py','reproducir_publicacion.sh','preparar.py',
       'LIBRE_LIMPIA.sha256','RELECTURA.sha256','BORDES.json']
(D/'BORDES.json').write_text(json.dumps(bd,indent=2,sort_keys=True)+'\n')
(D/'RECIBO.json').write_text(json.dumps(dict(costes=cost,relectura_limpia_identica=True,repeticion_libre_identica=True,
  sha256={f:sha(f) for f in files},orden='un solo trabajador',par_git='33637f4f00a0f775966932c87584accdd9d71240'),indent=2,sort_keys=True)+'\n')
