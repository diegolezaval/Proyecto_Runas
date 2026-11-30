# Contacto interno · marcha con los dos ajustes de s = 31,25

La marcha desde cero con el selector normal acredita **31,25 de 40**. En s = 31,25 pasan las cinco bandas. El primer rechazo ocurre en **s = 31,375**: núcleo: 1,040464738e-04 frente a 1,000000000e-04; banda [60,160): 1,056485441e-04 frente a 1,000000000e-04.

| s | Núcleo efectivo | [60,160) efectiva | Exterior efectivo | Resultado |
| ---: | ---: | ---: | ---: | --- |
| 31,125 | 9,333170477e-05 | 9,961042661e-05 | 7,947714765e-05 | Pasa |
| 31,25 | 9,853448695e-05 | 9,961042661e-05 | 8,453606108e-05 | Pasa |
| 31,375 | 1,040464738e-04 | 1,056485441e-04 | 8,990259159e-05 | Falla: núcleo y banda [60,160) |

Se preservan **237 filas iniciales**, detalles y registros auxiliares exactamente. Se adelanta a j = 237 el dual del resto del transporte de caras 0,25/0,25, sin cambiar Sx ni el resto global. A partir de j = 249, la conversión de la banda media incluye E3² + 8·E2² con collar de 80 celdas, tomando el mínimo por celda con las formas anteriores. No cambia W. Se verifican el margen positivo de la factorización, la selección normal de radios y la unión exacta entre cada fila y su sucesora.

**Siguiente comprobación del mismo contacto:** reproducir el rechazo en núcleo y banda [60,160) con igual entrada y radios. Identificar las formas y celdas activas y cribar un cambio que cierre todas las bandas que fallan, preservando las que pasan. Mantener M2, W, Jacobiano, tolerancias, fuerza y corona. Este resultado no acredita transferencia útil ni autoriza piloto sin cruce atribuible por r60 y entrega útil.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python marchar.py
cat resultado.json.gz.parte* | gzip -dc | cmp - resultado.json
```

Dos clones limpios reprodujeron los datos byte por byte. [Recibo](RECUPERACION.json).
