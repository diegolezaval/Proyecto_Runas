# Paso 3 de Reserva · dos cruces y un autoaporte del continuo

**La igualdad en vacío sigue pendiente.** El resultado importante para revisar es un subtotal firmado del momento, entre **−1,538238×10⁻⁶ y −1,538232×10⁻⁶ E·τ**. Está calculado para una ventana suave en 0,01 ≤ p ≤ 0,05 y sus cruces con lo que queda **dentro** de ese intervalo. Cambiar el recorte cambia el subtotal. Solo el balance completo tiene que ser independiente de esa elección.

El criterio de vacío impide confundir radiación que llegó tarde con energía extraída de la Reserva. Se comparan los pulsos sin donantes. Antes de avanzar se necesitan tres resultados, con toda su incertidumbre. Los límites son 2×10⁻⁸ en energía y carga y 2×10⁻⁵ en centroide. El centroide usa la energía de cada preparación. La prueba aprovecha los datos archivados y el lector congelado, sin nuevos pasos de evolución.

## 1. Lo que faltaba en bdce32ab

Para la pequeña ventana Y de la unión de masa se integraron los dos intervalos completos de exterior cercano, [0,01, 0,019988] y [0,020012, 0,05]. En 22 paneles y 12.116 evaluaciones exteriores se incluyeron las dos preparaciones, ambos campos, signos temporales y hojas espaciales y las dos orientaciones de cruce. Se calculó la cola desde τ=900 y se repitió desde τ=900,128. La columna de diferencias usa adelantada menos original.

| Cruce de Y | Contraste de momento desde 900 hasta infinito en E·τ | Límite absoluto para todo corte, incluso fraccionario |
|---|---:|---:|
| Los dos tramos vecinos originales | [−5,78642, −5,78638] × 10⁻¹⁴ | 4,207 × 10⁻¹² |
| Resto de esos dos intervalos | [2,67342, 2,67346] × 10⁻¹² | 6,756 × 10⁻⁹ |
| Conjunto, vecinos incluidos | [2,61555, 2,61560] × 10⁻¹² | 6,760 × 10⁻⁹ |

La resta de los dos cortes para el conjunto da [6,5281, 6,5353] × 10⁻¹⁴ E·τ. Al incluir también el solape y el propio de Y en la zona central, la cota uniforme queda en 6,769×10⁻⁹ E·τ. La estimación por módulos de esa ventana con todo el exterior sigue siendo demasiado ancha. Para la ventana con todas sus partidas da 4,483×10⁻⁶ E·τ al infinito y 5,173×10⁻⁵ E·τ uniforme. Ninguna de estas cotas constituye un cargo.

Encontré dos problemas en la justificación anterior. Faltaba un factor √2 en la conversión general de supremo a norma por arco. Además, el tercer modo se restituía en controles puntuales y se omitía en las caras enviadas al producto. El cambio de centro de esas caras en los controles es menor de 2,170×10⁻¹⁹. La nueva evaluación incorpora esas correcciones y combina R y L antes de acotarlos. Esto permite un límite más estrecho incluso tras restituir el factor. Véanse METODO.md y evidencia/CONTROLES.json.

## 2. Una prueba que incluye la coincidencia de frecuencias

En el mismo intervalo completo I se ensayó otra partición. Se llama A a la parte suave wX, Z al resto dentro de I y D al exterior. La máscara w se define en VALOR_PRINCIPAL.md. Se usa una regla de dos mallas para la parte de valor principal y una integral unidimensional para las frecuencias iguales. La suma temporal llega al infinito. Se probaron los dos extremos de un intervalo de 128 pasos por otra vía.

| Término de CONTINUO.json | Contraste de momento en E·τ, redondeado hacia fuera |
|---|---:|
| A consigo misma | [+1,15012, +1,15027] × 10⁻⁸ |
| A con Z | [−7,84601, −7,84598] × 10⁻⁷ |
| Z con A | [−7,65138, −7,65136] × 10⁻⁷ |
| **Subtotal interior** | **[−1,538238, −1,538232] × 10⁻⁶** |

Los dos cruces cambian el signo y dominan el resultado. El siguiente control debe incluir qué sucede al recomponer con el exterior, especialmente junto a p=0,01. En las 24 pruebas de armónicos se usaron secuencias conocidas antes y después del corte. En las pruebas con datos reales, la mayor diferencia observada en el momento entre restar los dos límites y sumar directamente los 128 pasos quedó por debajo de 8×10⁻²¹ E·τ por orientación y campo. Este control no sustituye el análisis del límite.

| Subtotal interior | Original | Adelantada | Diferencia |
|---|---:|---:|---:|
| E | [5,54349, 5,54351] × 10⁻¹² | [−1,19213, −1,19210] × 10⁻⁹ | [−1,19767, −1,19765] × 10⁻⁹ |
| Q | [−1,502, −1,343] × 10⁻¹⁷ | [−1,11213, −1,11097] × 10⁻⁹ | [−1,11213, −1,11097] × 10⁻⁹ |
| M en E·τ | [9,29563, 9,29577] × 10⁻⁸ | [−1,44528, −1,44527] × 10⁻⁶ | [−1,538238, −1,538232] × 10⁻⁶ |

Son contribuciones con interferencia. Una energía parcial negativa no se interpreta como la energía incidente completa. Los intervalos propuestos dependen de la continuación analítica y de los resguardos numéricos del adjunto. Requieren auditoría independiente. Para la ventana ancha se ensayaron dos cortes iniciales. La cota uniforme de la sección 1 pertenece a Y.

## 3. Qué falta para decidir

El saldo del continuo libre requiere el subtotal de la sección 2, ambos cruces de A con D y la forma de Z+D consigo misma. La sección 1 es un control de la región y **no se suma** a la segunda. El subtotal tampoco puede descontarse de la referencia de 6,53662266×10⁻⁶ ni del cálculo condicionado de 78836831 sin unificar la partición temporal y espectral. Los perfiles y las sustracciones de masa deben aparecer una sola vez. La cuenta de B ya corregida queda intacta.

El adjunto propone cómo tratar las dos esquinas sin una malla uniforme y cómo reducir el coste del núcleo en ESCALA.md. Después habrá que reunir la fuerza heredada y futura y sus interferencias, los modos y el error del lector. El nuevo cargo de la línea 3 sigue en cero. M2, donantes, piloto y automatización quedan en pausa.
