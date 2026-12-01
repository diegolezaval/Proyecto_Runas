# Contacto interno · marcha causal del transporte asimétrico

La marcha completa desde cero con selector habitual deja un tramo acreditado de **s = 31.625 de 40**. El objetivo s = 31,625 se acredita. La frontera se desplaza hasta el nuevo primer rechazo. Dos clones limpios reprodujeron toda la salida byte por byte.

Se preservan las **215 primeras filas**, sus detalles y la serie E8 bit a bit frente al control. El transporte 0,25/0,305 usa exactamente la tasa y el soporte Sx verificados. Su energía se propaga desde j=0; los pasos rechazados no se confirman y el perfil sólo puede reducir el mayorante de caras desde j=215. En el transporte nuevo se calcula el dual de FB con pesos vigentes en cada fila; el dual simétrico por dominación entra en j=185 y el Gram de Sx en j=157. Desde j=252, y sólo si la marcha llega allí, se añaden al mínimo espacial las formas del collar 80 con multiplicador 16384 y E7 pura. No se copia una emisión de los archivos para mejorar el candidato.

## Comparación en s = 31.625

| Banda | Entrada | Cota puntual | Límite | ¿Pasa? |
|---|---:|---:|---:|:---:|
| Núcleo | 9.285022114e-05 | 9.790117913e-05 | 1.000000000e-04 | Sí |
| Transición | 3.562045895e-05 | 3.828189784e-05 | 5.000000000e-05 | Sí |
| Franja interior | 3.083038453e-07 | 3.354360918e-07 | 5.000000000e-07 | Sí |
| [60,160) | 9.880883204e-05 | 9.858222783e-05 | 1.000000000e-04 | Sí |
| r≥160 | 9.559580582e-05 | 8.970884804e-05 | 1.000000000e-04 | Sí |

Rechazo s = 31.75: núcleo: 1.032722998e-04 frente a 1.000000000e-04; [60,160): 1.050879034e-04 frente a 1.000000000e-04.

No se cambian M2, W física, tolerancias, Jacobiano, fuerza prescrita, corona, Θ, M3, main ni el selector. El tramo acreditado es un resultado del control numérico, no una medición de entrega. No se autoriza el piloto sin cruce atribuible de E y Q por r60 y entrega útil.

**Siguiente comprobación del mismo contacto.** Reconstruir el rechazo en s=31.75 a iguales tolerancias, radio e historia. Aislar las bandas que fallan (núcleo: 1.032722998e-04 frente a 1.000000000e-04; [60,160): 1.050879034e-04 frente a 1.000000000e-04) y comprobar el mayorante dominante antes de cambiar nada más.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/caras_causal_31625_20261201/marchar.py`

SHA-256 del JSON: `1f2d274f3052b58cf11c45d90621583c3c05f6169542b2d9161d946bbc900a85`. Concatenar las partes en orden y descomprimir con gzip.
