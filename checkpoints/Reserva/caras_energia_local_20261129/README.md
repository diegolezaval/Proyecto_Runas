# Contacto interno · el intervalo 29,25 cierra a historia fija

La nueva energía de trabajo para las caras, junto con el candidato exterior ya reservado, deja las dos zonas bajo **1e−4** en la primera fila rechazada. Se reproducen la entrada, los radios de prueba y las 234 filas de la marcha de control, incluida la fila rechazada. **No se ha instalado la variante ni revalidado una marcha causal: el tramo acreditado permanece en 29,125 de 40.**

## Cota de caras con W sin cambios

El conmutador del núcleo tiene columnas en [11,9875; 38,0125]. La alternativa conserva peso uno exactamente sobre ese soporte y utiliza colas exponenciales. Deja el conmutador y su coeficiente γ intactos, pero propaga una energía menos afectada por lo que ocurre fuera. Para el perfil elegido, la tasa de crecimiento por caras discretas es 0,3071435467, igual a la anterior salvo por el margen explícito de redondeo. A final de tramo, la energía del perfil es 1,59291757e−4; domina el desplazamiento Sx (1,1761756e−4) y después el resto (4,0680907e−5). En la fuerza prescrita, la fracción cuadrática fuera de la meseta promedia 96,71 % al ponderar cada fila por su aporte a la energía final; esa fuente en conjunto aporta menos del 1 % de la energía localizada acumulada.

| Decaimiento izquierda / derecha | cota núcleo, últimas 32 filas | reduce el trabajo de caras sumado (32) |
| --- | ---: | ---: |
| Sin ajuste | 1,052023162e−4 | 0 % |
| 0,50 / 0,50 | **7,914694115e−5** | 33,78 % |
| 0,35 / 0,50 | 1,052023162e−4 | 0 % |
| 0,65 / 0,50 | 1,052023162e−4 | 0 % |
| 0,80 / 0,50 | 1,052023162e−4 | 0 % |
| 0,50 / 0,35 | 9,667028404e−5 | 11,01 % |
| 0,50 / 0,65 | 8,450092036e−5 | 26,81 % |

El perfil 0,50 / 0,50 deja la cota de caras de la última fila en 1,318658834e−5. Aplicarlo a las 55 y 96 filas baja el núcleo a 7,556526779e−5 y 7,457568740e−5, respectivamente. La ventana de 32 ya basta y el exterior reservado sigue en 9,012294908e−5, con todas sus celdas bajo el límite. Se mantienen las cotas originales como mínimos; no se altera ninguna de las otras tres bandas.

**Control de regresión.** El contraste regional anterior se recalculó con la W efectiva de la marcha al formar sus matrices proyectadas, en lugar de la ventana cargada al importar. El resultado negativo se mantiene: ninguna de las 96 filas mejora el Sx ya aplicado; el menor cociente corregido es 1,05230723. La prueba exterior anterior no usa esa proyección y no se ve afectada.

**Siguiente prueba.** Verificar primero ambos mínimos a entrada y radios fijos. Para una marcha causal desde cero, propagar ambos presupuestos a partir del origen con saltos y tasas propios; aplicar los nuevos mínimos a partir de las últimas 32 filas del control, no volver a usar las emisiones archivadas como si representaran una trayectoria nueva. El dual exterior debe tomar E6/E7 de una primera cota válida del mismo candidato y la misma historia entrante antes de volver a acotar la realimentación. La energía de caras localizada debe llegar al refinamiento final del núcleo como mínimo con γ·E1, conservando los otros términos. Registrar los controles completos, los cambios del selector y el primer rechazo posterior. No se habilita piloto ni se acredita transferencia útil.

[Protocolo](PROTOCOLO.md) · [Recibo](RECUPERACION.json). Desde la raíz: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/caras_energia_local_20261129/cribar_caras.py`. Sin repetir: concatenar `resultado.json.gz.parte*` en orden, descomprimir y cotejar SHA-256.
