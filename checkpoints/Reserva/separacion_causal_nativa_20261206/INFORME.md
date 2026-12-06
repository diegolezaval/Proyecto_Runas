# Reserva · lector causal FV–Verlet y extensión comprobada en vacío

**Calibración y presupuesto del prefijo causal aprobados. La igualdad incidente completa y el efecto de la cola sobre las donantes quedan indeterminados.**

## Calibración independiente

Se inicializó la memoria del control manufacturado con un período **anterior** completo de campos, velocidades y fuerzas totales. Las componentes conocidas se reservaron para puntuar. En τ231 se recuperó **+2.069164e-08 / +2.012528e-08 / +2.328804e-06** (E/Q/primer momento centrado en 63,209155810178025) y en τ240 **+2.160668e-08 / +2.101575e-08 / +2.486255e-06**. Se incluye coherentemente la contribución Φ exterior, y se conserva la respuesta forzada de χ. Añadir τ231…240 no cambió el prefijo, ni siquiera con una perturbación de campo sólo posterior al corte. El mayor error del control positivo fue 1.020e-19 / 9.388e-20 / 1.799e-17; el falso ingreso del control nulo fue 4.380e-27 / 1.372e-27 / 7.207e-25. [Protocolo](PROTOCOLO.md) · [Control](CONTROL.json).

## Prefijo físico y cara exterior

Las cuatro trazas antiguas se procesaron sin una extensión periódica, al paso nativo. Se resolvió el operador causal FV–Verlet para los campos y para la influencia exterior equivalente: la celda que flanquea r62 representa la condición medida y, entre r60 y r62, se incluye la fuerza observada. Reproducir la extracción de r60 con la cara de r62 fue una comprobación aparte, con la semilla exacta de campos y velocidades y la fuerza del collar. Fuera de r62, la influencia sobre el collar queda incorporada por la cara en el problema discreto; ello no equivale a conocer las fuentes remotas ni a poder darles una envolvente tras τ900.

Con retorno: Δ(E/Q/centroide) **+3.065587e-10 / +1.022872e-09 / -8.702460e-08**; sin retorno +3.065767e-10 / +1.022866e-09 / -8.702469e-08. Para el prefijo causal con retorno se reservó **3.338e-09 / 4.350e-09 / 5.009e-06** (envolvente de las comprobaciones de collar y contorno, contribución χ íntegra en L¹ y margen de calibración). No se sumó de nuevo la contribución del retorno; las ramas ya la incluyen. El presupuesto de prefijo permite el control de vacío extendido, no garantiza la igualdad completa. [Datos agregados del prefijo](PREFIJO.json).

## Extensión verificada

Se ejecutaron en serie la referencia y la adelantada intactas, congeladas, en R1024 hasta τ900. No se repitieron las ramas sin retorno ni se usaron donantes. Hubo 2 184 000 pasos nativos en total y 496.95 s de tramos registrados (menos si hubo recuperación, véase el recibo). Se cotejaron ambas historias guardadas en las mismas sondas hasta τ240; máximos en campos/velocidades:

- original: 240,000 muestras; máximo 0.000e+00; igualdad exacta: sí.
- adelantada: 624,000 muestras; máximo 1.618e-15; igualdad exacta: no.

La respuesta desde la pared queda contrastada con las tres sondas de guarda. Para el **lead lineal homogéneo** y el muro rígido frente a una salida radiativa, los mayores límites (E/Q/momento) hasta τ900 son 1.846e-21 / 5.515e-22 / 1.545e-18. Se usó el módulo del núcleo causal en un círculo de Z, no la velocidad de grupo como una frontera estricta. Este control no certifica por sí solo la corona FV no lineal ni retornos que lleguen después de τ900. [Modelo de guarda](EXTENSION.md).

| Intervalo | Entrada original L¹ E/Q/momento | Entrada adelantada L¹ E/Q/momento | Diferencia firmada E/Q/momento |
|---|---|---|---|
| 240.000…300 | 3.732e-16 / 3.535e-16 / 7.622e-14 | 2.718e-11 / 2.647e-11 / 5.502e-09 | +2.717498e-11 / +2.646786e-11 / +5.502100e-09 |
| 300.000…540 | 2.100e-16 / 1.500e-16 / 6.791e-14 | 1.611e-11 / 1.564e-11 / 4.682e-09 | +1.610831e-11 / +1.564381e-11 / +4.681701e-09 |
| 540.000…600 | 3.747e-17 / 3.707e-17 / 1.896e-14 | 2.473e-13 / 2.385e-13 / 1.245e-10 | +2.472794e-13 / +2.384324e-13 / +1.245015e-10 |
| 600.000…700 | 4.823e-17 / 4.719e-17 / 2.815e-14 | 2.787e-13 / 2.703e-13 / 1.632e-10 | +2.786106e-13 / +2.702431e-13 / +1.631368e-10 |
| 600.000…900 | 9.959e-17 / 9.279e-17 / 6.525e-14 | 4.486e-13 / 4.351e-13 / 2.813e-10 | +4.484776e-13 / +4.350261e-13 / +2.812737e-10 |
| 700.000…800 | 3.140e-17 / 2.858e-17 / 2.145e-14 | 1.368e-13 / 1.329e-13 / 9.226e-11 | +1.368131e-13 / +1.328868e-13 / +9.223580e-11 |
| 800.000…900 | 1.995e-17 / 1.702e-17 / 1.565e-14 | 3.307e-14 / 3.191e-14 / 2.592e-11 | +3.305382e-14 / +3.189620e-14 / +2.590118e-11 |

| Hasta τ | ΔE/ΔQ/Δcentroide firmados |
|---|---|
| 240 | +3.064726e-10 / +1.022828e-09 / -8.702430e-08 |
| 540 | +3.497558e-10 / +1.064940e-09 / -5.689623e-08 |
| 600 | +3.500031e-10 / +1.065178e-09 / -5.652790e-08 |
| 700 | +3.502817e-10 / +1.065449e-09 / -5.604527e-08 |
| 800 | +3.504185e-10 / +1.065582e-09 / -5.577240e-08 |
| 900 | +3.504516e-10 / +1.065613e-09 / -5.569577e-08 |

## Dictamen y condición de continuación

Entre τ600 y τ900 el contraste de entrada fue +4,485×10⁻¹³ E, +4,350×10⁻¹³ Q y +2,813×10⁻¹⁰ E·τ de momento centrado. Al repetir el análisis en el segundo contorno, el cambio de ese contraste fue 3,49×10⁻¹⁷ E, 1,34×10⁻¹⁷ Q y 2,79×10⁻¹⁴ E·τ; esto mide estabilidad numérica, no la cola física sin observar. La entrada adelantada sigue siendo resoluble en τ800…900. Aplicando el presupuesto de prefijo como reserva, quedan aproximadamente 1,63×10⁻⁸ E, 1,46×10⁻⁸ Q y 1,49×10⁻⁵ de centroide frente a las tolerancias, antes del resto no acotado. No se acreditó un decaimiento verificable que controle la banda cercana al umbral de masa y la fuente exterior después de τ900; un par de ventanas decrecientes no acota su primer momento. No se declara ni coincidencia completa ni desacuerdo. Se conserva el resultado del lector y se detiene la extensión en τ900.

**Cola durante la lectura.** En τ300…540, la adelantada tiene 1,61×10⁻¹¹ E y 1,56×10⁻¹¹ Q de entrada absoluta en vacío; la traza entrante de Φ alcanza 3,64×10⁻⁹ en campo y 3,73×10⁻⁹ en velocidad. En τ240…300 la entrada acumulada adicional es 2,72×10⁻¹¹ E y 2,65×10⁻¹¹ Q. Esto caracteriza la perturbación que podría llegar, no su efecto sobre la lectura. Los adjuntos archivados del pulso al tiempo inicial no acotan el transporte de una entrada distribuida en el tiempo sobre la nueva preparación ni su interferencia con ambas donantes. Sigue faltando esa cota y su resto no lineal; no se abrió retención, donantes, receptora ni piloto.

**Siguiente medida, no ejecutada.** Usar las retomas de vacío en τ900 para una estimación separada del resto dispersivo: acotar la masa espectral próxima al umbral y el resto de fuerzas exteriores en el problema sin pared, y demostrar un momento sumable antes de extender otra vez por tiempo bruto. Para el segundo control, construir una cota de respuesta de superficie a partir de la traza ya medida, válida para ambas donantes y sus controles de lectura, incluyendo el tramo antes de τ300 y el resto no lineal. No se ha ejecutado ninguno de estos cambios de frente; automatización recurrente en pausa.

[Recibo](RECIBO.json). Los campos, retomas, trazas y lecturas detalladas permanecen locales.
