# Reserva: cruces de la unión de masa con sus dos vecinos

Base: 9532c3449d68850808df6daa9dcbdf0b95ffae59. La cadena Q256 se mide donde domina el mayorante exterior de Φ, no en p≈0,00011. Se evalúan ambos campos, signos y pulsos, con la historia de cada lanzamiento, dos hojas, dos caras y un único empalme de la adelantada. La incertidumbre modal común se incluye en las cotas de interpolación; no hay cargo físico nuevo. Un trabajador, sin evoluciones.

## Cota física uniforme

Y es el salto multiplicado por la ventana suave de centro p=0,02 y semiancho de panel 0,000012. Z es el salto libre proyectado restringido al tramo exterior indicado. La tabla cubre **las dos orientaciones y ambos campos**, desde τ=900 hasta cualquier corte posterior, incluso fraccionario. Las columnas son mayorantes en E·τ, no valores con signo:

| Tramo exterior p | Original | Adelantada | Contraste adelantada−original |
| --- | ---: | ---: | ---: |
| [0,019788; 0,019988] | 3,110×10⁻¹⁰ | 1,443×10⁻⁹ | 1,762×10⁻⁹ |
| [0,020012; 0,020212] | 2,378×10⁻¹⁰ | 1,821×10⁻⁹ | 2,121×10⁻⁹ |
| Suma antes de redondear | 5,488×10⁻¹⁰ | 3,264×10⁻⁹ | **3,882×10⁻⁹** |

Los dos paneles estrechos (anchura 0,000012) están dentro de estos tramos: son controles y no se suman. La tabla cubre el producto físico, no sólo el cambio de interpolante. No se vuelve a descontar si el cruce ya está dentro de un futuro balance global.

El salto se interpola en Lobatto. El resto de la elipse y los radios nodales encierran altura y derivada. En el reloj nativo, por Parseval y Cauchy sobre los índices activos, la cota es 2π Cγh[(c+2h)‖F_Y‖₂+h‖∂φF_Y‖₂]‖G_Z‖₂. El peso se traslada sólo al factor de la ventana, que se anula en los extremos: se derivan sus flancos cúbicos y el multiplicador de velocidad −i sin(φ)/h cuando F es V. Se usan las dos orientaciones U,V y V,U (conjugadas en el producto), con ambos signos en arcos disjuntos. Los pesos 0/1 de la interpolación conservan los cortes fraccionarios. Para el contraste se forman ΔF_Y·G_Z,a y F_Y,o·ΔG_Z antes de acotar. El cambio máximo por sustituir las densidades por los polinomios es **≤1,394×10⁻¹⁸ E·τ** para el contraste en ambos paneles anchos. Este radio no acredita la cuadratura ni el lector físico.

## Diagnóstico firmado y coste

Se comparan cuadraturas continuas de órdenes 24 y 48 para τ=900…900,128 y el extremo de Abel. En los dos paneles anchos el diagnóstico de contraste de Abel suma ≈−5,79×10⁻¹⁴ E·τ. Reagrupar 96 términos en el polinomio escalado de Horner recupera el mismo diagnóstico: discrepancia observada por orientación y campo menor que 7×10⁻³⁰ E·τ. Esto comprueba la contracción a nodos dados, **no** acredita su error de cuadratura ni el extremo para todo el complemento. La cota física verificada es la tabla.

Mediana por nodo: 0,136–0,139 s en los paneles estrechos y 0,145–0,147 s en los anchos, frente a 0,48–0,50 s de la referencia directa. Cada panel ancho añade ~1,5 s de tabla de Weyl y ~3,6–3,7 s de prefijo antes de amortizar. El coste de cálculo es ~17–18 s por panel ancho antes de la verificación; no extrapolar sin ajustar el radio y el grado hacia p=0,01 o 0,05. La comparación directa usa cinco sitios por panel y cubre ambos pulsos, campos y signos.

## Pendiente

Los tramos cubren sólo 0,0004 en p. Falta el resto de [0,01;0,019988] y [0,020012;0,05], que concentra casi todo el mayorante exterior de la orientación de Φ adelantada. No se extrapola una cancelación local al resto. El cálculo a escala debe sumar los bloques firmados antes de tomar módulos, conservando sus radios y los dos cortes. Quedan por verificar la cuadratura firmada, el extremo tardío uniforme, el autoaporte con solape y los extremos espectrales. Sólo los dos tramos dominantes, a 0,0002 por panel, son unas 200 cartas (~una hora al ritmo local, sin resto ni verificación).

No se cambia el balance de B ni se añade cargo nuevo a la línea 3. Los modos, la fuerza heredada y futura, sus cruces y el error del lector se conservan separados. Igualdad en vacío indeterminada. Umbrales 2×10⁻⁸ en E y Q, 2×10⁻⁵ en centroide. M2, donantes, piloto y automatización en pausa.
