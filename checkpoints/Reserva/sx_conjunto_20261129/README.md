# Sx conjunto y ventanas alternativas de prueba

**La frontera pasa de s=24,875 a s=25,25 de 40**, tres intervalos de 0,125. Ambas ventanas acreditan el mismo prefijo. En s=25,375 sólo supera el umbral la banda r≥160.

## Sx con la ventana original

Se repitieron las 200 filas hasta el primer rechazo de s=25, con el mismo prefijo de 24,875 y las trazas archivadas de la variante exterior. Para Sx se usaron las cajas celulares originales y simultáneamente las cinco normas X de la candidata previa. El programa de masas no negativas recorta cada variable por el techo celular de salida y comprueba la desigualdad dual en cada celda antes de aceptar un mayorante. Para las dos observaciones relevantes se toma el mínimo con los techos publicados y el valor que realmente intervino en la comparación. No se toca el operador auxiliar S ni ningún término físico de M2.

El ahorro relativo de Sx en las últimas 32 emisiones fue sólo **3,10e−11**, del orden de diferencias de redondeo y márgenes entre implementaciones, frente al 17,19 % del diagnóstico previo. Aun transportando todo el ahorro de las 63 emisiones observadas, la primera celda queda en 1,07563545e−4. El recorte congelado no cambia la decisión en ninguna de las cinco bandas y no justificó instalar el ajuste. Esto descarta el contraste de cinco X y la misma caja, no toda posible cota de Sx.

## Contraste de ventanas

Al fallar Sx, se probaron el perfil rampa 0,20 y su mezcla 70/30 con la ventana original, sin mover las filas ni columnas activas de [T,W]. Se reconstruyeron W, su diagonal, el conmutador y la certificación FV de las caras de cada caso. Antes de construir cada modelo se instalaron estos objetos, de modo que se rehacen desde cero las proyecciones que usan W, los presupuestos D/Q/fase, las cajas, las fuentes acotadas y la elección de radios. La marcha física de referencia, el operador M2, las simetrías, la malla, el cálculo exterior y el soporte de corona no se alteran. No se trasladaron cotas de una W a otra.

| Ventana de la prueba | γ para caras | Curvatura máxima | Núcleo en s=25 | Núcleo en s=25,375 |
|---|---:|---:|---:|---:|
| Original | 0,11464170 | 0,00996902 | 1,075635e−4 | Sin acreditar en s=25 |
| Mezcla 70/30 | 0,10132134 | 0,01522614 | 7,225407e−5 | 9,242857e−5 |
| Rampa 0,20 | 0,09565943 | 0,01747968 | 6,032843e−5 | 7,709925e−5 |

Ambas ventanas nuevas cierran las cinco bandas hasta s=25,25. La primera fila no acreditada es s=25,375; la cota exterior es 1,067182095e−4 en ambas (la diferencia es menor que 5e−14). Se toma como referencia la **rampa 0,20**, por dar más margen al núcleo tras recalcular toda su historia sin penalizar materialmente las otras bandas. La mezcla queda como control, no como resultado físico independiente. Estas cotas no miden transferencia ni habilitan el piloto.

El máximo exterior se reproduce en r=166,4625 con la forma mixta (320 celdas de extensión interior, λ=0, α=1). A X y E de la banda vecina fijos, la reducción aislada de E exterior necesaria es 0,00369650. Eso equivale al 13,80 % de la porción de E ya asignada a la realimentación de las últimas 32 emisiones. Es una orientación congelada, no un ahorro acreditado ni un desglose completo.

**Siguiente prueba del mismo contacto.** En la rampa seleccionada, recuperar las formas y el historial de r≥160 del primer rechazo, con la misma entrada y radios. Usar el diagnóstico del intervalo actual, no el reparto anterior a la separación trilineal. Identificar si la cota que domina necesita un menor presupuesto de realimentación o un ajuste de la conversión espacial que pueda justificarse con la métrica firmada; no recortar el historial ni densificar por inercia. Mantener la concordancia en las cinco bandas y la puerta de piloto por r60.

[Protocolo](PROTOCOLO.md) · [Resumen](resumen.json) · [Traza Sx](sx.json.gz) · [Orientación del siguiente intervalo](orientacion.json) · [Recibo e integridad](RECUPERACION.json)

Reproducción: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 medir_sx.py` y a continuación `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 ventana.py`. Se generan `sx.json` y `ventanas.json`. `OPENBLAS_NUM_THREADS=1 python3 orientar.py` reconstruye el objetivo congelado. El archivo comprimido de ventanas está dividido en partes numeradas: `cat ventanas.json.gz.parte* | gzip -dc > ventanas.json`.
