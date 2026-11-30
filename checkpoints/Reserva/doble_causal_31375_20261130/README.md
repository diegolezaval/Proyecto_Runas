# Contacto interno · marcha con los dos ajustes de s = 31,375

La marcha desde cero con el selector normal acredita **31,375 de 40**. En s = 31,375 pasan las cinco bandas. El primer rechazo ocurre en **s = 31,5**: núcleo: 1,035080224e-04 frente a 1,000000000e-04; banda [60,160): 1,023351663e-04 frente a 1,000000000e-04.

| s | Núcleo efectivo | [60,160) efectiva | Exterior efectivo | Resultado |
| ---: | ---: | ---: | ---: | --- |
| 31,125 | 8,829433212e-05 | 9,961040785e-05 | 7,947714765e-05 | Pasa |
| 31,25 | 9,306895471e-05 | 9,961040785e-05 | 8,453606108e-05 | Pasa |
| 31,375 | 9,813303019e-05 | 9,938536348e-05 | 8,990259159e-05 | Pasa |
| 31,5 | 1,035080224e-04 | 1,023351663e-04 | 9,559580584e-05 | Falla: núcleo y banda [60,160) |

En la fila rechazada se registraron estos puntos, entradas y radios del selector, sin extrapolar ninguna banda. Para [40,60), el selector pasa de 3e−7 a 5e−7 dentro de su escalera original; el punto queda dentro del radio:

| Banda | Punto | Entrada | Radio |
| --- | ---: | ---: | ---: |
| núcleo | 1,035080224e-04 | 9,813303019e-05 | 1,000000000e-04 |
| banda de transición | 3,624757139e-05 | 3,369780519e-05 | 5,000000000e-05 |
| banda [40,60) | 3,085877026e-07 | 2,835531457e-07 | 5,000000000e-07 |
| banda [60,160) | 1,023351663e-04 | 9,618453725e-05 | 1,000000000e-04 |
| exterior r≥160 | 9,559580584e-05 | 8,990259159e-05 | 1,000000000e-04 |

Se preservan **229 filas iniciales**, detalles y registros auxiliares exactamente. Se adelanta a j = 229 el dual del resto del transporte de caras 0,25/0,25, sin cambiar Sx ni el resto global. A partir de j = 250, la conversión de la banda media incluye E3² + 256·E2² con collar de 80 celdas, tomando el mínimo por celda con las formas anteriores, incluida E3² + 8·E2² desde j = 249. No cambia W. Se verifican el margen positivo de la factorización, la selección normal de radios y la unión exacta entre cada fila y su sucesora.

**Siguiente comprobación del mismo contacto:** reproducir el rechazo en núcleo y banda [60,160) con igual entrada y radios. Identificar las formas y celdas activas y cribar un cambio que cierre todas las bandas que fallan, preservando las que pasan. Mantener M2, W, Jacobiano, tolerancias, fuerza y corona. Este resultado no acredita transferencia útil ni autoriza piloto sin cruce atribuible por r60 y entrega útil.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python marchar.py
cat resultado.json.gz.parte* | gzip -dc | cmp - resultado.json
```

Dos clones limpios reprodujeron los datos byte por byte. [Recibo](RECUPERACION.json).
