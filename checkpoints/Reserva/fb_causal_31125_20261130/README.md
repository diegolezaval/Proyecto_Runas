# Contacto interno · dual de caras en marcha causal

La marcha con el selector normal valida **31,125 de 40**. En s = 31,125, pasan las cinco bandas; la cota puntual del núcleo es 9,631677267e-05. Primer rechazo en **s = 31,25**: núcleo 1,018716148e-04 frente a 1,000000000e-04; banda [60,160) 1,058034105e-04 frente a 1,000000000e-04.

Las 241 filas iniciales, sus detalles y los tres registros de energías auxiliares son exactamente iguales al control. Desde j = 241 el transporte de caras 0,25/0,25 toma el mínimo entre su cota anterior del resto y un dual verificado con las cinco mismas restricciones de volumen y los mismos límites celulares. Se utiliza el certificado con comprobación algebraica del residuo, no el valor primal de HiGHS. Sx se mantiene sin cambio de método. Cada propuesta se resuelve con sus cotas actuales, y la convolución desde el origen confirma sólo emisiones de filas aceptadas. En esa primera fila, con los mismos radios del control, el dual coincide con el cribado a historia fija.

| s | Núcleo efectivo | [60,160) efectivo | Exterior efectivo | Estado |
| --- | ---: | ---: | ---: | --- |
| 30,875 | 8,608702092e-05 | 8,847815176e-05 | 9,714873845e-05 | Pasa |
| 31,0 | 9,106353093e-05 | 9,384825114e-05 | 9,714873845e-05 | Pasa |
| 31,125 | 9,631677267e-05 | 9,961042879e-05 | 7,947714765e-05 | Pasa |
| 31,25 | 1,018716148e-04 | 1,058034105e-04 | 8,453606108e-05 | Falla: núcleo y banda [60,160) |

**Siguiente comprobación del mismo contacto:** reproducir el rechazo de núcleo y banda [60,160) a iguales entrada y radios, determinar la celda y el mayorante que lo controlan y medir un recorte certificable antes de instalar otro cambio. Conservar M2, W, Jacobiano, tolerancias, forzamiento y las garantías ya acreditadas. Este resultado no certifica transferencia útil ni autoriza el piloto sin cruce atribuible por r60 y entrega útil.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python marchar.py
cat resultado.json.gz.parte* | gzip -dc | cmp - resultado.json
```

Dos clones limpios produjeron resultados idénticos byte a byte. [Recibo](RECUPERACION.json).
