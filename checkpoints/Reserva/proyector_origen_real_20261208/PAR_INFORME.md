# Reserva: par físico en dominio creciente

**El presupuesto incidente no se da por igualado.** Las dos preparaciones en el dominio creciente y el contraste físico R1024 terminaron en τ=900 con un trabajador. La lectura desde copia limpia dio exactamente el mismo JSON. La última muestra de los flujos entrantes con derivada centrada es τ=899,999; no se omitió la retoma completa a τ=900.

## Contraste medido

En r=60, el orden es E, Q, primer momento energético centrado en 63,209155810178025 y centroide propio:

- Original, dominio creciente: 0.338017, 0.1055575, -1.545738e-10, 63.20916.
- Adelantada, dominio creciente: 0.338017, 0.1055575, -1.898037e-08, 63.20916.

La diferencia adelantada−original en E, Q y centroide fue **3.487234e-10, 1.065012e-09, -5.56948e-08**. Al contrastar esa diferencia contra R1024, el cambio abierto−R1024 fue **-1.665335e-16, 0, 0**. El mayor defecto en la evolución de las proyecciones de estado frente a su registro fue 4,94×10⁻²¹ en Φ y 1,59×10⁻²⁴ en χ. Esto mide consistencia del registro, no la separación de la radiación física. El contraste mide el efecto de cambiar de caja y volver a leer las trayectorias hasta el corte; no es una cota de la cola. La mayor sensibilidad observada por trayectoria al usar las dos radios complejas del inverso numérico, en los cortes registrados, fue 9.25926e-14, 2.879641e-14, 6.536993e-13.

Cotejo de los dos registros R1024 con las huellas de la adquisición publicada, sin la fila de lanzamiento:
- Original: idéntica byte por byte.
- Adelantada: idéntica byte por byte.

## Tramos reservados

Estos tres bloques no fijaron una ley de decaimiento. Se informan por separado, en E, Q y primer momento firmado:

| τ | Original abierto | Adelantada abierta |
| --- | --- | --- |
| 600 a 700 | 4.824739e-17, 4.720013e-17, 2.815492e-14 | 2.786589e-13, 2.702904e-13, 1.63165e-10 |
| 700 a 800 | 3.142757e-17, 2.858452e-17, 2.146953e-14 | 1.36844e-13, 1.329148e-13, 9.225688e-11 |
| 800 a 899.999 | 1.977698e-17, 1.580048e-17, 1.549135e-14 | 3.307234e-14, 3.191124e-14, 2.591563e-11 |

Lo observado no demuestra que la cola posterior a τ=900 sea sumable con el peso del primer momento. El dominio creciente elimina la pared hasta τ=900 para la dependencia del stencil y conserva la fuerza proyectada, pero eso no acota las componentes propagantes cerca de los bordes espectrales, la fuerza exterior futura en Φ y χ, ni la interferencia de éstas con la traza ya presente. Tampoco la coincidencia entre las dos radios complejas cuantifica por sí sola el sesgo del lector en una trayectoria física.

**Margen bruto para todos los errores y restos no certificados**, después de descontar sólo la diferencia medida al corte: 1.965128e-08, 1.893499e-08, 1.994431e-05 en E, Q y centroide. Reservar además el contraste abierto/R1024 y dos veces la sensibilidad numérica por trayectoria dejaría 1.965109e-08, 1.893493e-08, 1.99443e-05; esto es una cuenta conservadora sobre observaciones empíricas, no una incertidumbre total. Los márgenes son algebraicos; un valor negativo no se convierte en prueba de desacuerdo sin una cota de la contribución que falta.

## Coste y continuidad

Cuatro trayectorias, 4.368.000 pasos en serie, 1433.98 s de cálculo y conservación de retomas; lectura 73.24 s; relectura desde copia limpia 74.39 s. Los datos crudos se conservaron localmente y se publican sus huellas. El próximo dato decisivo es una cota de la traza incidente, propagante y forzada, posterior a τ=900 y de su primer momento ponderado, que incluya los cruces y el error de atribución. Para cada rama, con E y C del prefijo, el cambio de centroide se calcula como (δM−(C−c)δE)/(E+δE), usando su propia energía. Si se asignara todo el margen restante de centroide a la cola, la escala equivalente sería 6.741514e-06 E·τ para el error combinado de primer momento. No es una medida de la cola, y compartir ese presupuesto con errores de lectura reduce el objetivo disponible. No se abrió la comprobación sobre las donantes ni la retención, descarga, captura, recarga o piloto.
