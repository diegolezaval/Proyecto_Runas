# Contacto interno · marcha con los dos ajustes de s = 31,5

La marcha desde cero con el selector normal acredita **31,5 de 40**. En s = 31,5 pasan las cinco bandas. El primer rechazo ocurre en **s = 31,625**: núcleo: 1,040289225e-04 frente a 1,000000000e-04; banda [60,160): 1,052278080e-04 frente a 1,000000000e-04; exterior r≥160: 1,016230790e-04 frente a 1,000000000e-04.

| s | Núcleo efectivo | [60,160) efectiva | Exterior efectivo | Resultado |
| ---: | ---: | ---: | ---: | --- |
| 31,125 | 8,422671856e-05 | 9,961033543e-05 | 7,947714765e-05 | Pasa |
| 31,25 | 8,874243634e-05 | 9,961033543e-05 | 8,453606108e-05 | Pasa |
| 31,375 | 9,353416023e-05 | 9,938527827e-05 | 8,990259158e-05 | Pasa |
| 31,5 | 9,862225234e-05 | 9,880908118e-05 | 9,559580584e-05 | Pasa |
| 31,625 | 1,040289225e-04 | 1,052278080e-04 | 1,016230790e-04 | Falla: núcleo y banda [60,160) y exterior r≥160 |

En la fila rechazada se registraron estos puntos, entradas y radios del selector, sin extrapolar ninguna banda. La prueba mantiene su escalera original:

| Banda | Punto | Entrada | Radio |
| --- | ---: | ---: | ---: |
| núcleo | 1,040289225e-04 | 9,862225234e-05 | 1,000000000e-04 |
| banda de transición | 3,869366878e-05 | 3,599377618e-05 | 5,000000000e-05 |
| banda [40,60) | 3,356277123e-07 | 3,084773529e-07 | 5,000000000e-07 |
| banda [60,160) | 1,052278080e-04 | 9,880908118e-05 | 1,000000000e-04 |
| exterior r≥160 | 1,016230790e-04 | 9,559580584e-05 | 1,000000000e-04 |

Se preservan **209 filas iniciales**, detalles y registros auxiliares exactamente. Se adelanta a j = 209 el dual del resto del transporte de caras 0,25/0,25, sin cambiar Sx ni el resto global. A partir de j = 251, la conversión de la banda media incluye E3² + 1024·E2² con collar de 80 celdas, tomando el mínimo por celda con las formas anteriores, incluidas E3² + 8·E2² desde j = 249 y E3² + 256·E2² desde j = 250. Entre j = 209 y j = 214 los nuevos certificados sólo cambian las emisiones del transporte; la forma de caras no empieza a afectar las cotas hasta j = 215. No cambia W. Se verifican el margen positivo de la factorización, la selección normal de radios y la unión exacta entre cada fila y su sucesora.

**Siguiente comprobación del mismo contacto:** reproducir el rechazo en núcleo y banda [60,160) y exterior r≥160 con igual entrada y radios. Identificar las formas y celdas activas y cribar un cambio que cierre todas las bandas que fallan, preservando las que pasan. Mantener M2, W, Jacobiano, tolerancias, fuerza y corona. Este resultado no acredita transferencia útil ni autoriza piloto sin cruce atribuible por r60 y entrega útil.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python marchar.py
cat resultado.json.gz.parte* | gzip -dc | cmp - resultado.json
```

Dos clones limpios reprodujeron los datos byte por byte. [Recibo](RECUPERACION.json).
