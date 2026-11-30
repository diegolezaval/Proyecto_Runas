# Contacto interno · E8 y caras desde j=100 validan hasta s=30,5

La marcha conjunta desde s=0 valida **30,5 de 40**, frente a 30,125. Las primeras 100 filas y sus detalles son idénticos al control. El mínimo de caras se adelanta a j=100; la forma nueva E8 se añade a la envolvente exterior desde j=221, conservando las anteriores. Cada candidato recalcula sus presupuestos con el selector normal.

| s | Núcleo | Banda [60,160) | Banda r≥160 | Resultado |
| --- | ---: | ---: | ---: | --- |
| 30,25 | 7,610122152e−5 | 8,766753392e−5 | 6,881920400e−5 | Pasa |
| 30,375 | 8,111849389e−5 | 9,262414127e−5 | 7,336427450e−5 | Pasa |
| 30,5 | 8,652706729e−5 | 9,794267840e−5 | 7,818684027e−5 | Pasa |
| 30,625 | 9,235785404e−5 | 1,036575103e−4 | 8,330375368e−5 | Sólo falla [60,160) |

El primer rechazo queda en **s=30,625**, con un exceso de **3,66 %** exclusivamente en la banda intermedia [60,160). La envolvente de r≥160 sigue por debajo del límite; sin la forma E8, su cota en esa fila sería 1,180023357e−4. El núcleo también sigue por debajo. Se archivaron 245 filas, incluidas 244 aceptadas. Dos clones limpios reproducen todos los datos byte por byte.

**Siguiente prueba.** Reproducir la banda intermedia en s=30,625 a iguales entrada y radios. Recuperar celda y forma activas y separar E3, X3 y E4 provisional del E4 comprometido. Medir el tamaño y la ventana del recorte necesario antes de ensayar una cota nueva. Mantener las soluciones del núcleo y r≥160; no aumentar radios para ocultar el rechazo.

No se mide transferencia útil ni se habilita el piloto. M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y los requisitos de cruce simultáneo atribuible por r60 más entrega útil quedan intactos.

[Protocolo](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
