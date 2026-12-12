# Reserva · autoaporte de la banda propagante superior en r=60

> **Resultado histórico.** El lector de estos recintos usó un desfase de un índice en los radios de proyección. No volver a cargar estas partidas: el [balance corregido](../balance_B_corregido_20261212/INFORME.md) las sustituye.

**Pasa la cota del autoaporte de la banda**, no la igualdad del presupuesto incidente. Se usa el dominio abierto en \(2,5\times10^{-5}\le k\le5\times10^{-5}\), con las retomas de \(\tau=600\) y el prefijo causal desde cada lanzamiento. No se ejecutaron evoluciones M2 ni lineales en el tiempo.

## Recintos y momento
Los 512 subintervalos pasan los cuatro criterios para los dos pulsos, Φ y χ, y los dos signos de frecuencia (4096 recintos de cuatro magnitudes). Los máximos globales, redondeados hacia arriba, son:

| Cantidad | Cota | Criterio suficiente |
| --- | ---: | ---: |
| \(|X|\) | 3,909×10⁻⁸ | 10⁻⁵ |
| \(|DX|\) | 2,348×10⁻⁷ | 10⁻³ |
| \(|d|\) | 7,138×10⁻¹³ | 10⁻⁹ |
| \(|Dd|\) | 7,679×10⁻¹² | 10⁻⁷ |

Se usa de todos modos la integración de las cotas locales tras el corte cúbico suave definido en el adjunto. Para el producto de la banda localizada **consigo misma**, los límites superiores son:

| Pulso | Energía | Carga | Primer momento energético centrado (E·τ) |
| --- | ---: | ---: | ---: |
| Original | 1,484×10⁻²³ | 7,588×10⁻²⁷ | 5,840×10⁻¹⁵ |
| Adelantado | 1,045×10⁻²³ | 5,592×10⁻²⁷ | 5,590×10⁻¹⁵ |
| **Suma** | **2,529×10⁻²³** | **1,318×10⁻²⁶** | **1,143×10⁻¹⁴** |

El momento se centra en \(63,209155810178025\), con el reloj propio de cada lanzamiento. Se acota por valor absoluto ponderado e incluye el efecto de ambos cortes temporales y las fracciones de celda. No es un ajuste a los tres bloques reservados. El empalme de la adelantada entra una vez en el prefijo; la línea 3 se retira de posición y velocidad en la retoma, antes de la lectura, sin volver a retirar el pasado.

## Control y alcance
Las 12 huellas internas del adjunto se verificaron. El contraste FV independiente reproduce sus cinco puntos a dos radios, y el ejemplo de integración local se reproduce numéricamente. Se usan los 512 recintos abiertos publicados de \(m,Dm\), no una estimación por la diferencia entre dos cajas. Los recintos del salto calculados aquí intersecan las 128 componentes de control de ambos extremos. Las cotas, la parte analítica del resolvente, las dos prolongaciones, las dos caras y sus derivadas están separadas en la [prueba](PRUEBA.md).

La tabla [RECINTOS.tsv.gz](RECINTOS.tsv.gz) da las cotas por celda, pulso, campo y signo; la reproducción genera además los rectángulos complejos con signo de todo el intervalo. [MOMENTO.json](MOMENTO.json) conserva los valores no redondeados de la tabla y [CONTROLES.json](CONTROLES.json) los cotejos. El [recibo](RECIBO.json) identifica la copia limpia, las entradas y las huellas.

Este autoaporte no cierra el resto de la banda ni sus cruces, incluidos los dos productos del corte con su complemento. Tampoco incluye fuerza futura, sus interferencias ni error de atribución del lector. No se asigna ese margen a otra partida, ni se vuelve a cobrar el cruce terminal ya contado; **cargo nuevo de la línea 3 = 0**. No se decide todavía la igualdad ni se abre la comprobación en donantes. Donantes, piloto, automatización y nuevas evoluciones M2 permanecen en pausa.
