# Radio integrado de la realimentación exterior

La garantía de error puntual en las cinco bandas de la donante cargada pasa de **s=23 a s=23,125 de 40**. El primer rechazo, **s=23,25**, queda limitado solo por **60≤r<160**. Se conservan el integrador M2, las tolerancias, el jacobiano físico de traza/carga, los cortes independientes de corona y la decisión de no ejecutar el piloto.

| Comparación | s | Cota 60–160 | Cota ≥160 | Resultado |
|---|---:|---:|---:|---|
| Control publicado | 23,125 | 1,086425e−4 | 1,070182e−4 | No acredita |
| Solo la fila fija | 23,125 | 1,086425e−4 | 1,043897e−4 | No acredita |
| Marcha causal | 23,125 | 9,89220e−5 | 6,06964e−5 | Sí acredita |
| Marcha causal | 23,25 | 1,101082e−4 | 6,59510e−5 | No acredita |

Valores redondeados hacia arriba. El contraste fijo mantiene entrada y radios; reactivar las últimas cuatro unidades cambia después las cajas solo mediante el selector publicado. Con el radio integrado activo desde la fila que termina en **19,25**, las filas anteriores son idénticas al control, y cada paso nuevo se acepta por las cinco envolventes. El resultado no mide transferencia ni el error físico observado.

## Método y diagnóstico

Se toma el promedio ponderado de los radios en W, W+B/2 y W+B con 1/6, 4/6 y 1/6. El polinomio de radio en el parámetro del segmento tiene grado a lo sumo 2, por lo que esa regla integra exactamente el mayorante antes del redondeo. Se aplica holgura relativa de 2e−12, se conserva el menor con el radio anterior y no se cambia la parte firmada del operador. Para r<40 se mantienen los mismos radios celulares en la cota. El control de 10 240 celdas fabrica perturbaciones firmadas dentro de la caja y coteja Simpson con Gauss de dos puntos. No se introducen ahorros a mano en historias previas.

Con las cajas antiguas de las últimas 32 emisiones, el nuevo techo celular es inferior a la realimentación aplicada en las 32 para r≥160 y en **ninguna** para 60–160. En la fila fija, el techo integrado en 60–160 es 0,01558028, por encima de 0,01016287 aplicado: la alternativa celular no es la rama que limita allí. Convolucionar las diferencias afina la elección de ventana usando X y E, pero solo la marcha causal cambia la garantía. Los dos ensayos y sus filas se reproducen desde un segundo clon limpio.

**Siguiente prueba del mismo contacto.** Recuperar los términos activos en 60–160 a s=23,25 y distinguir el mínimo global, el término por máscara/banda y el techo celular. Contrastar a igual entrada y radios si integrar el radio del resto exterior también antes de construir el término por banda modifica la rama que gana, sin alterar el jacobiano físico de traza/carga. Rastrear el multiplicador de la cota celular antes de afinar normas: una ganancia puntual mejor no reduce la cota basada solo en la caja. Mantener el cruce atribuible en r60 y la entrega útil como condiciones del piloto.

[Protocolo](PROTOCOLO.md) · [Resultados por fila](resultado.json) · [Recibo](RECUPERACION.json)

Reproducción: `OPENBLAS_NUM_THREADS=1 python3 medir_integral.py`.
