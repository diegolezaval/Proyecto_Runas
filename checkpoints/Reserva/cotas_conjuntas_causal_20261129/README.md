# Contacto interno · marcha conjunta hasta 29,5 de 40

La marcha desde cero con las dos cotas nuevas acredita **29,5 de 40**, frente a 29,125 del control, que se reproduce en sus 234 filas incluso en el primer rechazo. Se mantienen exactamente las primeras 202 filas antes de activar los mínimos. Con ambas cotas se aceptan tres intervalos adicionales: s=29,25, 29,375 y 29,5. No se ha ejecutado un piloto ni acreditado transferencia útil.

| Prueba | última fila acreditada | cota núcleo en s=29,25 | cota exterior en s=29,25 |
| --- | ---: | ---: | ---: |
| Marcha original reproducida | 29,125 | 1,052023162e−4 | 1,051714872e−4 |
| Cribado con entrada e historia original | No es una marcha | 7,914694115e−5 | 9,012294908e−5 |
| Variante causal con radios archivados (hasta 29,25) | 29,25 | 7,461875774e−5 | 8,295828712e−5 |
| Variante causal con selector ordinario | **29,5** | 7,440228689e−5 | 8,295724854e−5 |

La variante conserva los radios archivados en el contraste fijo, pero propaga su propia historia, por lo que la entrada de la última fila ya no es la del control. En la variante adaptativa y en la fija se comparan las cinco cotas del candidato, no sólo las dos intervenidas. Las fuentes estrechadas se incorporan al historial únicamente si se acepta la fila; el archivo conserva también el primer rechazo para que se pueda auditar.

## Primer rechazo nuevo: s=29,625

| Banda radial | cota de salida | radio de prueba |
| --- | ---: | ---: |
| [0,10) | 8,938178628e−5 | 1e−4 |
| [10,40) | 2,127046512e−5 | 3e−5 |
| [40,60) | 1,033598434e−7 | 1,5e−7 |
| [60,160) | 9,556122131e−5 | 1e−4 |
| ≥160 | **1,000332157e−4** | 1e−4 |

Sólo falla el exterior, por 3,321568244e−8 (0,0332 % por encima del límite). En esa fila las energías E4, E6 y E7 valen 0,07309886390, 0,01344600149 y 0,01438632969. El primer pase propuso E6/E7 de 0,01490445303 y 0,01602151181; alimentan las restricciones de masa del segundo pase con la misma historia entrante. La componente de caras del núcleo baja de 2,169810561e−5 a 1,502995347e−5 al tomar el mínimo con la energía localizada. La cota anterior sigue disponible.

**Relevo.** Reconciliar la forma exterior activa, el radio del máximo y el margen sobre todo r≥160 a la misma entrada e historial. En s=29,625 el dual exterior emplea coordenadas, no la propuesta LP (ésta sólo se verifica en j=202 y j=233). Cribar primero una propuesta LP en esa fila, verificándola de forma independiente, y medir si el ahorro directo en E4/E6/E7, con el historial fijo, alcanza el margen. Si no, contrastar una ventana breve y justificada; no buscar una forma o ajuste nuevo del núcleo cuando ese bloque ya cierra. Exigir controles antes de extender causalmente. Mantener M2, W, tolerancias, respaldo, corona y puerta de piloto: cruce atribuible de energía y carga por r60 y entrega útil.

[Protocolo](PROTOCOLO.md) · [Recibo](RECUPERACION.json). Reproducir desde la raíz con `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/cotas_conjuntas_causal_20261129/marchar_conjunta.py`, o concatenar las partes de gzip y cotejar la suma del recibo.
