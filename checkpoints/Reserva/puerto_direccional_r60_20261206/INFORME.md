# Puerto direccional alrededor de r=60 · prueba en vacío

**Alcance.** Pulsos congelados (referencia y preparación con banda lenta adelantada), sin donantes. R576, FV–Verlet, h=0,025 y Δτ=0,001. Referencia desde τ=0; adelantada desde τ=−384, sin cortar la historia antes del retorno. Se adquirieron 864.000 pasos exteriores en serie. [Prerregistro](PROTOCOLO.md).

## Qué mide el puerto

Se separan una terminación común en r=56 y la lectura en las dos celdas que encierran r=60. La rama «+» repone la historia del retorno con la señal registrada en la unión; la «−» conserva la misma inicialización, puerto y duración y pone a cero solo esa señal. Una tercera rama, intacta, coteja la restitución. Se guarda la fuerza no lineal de Φ y χ para 320 celdas entre r=56 y 64 y se resta su solución particular FV antes de ajustar los modos propagantes entrante y saliente. Se conservan los términos evanescentes, en particular la respuesta forzada de χ, y la corrección por extremos temporales. El ancho del collar y el relleno temporal son controles de sensibilidad del análisis, no nuevos pulsos. Se apartan sondas del ajuste. La coincidencia exacta al reponer valida el montaje con la señal reconstruida a partir del intacto; por sí sola no valida la atribución direccional.

En cada ventana, si I es la entrada medida, se calcula Δ=(I_adel,−−I_orig,−)+(I_adel,+−I_adel,−)−(I_orig,+−I_orig,−). Es idéntica a I_adel,+−I_orig,+. No se añade de nuevo el trabajo en r56 al flujo r60. Los cruces se guardan aparte, tanto firmados como en L¹. El tercer número de los vectores de la lectura es el momento energético centrado en 63,209155810178025, no el centroide ni una cota para éste.

## Controles y balances

* Señal sin entrada propagante, con retorno de 0,338 E, interferencia y particular de χ: falsos positivos ≈7,86×10⁻³² E / 2,44×10⁻³² Q con la fuente incluida; si se ignora esa fuente, ≈6,21×10⁻¹⁰ E / 1,95×10⁻¹⁰ Q. El cruce absoluto llega a 3,09×10⁻⁵ E / 9,66×10⁻⁶ Q.
* Entrada en banda lenta conocida: 1,310×10⁻⁸ E / 1,208×10⁻⁸ Q (del orden solicitado; su cociente E/Q viene de la banda, no se ajusta Q aparte). En las fases ensayadas, error con la corrección menor que 4,50×10⁻²² E / 3,70×10⁻²² Q. Estos controles manufacturados prueban separación en señales de respuesta conocida, no acotan la incertidumbre de la trayectoria real.
* Reflexión lineal ponderada en las muestras ensayadas de la unión: amplitud relativa 9,91×10⁻⁹ (portadora), 1,01×10⁻⁸ (lenta) y 1,15×10⁻⁸ (χ); residuo de la respuesta impulsiva ≤4,34×10⁻¹⁹. No son cotas de reflexión física fuera de lo muestreado ni de una corrida posterior a τ240. El lead de longitud 440 requiere una guarda nueva o una comprobación de continuación antes de certificar ventanas tan tardías como τ540…600 desde el lanzamiento adelantado.
* El flujo **neto**, con entrada positiva, en r60 durante τ125…240 sin retorno fue (+1,07×10⁻¹⁴ E, +8,40×10⁻¹⁵ Q) para la referencia y (+4,230×10⁻⁹ E, +3,807×10⁻⁹ Q) para la adelantada; con retorno fue (−0,3380170 E, −0,1055575 Q) y (−0,3380004 E, −0,1055422 Q). Neto no significa entrada propagante.
* Trabajo/carga de la fuente de restitución en r56, durante esa misma ventana: (+0,67603405 E, +0,21111503 Q) y (+0,67600108 E, +0,21108466 Q), respectivamente. El lead recibe una parte. [Balances por cara y rama](BALANCES.json), [controles conocidos](CONTROLES.json), [respuesta de la frontera](FRONTERA.json).

## Resultado y decisión

**Indeterminado. Se cierra esta prueba en τ=240, sin extender el vacío ni abrir las donantes.** El control en señales conocidas pasa, pero no se logró una cota direccional transferible a la preparación adelantada durante el retorno.

La lectura central usa relleno temporal y collar ancho e incluye la fuente propagante del lado exterior. Su contraste acumulado, adelantada menos referencia, es **+2,066×10⁻⁹ E, +2,706×10⁻⁹ Q y −1,453×10⁻⁶ en el centroide**. Al cambiar relleno y ancho del collar, el contraste de E varía entre **+2,066×10⁻⁹ y +1,707×10⁻⁸**, una dispersión de 1,500×10⁻⁸ frente al margen adicional disponible de 1,31×10⁻⁸. Q varía entre **+2,706×10⁻⁹ y +3,913×10⁻⁹**; tampoco se obtuvo una cota de Q. El cambio de centroide estimado va de **−2,136×10⁻⁵ a −1,320×10⁻⁶**, y por tanto cambia de lado respecto de la tolerancia absoluta de 2×10⁻⁵. Ninguna de estas dispersiones es por sí misma un intervalo de error físico. Las cifras centrales no prueban igualdad y el extremo del centroide no prueba desacuerdo.

En τ125…240 se mide una entrada adelantada−referencia con retorno de **+3,896×10⁻⁹ E y +3,446×10⁻⁹ Q**. El cambio al reponer el retorno resulta **−3,197×10⁻¹⁰ E y −3,469×10⁻¹⁰ Q** para la adelantada, y ~+1,51×10⁻¹⁵ E / +7,55×10⁻¹⁶ Q para la original. Para la ventana 125…240, el cambio estimado de la adelantada cambia de signo según el análisis. Además, el residuo absoluto del flujo reconstruido es de orden 10⁻⁵ E/Q en la adelantada con retorno, después de contabilizar los cruces explícitos; el análisis no certifica qué parte de ese residuo tiene dirección entrante. No se suma el residuo entero como si fuese flujo físico, pero tampoco se toma el pequeño cambio central como medida verificada del retorno sobre la entrada.

### Puertas que permanecen cerradas

- **Presupuesto incidente:** no se ha demostrado `|Δ|+U ≤ 2×10⁻⁸` para E y Q y `≤2×10⁻⁵` para el centroide. Antes de prolongar habría que distinguir dispersión temporal del puerto, error de borde y residuo de la fuente en presencia del retorno real. No se midieron la cola posterior a τ600 ni su primer momento. No se declara presupuesto desigual.
- **Efecto sobre la lectura hasta τ540:** no se obtuvo cota. No basta la entrada firmada pequeña en el vacío: faltan la amplitud/fase direccionales de la cola en ese tramo y una cota de su respuesta en cada donante con la lectura. Tampoco se abrieron retención, descarga, captura, recarga, receptora ni piloto. Automatización de proyecto en pausa.

## Reproducción y archivos

La reposición coincidió con el intacto en campos y velocidades de las **13 sondas al paso nativo** en ambas preparaciones. El intacto coincide, fila por fila, con el archivo anterior en las celdas de r60 ([cotejo y SHA-256 de datos nativos](COTEJO.json)). La adquisición M2 de las dos preparaciones en serie tomó 496,75 s en los tramos registrados, sin contar la lectura espectral ni la reorganización del archivo. El recibo separa la comprobación desde copia limpia de las evoluciones. Los datos nativos y las retomas se conservan localmente, no se publican.

[Recibo](RECIBO.json) · [Script de lectura](leer.py) · [Script de tablas](tabular.py) · [Comprobación limpia](verificar.sh). El archivo detallado de lecturas y contraste y las tablas completas se conservan localmente.
