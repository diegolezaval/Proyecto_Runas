# Reserva: separar el estado ligado físico antes de leer la entrada

> **Fe de erratas.** Retiré las proyecciones de fuerza de las retomas de esta entrega: usaban los ajustes de la portadora en lugar de los acoplamientos M2. La [corrección y su comprobación](FE_DE_ERRATAS.md) no alteran los controles ciegos, la lectura libre ni el dictamen.

**Pasa el control ciego. La igualdad de los dos pulsos sigue indeterminada.** La separación elimina una lectura espuria que excedía la tolerancia aun con Φ=0. En las retomas físicas permite descomponer estados y corregir la parte libre reconstruible. No sustituye una cota de la cola forzada ni acredita la entrada tardía de las donantes.

## Primer momento nativo con cortes arbitrarios

Sea u el modo espacial real de χ de norma FV uno, xₙ=θn+φ, qₙ=A u cos(xₙ), vₙ=−A u sin(xₙ) sin(θ)/dt, con cos(θ)=1−dt²(10000+λ)/2. Para la cara r, C=4πr²/h y K=C A²(u_R²−u_L²)/4. El flujo propio exacto es

`Fₙ=(Bₙ−Bₙ₋₁)/dt`, con `Bₙ=K cos(xₙ₊₁)cos(xₙ)`; `Qₙ=0`.

Con pesos gₙ=(τₙ−c) multiplicados por las medias pesas de los extremos, el momento nativo es `g_b B_b − g_a B_(a−1) − Σ(g_(n+1)−g_n) B_n`. La suma interior de B se evalúa como constante más una progresión geométrica de razón exp(2iθ). El cálculo integra exactamente los fragmentos fraccionarios de la interpolación lineal del flujo; para cortes nativos conserva el trapecio registrado. Los seis cortes, incluidos dos entre muestras y cortes que no completan ciclos, se contrastaron tanto en r=60 como en la primera cara radial. Defecto máximo normalizado por K: **6.88e-13**. En r=60 los campos físicos del modo alto son de orden 10^(-362.09) y 10^(-362.24) por unidad modal; se evaluó el momento antes de perderlos por subdesbordamiento. Un flujo propio sin media no acredita un primer momento en ventanas crecientes: el borde ponderado puede oscilar y crecer. No se elimina ese término ni los cruces del balance físico.

## Pruebas ciegas

Se proyectaron campo y velocidad totales del lanzamiento; el lector no leyó las fases reservadas ni la descomposición de la onda. Se retiró la contribución del modo tanto de las caras como del estado y fuerza efectivos del proyector auxiliar. En general, si el solapamiento con un vector auxiliar es b, el término que se retira de su fuerza efectiva es b·[(μ_aux−μ_fís)a+f_fís], con a la amplitud física y f_fís su fuerza proyectada. Para este modo de prueba la fuerza modal es nula en el control y el acoplamiento de las fuentes exteriores de la prueba positiva está suprimido por la cola espacial: el máximo de |u| más allá de r=54 es del orden de 10^(-326.06). El positivo conserva retorno, onda de entrada y radiación de las fuerzas exteriores de Φ y χ; la verdad para puntuar se calcula antes de la mezcla en el control de origen real, no a partir de la salida del lector corregido.

Cada terna es E / Q / M centrado en 63,209155810178025 (E·τ), no centroide del control nulo.

| Prueba | Corte | Entrada de referencia | Sin separar | Corregida | Error corregido |
|---|---:|---:|---:|---:|---:|
| nulo | 231 | 0 / 0 / 0 | 1.813694e-07 / 0 / 1.347082e-05 | 1.665233e-34 / 0 / 5.90911e-33 | 1.665233e-34 / 0 / 5.90911e-33 |
| nulo | 240 | 0 / 0 / 0 | 7.003885e-08 / 0 / -5.239838e-06 | 1.588185e-34 / 0 / 4.513594e-33 | 1.588185e-34 / 0 / 4.513594e-33 |
| positivo | 231 | 1.729868e-08 / 1.548915e-08 / 1.100444e-06 | 2.137241e-07 / 1.546988e-08 / 1.471111e-05 | 1.72796e-08 / 1.546988e-08 / 1.097369e-06 | -1.907727e-11 / -1.92794e-11 / -3.074979e-09 |
| positivo | 240 | 1.734395e-08 / 1.553037e-08 / 1.108242e-06 | 7.194548e-08 / 1.548294e-08 / -9.339752e-06 | 1.729662e-08 / 1.548294e-08 / 1.100321e-06 | -4.732947e-11 / -4.743022e-11 / -7.920965e-09 |

Ambos cortes están dentro de las tolerancias registradas; mayor variación de cualquiera de las componentes al agregar muestras al prefijo: 2.59e-15 en sus unidades. `CALIBRACION.json` separa el cruce entre entrada directa y fuerza, y conserva el aporte propio de χ y su interferencia física, incluidos signo y logaritmo para números inferiores al rango de float64.

## Retomas y lectura libre, sin nuevas evoluciones M2

Se verificaron huellas y se proyectaron los estados **en cada retoma**. Las proyecciones de fuerza de esta entrega fueron retiradas; no se usan para ninguna conclusión. Los dos valores aislados del operador radial se sitúan cerca de 6400.012364023673 y 6594.203604878068; el resto de la familia superior, si está sobre 6400, no se identifica con esos dos vectores. Los residuos físicos espaciales completos de los vectores prolongados, medidos con aritmética extendida, son 5.09e-13 y 4.19e-16, respectivamente; no son cotas de intervalo. En particular, el componente interior del primer residuo no debe reemplazarse por el pequeño salto de prolongación. El filtro espectral del resto usa potencias de A/6400 y sólo diagnostica norma de estado en λ≥6400; no acota ni la traza temporal ponderada ni ambos umbrales. Los rangos de solapamiento tampoco equivalen a incertidumbre física del lector.

| Rama | τ | Amplitudes χ de los dos modos |
|---|---:|---: |
| original | 600 | 2.441682e-20 / 1.681045e-20 |
| original | 700 | 2.441682e-20 / 1.681045e-20 |
| original | 800 | 2.441682e-20 / 1.681045e-20 |
| original | 900 | 2.441682e-20 / 1.681045e-20 |
| adelantada | 600 | 3.058058e-20 / 2.579515e-20 |
| adelantada | 700 | 3.058057e-20 / 2.579517e-20 |
| adelantada | 800 | 3.058058e-20 / 2.579515e-20 |
| adelantada | 900 | 3.058059e-20 / 2.579516e-20 |

En la continuación libre desde τ=600 ambos modos se retiraron con sus velocidades y fase, conservando la historia original anterior a la retoma. Los siguientes cambios incluyen la respuesta del lector a ese empalme; no los confundimos con una corrección desde el lanzamiento de la trayectoria M2 física.

| Rama | Ventana | Libre corregida E/Q/M | Cambio al separar E/Q/M |
|---|---:|---:|---:|
| original | 600 a 700 | 4.825374e-17 / 4.72047e-17 / 2.815852e-14 | 1.081793e-24 / 2.042646e-25 / 6.341216e-22 |
| original | 700 a 800 | 3.143667e-17 / 2.857716e-17 / 2.147526e-14 | 3.157957e-24 / 2.455266e-24 / 2.097842e-21 |
| original | 800 a 899.999 | 1.990814e-17 / 1.580891e-17 / 1.558985e-14 | 6.496825e-24 / 6.878608e-24 / 4.725222e-21 |
| original | 900 a 999.999 | 1.233661e-17 / 8.071681e-18 / 1.088126e-14 | -1.436443e-23 / 3.504059e-23 / -1.246712e-20 |
| adelantada | 600 a 700 | 2.786596e-13 / 2.702911e-13 / 1.631654e-10 | -1.094039e-22 / -1.065251e-22 / -6.716745e-20 |
| adelantada | 700 a 800 | 1.368433e-13 / 1.329141e-13 / 9.225639e-11 | 3.506278e-23 / 3.374164e-23 / 2.28113e-20 |
| adelantada | 800 a 899.999 | 3.307178e-14 / 3.191067e-14 / 2.591517e-11 | 5.562405e-23 / 5.303237e-23 / 4.555581e-20 |
| adelantada | 900 a 999.999 | 1.127376e-14 / 1.085674e-14 / 9.750459e-12 | -5.732778e-23 / -5.038232e-23 / -4.909566e-20 |

El archivo físico no contiene a paso nativo la proyección de la fuerza **sobre los modos físicos**. Las seis fuerzas archivadas corresponden a los vectores auxiliares y no permiten reconstruir esa proyección. La pieza libre no mide esa falta. Para la parte ligada forzada, la recurrencia necesita f_fís en cada paso (o una cota integral de su contribución), con los reinicios y el empalme preservados. El informe previo ya midió la diferencia física−libre y el cruce en tres bloques; aquí no se extrapola una envolvente de fuerza futura desde esas diferencias o desde las retomas.

## Dictamen de la puerta de vacío

El último prefijo **físico** publicado hasta τ=899,999 permanece en ΔE=3.4872338e-10, ΔQ=1.0650117e-09, Δcentroide=-5.5694798e-08 (adelantada menos original). Al acotar la cola hay que convertir el momento de cada rama con **su propia** energía total, `Cᵢ=c+Mᵢ/Eᵢ`; no dividir la diferencia de momentos por una energía común. El margen antes de sumar todos los restos e incertidumbres es **1.965128e-08 / 1.893499e-08 / 1.994431e-05** en E / Q / centroide. Si se destinara todo el margen de centroide al momento, la escala combinada es ≈6,74×10⁻⁶ E·τ.

No se demostró sumabilidad de la parte propagante cerca de ambos bordes, ni se acotaron la excitación restante, la fuerza futura de Φ y χ, sus cruces y el error de atribución a la cara. La separación correctamente calibrada para un modo alto no cubre esa familia. No se publicó un nuevo centroide físico corregido, no se acreditó igualdad ni desacuerdo, y no se abrieron donantes, retención o piloto. La calibración y la auditoría de retomas se reprodujeron byte por byte. Los datos crudos permanecen locales.
