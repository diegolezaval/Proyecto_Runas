# Paso 3 · banda B sola sobre las donantes reales

**Completado: tres ramas seriales, ninguna mezcla.** Se usó la misma B positiva en los estados cargada/gemela reales de τ=300 y en vacío, con la fase fijada en el [prerregistro](PRERREGISTRO.md) antes de integrar. Contraste de la mezcla: **indeterminado, no hay señal que presentar como predicción verificada ni negativo general.** Piloto, captura, recarga y automatización siguen en pausa.

## B medida

La huella del pulso se cotejó contra `DISENO.json`. En vacío, E inicial 0,013493741921932478 y Q +0,004207465394665032. El máximo de incidencia energética de Φ en vacío se observó en s=85.75 (r=60) y s=106.75 (r=40), frente a la llegada de la portadora de referencia fijada en s=85,7396596885 (r=60); no hubo reajuste. Se reutilizan A histórica y los controles sin onda principales, a iguales R512, h=0,025, dt=0,0005, s≤480 y con iguales huellas de preparación.

Flujos acumulados salientes positivos, con entrada ya contabilizada. En cada donante se resta su evolución sin onda; las medias de s=400…480 usan tiempos enteros comunes sin interpolar. X de la corona/inventario se mide respecto de s=0, no es un término de error ni se descuenta dos veces el incidente. Columnas: E / Q.

| Observable | r=40 | r=60 | Corona: diferencia de caras o inventario |
|---|---:|---:|---:|
| Y cargada | -7.313046e-06 / -8.125538e-06 | -7.304545e-06 / -8.117086e-06 | +8.500788e-09 / +8.452208e-09 |
| Y gemela | -7.308500e-06 / -8.120555e-06 | -7.309413e-06 / -8.121456e-06 | -9.126717e-10 / -9.010090e-10 |
| D = Y cargada − Y gemela | -4.545641e-09 / -4.982790e-09 | +4.867818e-09 / +4.370427e-09 | +9.413460e-09 / +9.353217e-09 |
| Cambio de inventario diferencial | +4.553414e-09 / +4.991261e-09 | -4.860050e-09 / -4.361763e-09 | -9.413463e-09 / -9.353025e-09 |
| Residual del pulso en vacío | -5.348898e-17 / -1.308181e-17 | +2.029344e-16 / +1.863646e-16 | +2.564234e-16 / +1.994464e-16 |

El signo de Y es entrante para ambas. Un D positivo en r=60 no basta: en r=40 el contraste neto es entrante y la corona pierde inventario diferencial. En r=60 el máximo cierre diferencial tardío es 1,51×10⁻¹¹ E / 1,64×10⁻¹¹ Q. Las dos medias diferenciales por mitades son +7,423×10⁻⁹ / +6,905×10⁻⁹ y +2,312×10⁻⁹ / +1,836×10⁻⁹ (E / Q), un cambio de hasta 2,56×10⁻⁹ E / 2,54×10⁻⁹ Q respecto de la media completa. El JSON conserva cierres, picos y mitades. Con una sola configuración, los cierres y la réplica de lectura no acotan el error de propagación de B. El residual de vacío se reporta por separado; no altera D al ser común.

## Inferencia conjunta: qué mide el proxy y qué no

Se usó una misma candidata fija en los dos contrastes: 0.720405775097 A + 0.693552819323 B en coordenadas físicas, conservando las fases y la llegada fijadas (≈51,9 % / 48,1 % del recurso). Las trazas separadas se restaron de su control sin onda y se superpusieron a escala. En r=60, con el stencil de orden 12 a Δs=0,25:

| Proxy de Φ en s=400…480 | Y cargada E / Q | D E / Q |
|---|---:|---:|
| Flujo total de la traza superpuesta menos sin onda | +1.196336e-04 / +1.329780e-04 | -2.651567e-09 / -2.028189e-09 |
| Solo cruce algebraico A–B | +1.144949e-04 / +1.272625e-04 | -4.850354e-10 / -5.334833e-10 |

No es una predicción con 3U. En A sólo están archivadas las fases de Φ en las caras, no sus velocidades ni χ. Para E se reconstruyeron derivadas a partir de muestras; B tiene velocidades guardadas, lo que permite contrastar el sesgo de reconstrucción. En r=60, usar los órdenes 8 y 12 a cadencia 0,25 cambia E de Y cargada en 2,89×10⁻⁸, y el cribado grueso de cadencia 0,5 cambia ese valor en 4,39×10⁻⁶; el D energético cambia como máximo 2,75×10⁻¹¹ entre las tres lecturas. El proxy de E de A sola se separa del flujo completo en alrededor de 1,23×10⁻¹⁰ en la media tardía. Esos contrastes son observaciones sobre la lectura, no una envolvente del cruce no lineal. La comparación de órdenes y cadencias en `RESULTADO.json` cuantifica sensibilidad del proxy, no incertidumbre de la trayectoria. A y B en los ejes de amplitud no miden el término mixto del sistema ni acotan el error de respuesta al cambiar amplitudes. Aun si cerrara el balance contable de cada caso, puede existir un término proporcional al producto de amplitudes que se anula en ambos ejes. Por eso no se transfiere a la mezcla la incertidumbre del caso A ni se asigna cero al resto no medido.

## Medición mixta concreta, no autorizada ni realizada

Prueba una única señal con los factores, fase, llegada y huella de `mezcla_propuesta_no_ejecutada` en el JSON, en cargada, gemela y vacío con idénticos parámetros R512, h=0,025, dt=0,0005, hasta s=480. Verifica en vacío que el recurso real con signo separado cabe bajo ambos techos; no usa cancelación positiva/negativa para aprobar. Reutiliza los mismos controles sin onda. Mide en ambas caras flujo firmado nativo e inventario de núcleo y corona, más trazas Φ, χ y velocidades. Resta, por rama y en D, el proxy prefijado del flujo mixto medido y conserva el residuo junto con todas las componentes de incertidumbre. Esto mide interferencia y fallo de superposición **conjuntamente para esa señal**, y permite revisar origen, no demuestra optimalidad en fase. Para separar exactamente el cruce no lineal de cambiar la amplitud de cada banda harían falta controles a amplitud parcial, que no se requieren para medir directamente el resultado de la candidata. No escalar la respuesta de una donante a partir de la otra.

Sólo se presenta una mezcla como verificada si las cotas inferiores de Y cargada y D cruzan los dos mínimos y el inventario r<40 respalda el origen; si el resultado queda cerca del umbral hacen falta controles independientes de paso, malla, caja y cola. Ausencia de diferencias en cierre no descarta esos controles.

## Coste y recibo

- B sola: 2.880.000 pasos, un único trabajador. Integración y adquisición: 9 min 4.59 s en total (cargada 2 min 56.40 s, gemela 2 min 52.26 s, vacio 3 min 15.93 s). Lectura inicial 1.25 s y segunda lectura 1.83 s.
- La medición mixta principal costaría tres ramas y otros 2.880.000 pasos: referencia directa ≈9 min 4.59 s, más lectura, controles si hicieran falta y copia de verificación. Es una estimación apoyada en este ensayo, no un tiempo medido de la mezcla.
- Copia Git limpia del prerregistro: se verificaron los insumos SHA-256, el pulso, los NPZ, los flujos e inventarios finales, las series históricas y el JSON repetido byte a byte con los mismos datos. **No se repitieron las trayectorias**: la autorización cubrió las tres ramas originales.
- [Resumen numérico](RESULTADO.json), [script de integración](b_sola.py), [lector](leer_b.py), [recibo](RECIBO.json), [huellas](HUELLAS.txt). Los tres NPZ crudos quedan en el área de trabajo local. Esquema: `series` en cadencia 0,25 con columnas s, E, Q, E40, Q40, E60, Q60, FE40, FQ40, E40_positivo, FE60, FQ60, E60_positivo, E_corona, Q_corona, W; `sondas` con ejes muestra, campo/velocidad, ReΦ/ImΦ/χ y celdas 40i,40e,60i,60e. `q,v,F` son el estado final y los acumulados al paso nativo.
