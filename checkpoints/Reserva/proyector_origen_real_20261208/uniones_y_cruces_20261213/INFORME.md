# Reserva · Dos uniones auditadas, resolvente y cruce exterior por fase

Base: 78836831e67fc79d2e7b1367aae2c10813f0c7ba. Un trabajador. No se ejecutaron M2 ni evoluciones lineales. No se modifica B, el prerregistro ni el cargo nuevo de la línea 3.

**Dictamen: no está decidida la igualdad en vacío.** Se aceleró la evaluación abierta con residuos comprobados y se redujo a transformadas unidimensionales el núcleo de los cruces separados. No se obtuvo el valor firmado de todo el complemento de B. En la partición ensayada, el primer cruce todavía demasiado ancho es \(\overline U_{\rm ventana} V_{\rm exterior}\) de Φ adelantada en la unión de masa, no la suma temporal del núcleo.

## Qué se acepta del adjunto

- Las catorce salidas se reprodujeron con los 17 archivos fijados y las ocho partes de τ=600. En las dos uniones de semiancho \(1,2×10^{-5}\) en \(p\), el resultado **≤2,808×10⁻¹⁰ E·τ** mide el **cambio de representación**, incluidos cruces con el resto, no la magnitud física de los cruces. El autoaporte aislado de las dos ventanas, ≤7,748×10⁻¹⁰ E·τ, es otro control y no se suma.
- El operador transpuesto usa transposición simple. Al eliminar la semirrecta se resta \(a_{J+1}F_{J+1}/F_J\) en la última diagonal y se añade al observador \(\sum_{l>J}O_l F_l/F_J\). Una matriz racional comprobó las dos hojas y ambas prolongaciones sin usar los pivotes del cálculo principal. El factor de Laplace se verifica por \(4\sinh(t/2)\sinh(t/2\mp ip)\), que da \(|K|\le1/(2t|\sin \Re p|)\). La continuación geométrica usa el denominador racional, no una serie divergente. El radio espacial viene del residuo de sustitución, no de comparar dos cierres finitos.
- El oscilador con campos y velocidades **archivados** de las dos caras en τ=600 verificó la normalización \(i\) que convierte la densidad de salto en traza física. El factor común cancela en autoaportes; al mezclar con fuerza y modos hay que usar la misma convención. Los 600000 y 984000 índices conservan su fase de lanzamiento, el empalme se aplica una vez y la media fila mantiene el reloj de la retoma. No se conjuga Φ al cambiar sólo de hoja espacial.
- Se usan los coeficientes geométricos binarios **congelados**. La sustitución espacial no mide el error del lector físico. El auxiliar del modo 3 conserva sus variables compartidas y se restituye antes de comparar. No se atribuye al error independiente el radio total del modo. No se validan con estas pruebas todas las hipótesis complejas del sector \(W\).

## Cómo se redujo el coste

**Schur por bloques de 48 celdas.** Dos niveles, interfaces y caras internas. Se ensayaron extremos y centro del primer panel, el que toca \(\pi/2\) y su análogo junto al borde alto. Se comprobó en binary128 la solución extendida, con los dos observadores. Los intervalos se solapan con la vía original. El método por bloques evita multiplicar transferencias largas, pero no ganó tiempo y cerca de \(\pi/2\) un radio espacial subió de \(1,68×10^{-29}\) a \(5,81×10^{-23}\). La variante de tres columnas reales en binary128 cambia poco el tiempo y no resuelve el radio alto.

**Weyl y prefijo reutilizables.** Se tabula sólo la razón saliente y los dos sufijos, no la respuesta de la retoma. La elipse entra en el tubo de radio \(0,124s\) del Laplace. En los bordes inferior y superior del tramo regular, 72 evaluaciones por tabla dieron radios de la razón ≤\(7,207×10^{-36}\) y de ambos sufijos ≤\(3,973×10^{-40}\). DCT-I con radios y resto de elipse, no sólo coincidencia nodal. En el centro se comprobó una subbanda de ancho \(2×10^{-4}\). Las comparaciones recomponen ambas hojas hasta el salto.

El prefijo se evalúa con momentos de \(j/N\) en un centro angular y Goertzel de punto fijo. Se repone la fase al aplicar la serie de Taylor; la masa y la cola exponencial acotan su resto. Los extremos de la primera y la última banda pasan con orden 9, y una subbanda de ancho \(4×10^{-6}\) junto al centro con orden 24. El ahorro se amortiza al reutilizar la tabla. No se rebaja la precisión de los campos de retoma.

**Retomas en enteros Q256.** Se implementaron tres columnas reales y productos en GMP. No se confía en el recíproco aproximado que genera las columnas: la sustitución y la contracción se hacen con enteros de escala fija, más el encierro dirigido de la frontera. En los tres controles se separa el modo 3 y se restituyen sus parámetros comunes, en concordancia con la vía independiente. También se ensayó la cadena de tabla Weyl, prefijo y sustitución Q256.

En los extremos ensayados la mediana por sitio bajó de **1,135 a 0,140 s** en masa y de **1,136 a 0,145 s** arriba, una vez preparadas las tablas (≈52 y 55 s, respectivamente). El prefijo solo es barato tras amortizar sus momentos. Los radios independientes máximos del salto en los controles de la cadena fueron 1,411×10⁻²² (masa), 7,032×10⁻²⁷ (subbanda central) y 2,337×10⁻²¹ (alto), aparte de los parámetros comunes. Es una mejora medible frente al barrido directo de los 351693 sitios. No es un tiempo ni un error certificado para el plan entero: faltan el grosor de las cartas restantes, la dependencia común y la integración firmada de los cruces.

## Primer cruce físico que impide decidir

Sea \(Y\) la suma de las dos ventanas y \(Z=X-Y\). Se acotaron **las dos orientaciones físicas** aparte del error de interpolar. La cota de módulo por una cuerda fija dio más de \(10^3\) E·τ. Volví a integrar los mayorantes externos con la **cuerda de cada subintervalo** y separé el terminal alto. Esta cota sustituye la primera estimación auxiliar; no se suma a B ni a EFECTO.json.

| Cruce | Cota conjunta de módulo, E·τ |
|---|---:|
| Ventana en U, exterior en V | 2,83754 |
| Exterior en U, ventana en V | 0,029173 |
| Ambas orientaciones | **2,86671** |

Más del 75 % de la cota conjunta se concentra en una orientación de Φ adelantada en masa (≤2,16053 E·τ). En el mayorante angular de V de ese caso, **11 895,51 de 18 077,35** vienen de (0,01\le p\le0,019988); otros 5946,40 de (0,020012\le p\le0,05). Son términos de un mayorante, no energía medida. El cruce asociado a la ventana alta ya es mucho menor, aproximadamente ≤3,05×10⁻⁹ E·τ para ambas orientaciones y ambos pulsos. Los intervalos simétricos por orientación no permiten certificar el signo en masa.

El peso \(h(n+s)-c\) se trasladó a la ventana por integración por partes angular. En \(\overline{Y_n}\) el factor pasa a \(i h \overline{Y'}+(h s-c)\overline{Y}\). Se aplica también en la orientación inversa y a los desplazamientos de la fracción. El núcleo exterior sólo necesita la serie geométrica con **ambos extremos**. El error no crece con el índice del corte final.

## Núcleo exterior separable y precisión que falta

En la ventana \(\varphi_0\), escribir \(a=\exp(i(\varphi_0-\psi))\) y \(t=\exp(i(\varphi-\varphi_0))-1\). Entonces
\[
 (1-a(1+t))^{-1}
 =\sum_{j=0}^{q-1}\frac{a^j t^j}{(1-a)^{j+1}}
 +R_q,\qquad |R_q|\le\frac{r^q}{(1-r)|1-a|},\quad r=|at/(1-a)|.
\]
Se verifica \(r<0,752\) en ambas uniones, signos y campos. Se separan el factor de inicio y el de final, sin perder el reloj. Esto reduce el cruce exterior a **96 transformadas por orientación y por extremo**, no una matriz de pares. Se verificó con un control continuo, a un corte cercano, a \(10^{18}\) pasos y en el límite de Abel. No se aplica a cruces en el mismo panel ni al autoaporte de \(Z\). Certificar la suma del núcleo no certifica el límite del flujo físico.

Con los mayorantes físicos reintegrados, el error de truncar este **núcleo** es ≤7,428×10⁻¹⁶ E, ≤5,763×10⁻¹⁶ Q y **≤1,514×10⁻¹¹ E·τ** para ambos cruces. Ese resultado no acota el error de reconstruir V ni entrega sus transformadas reales. [Fórmulas para la siguiente integración firmada](PRODUCTOS.md). La réplica limpia comprobó 14 salidas del adjunto y 11 adicionales, byte por byte.

El siguiente cálculo es evaluar con signo las transformadas de \(V_Z\) de Φ cerca de la unión de masa y su orientación inversa, con las dos hojas y la diferencia compleja de pulsos antes del módulo. Faltan esos valores continuos **con fase** y sus radios, los cruces del mismo panel, el autoaporte y los extremos del continuo completo. El comparador de \(6,99×10^{-8}\) E·τ del relevo previo sigue **condicionado** al sector \(W_2\); no es un margen exclusivo. Las cotas sin signo no demuestran exceso. El balance final debe conservar \(c=63,209155810178025\), energía propia por pulso y las tres tolerancias \(2×10^{-8}\) E, \(2×10^{-8}\) Q y \(2×10^{-5}\) de centroide.

La fuerza heredada de 600 a 900, la futura, sus cruces, los modos y el error del lector permanecen aparte. No se abre la siguiente puerta. M2, donantes, piloto y automatización siguen en pausa; cargo nuevo de la línea 3: cero.

[Recibo](RECIBO.json) · [Reproducción](REPRODUCCION.md) · [Evidencia](evidencia/)
