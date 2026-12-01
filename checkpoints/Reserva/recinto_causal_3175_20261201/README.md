# Contacto interno · marcha causal con recinto de Sx y banda media

Dos clones limpios repitieron desde s=0 el mismo cálculo y produjeron JSON idéntico. Se conservan exactamente las primeras 253 filas, sus detalles y la serie E8 del control. **Tramo causal acreditado: 31.750 de 40.** En s=31,75 el candidato pasa. Primer rechazo en **s=31.875**, bandas: núcleo, exterior ≥160.

## Implementación

Se conserva una historia alternativa para el transporte de caras. A partir de j=190, la fuente Sx se calcula con el recinto que produce el refinador original en su primera pasada para ese paso, incluyendo la entrada. Se propaga exclusivamente después de la aceptación de la fila. Desde j=215, una recurrencia paralela de D, Q y fase conserva las menores cotas a lo largo de cada fila aceptada; hasta j=252 no interviene en el selector. Desde j=253, esa segunda pasada puede ofrecer la menor cota de caras y su presupuesto acumulado, sin realimentar la entrada de su propia emisión. Las filas rechazadas no se guardan en ninguna historia. Esta marcha **no** instala el certificado adicional FB–Sx de soporte, porque el ensayo fijo de Sx sola con 64 emisiones lo justificaba.

Para [60,160) se transportan desde cero dos energías localizadas, con mesetas [90,94] y [85,99]. El objetivo dual de realimentación se activa desde j=222; el selector recién puede considerar la nueva envolvente de la banda media desde j=253. Los multiplicadores propuestos se verifican por separado; si el candidato no mejora se conserva la cota anterior. Las formas de conversión ya se validaron mediante LDL y LU. Se aplica el selector normal, nunca se fija un radio archivado para forzar aceptación.

| Banda | Entrada en s=31,75 | Punto candidato | Radio | Estado de la comparación |
|:---|---:|---:|---:|:---:|
| núcleo | 9.790117913e-05 | 9.895205896e-05 | 1.000000000e-04 | Pasa |
| [10,40) | 3.828189784e-05 | 4.112854453e-05 | 5.000000000e-05 | Pasa |
| [40,60) | 3.354360918e-07 | 3.648765988e-07 | 5.000000000e-07 | Pasa |
| [60,160) | 9.858222783e-05 | 8.258957909e-05 | 1.000000000e-04 | Pasa |
| exterior ≥160 | 8.970884804e-05 | 9.634617985e-05 | 1.000000000e-04 | Pasa |

Se mantienen integrador M2, W, tolerancias, Jacobiano físico, fuerza prescrita, corona, Θ, M3, main, radios disponibles y selector. El piloto exige cruce atribuible simultáneo de E y Q por r60 más entrega útil.

**Siguiente comprobación.** Auditar primero el rechazo en s=31.875 usando el mismo puente y presupuesto previo. Aislar las bandas que quedan fuera (núcleo, exterior ≥160), sin reinstalar nada sobre las que ya pasan.

## Reproducción y recuperación

- Ejecutar `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/recinto_causal_3175_20261201/marchar.py`.
- Para recuperar el JSON completo sin repetir el cálculo: `python -B checkpoints/Reserva/recinto_causal_3175_20261201/recuperar.py`. Las partes de delta se concatenan en orden; el programa aplica el delta sin pérdida al resultado anterior con su SHA-256 verificado.
- SHA-256 exacto del JSON completo: `130ea57505ff99244ac924cb02433694e8b91158bdfbe8d1141515b391dfe04c`.
