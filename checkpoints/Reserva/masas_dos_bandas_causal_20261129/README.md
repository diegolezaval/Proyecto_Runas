# Contacto interno · ambas bandas pasan desde cero hasta 29,75

El ajuste conjunto de masa acredita **29,75 de 40**, un intervalo de 0,125 más que el control LP. El control reproduce sus 238 filas; las dos variantes nuevas conservan las primeras 163, antes de activar la ampliación en s=20,5. Se certifica el piso de la métrica desde r=60 en cada fila usada. La forma mixta del tramo medio sólo se vuelve a evaluar desde j=182, cuando ya la usa el conversor original.

| Prueba | Prefijo acreditado | [60,160) en s=29,75 | r≥160 en s=29,75 |
| --- | ---: | ---: | ---: |
| Control LP reproducido | 29,625 | 1,017774830e−4 | 1,065292826e−4 |
| Cribado de historia fija | No es una marcha | 8,242392962e−5 | 9,524492962e−5 |
| Marcha nueva, radios del control | 29,75 | 7,107596431e−5 | 7,928048232e−5 |
| Marcha nueva, selector normal | **29,75** | 7,104937706e−5 | 7,925515025e−5 |

Las marchas con radios fijos y adaptativos construyen sus propias historias desde s=0. No trasladan un ahorro obtenido del archivo. Se mantienen los comparadores anteriores. Cada candidato prueba primero las cotas ya válidas, aplica los nuevos mínimos a E3/E4/E6/E7 y vuelve a convertir sus energías. Un intento no aceptado no alimenta la siguiente fila. En s=29,75 el selector usa radio 1e−7 en [40,60), en vez de 1,5e−7 de la prueba de radios fijos.

## Primer rechazo nuevo: sólo el núcleo

En s=29,875 las cinco cotas son [1,011772904e−4, 2,427880635e−5, 1,086724070e−7, 7,487468411e−5, 8,419741553e−5] con radios [1e−4, 3e−5, 1,5e−7, 1e−4, 1e−4]. Sólo el núcleo supera su radio, por **1,1773 %**; ambas bandas exteriores conservan margen. La cota de caras del núcleo pasa de 2,478118334e−5 a 1,736705277e−5 con el mínimo que ya existía. En esa fila D=4,345548395e−5, Q=3,911629675e−6 y β=9,895666895e−5.

**Relevo.** Conservar los límites exteriores validados y reproducir la primera fila nueva a entrada y radios idénticos. Localizar la celda y la desigualdad que manda en el núcleo. Separar en el historial la energía localizada que alimenta las caras, el trabajo directo, la carga y la fase; comprobar si el cambio de radio de [40,60) tiene una contribución medible o es sólo concomitante. Calcular el recorte necesario antes de ensayar una variante. No repetir las proyecciones regionales Sx o ajustes del mismo γ ya cribados sin información nueva. La mejora numérica no acredita transferencia ni habilita el piloto.

[Protocolo](PROTOCOLO.md) · [Recibo](RECUPERACION.json). Reproducir desde la raíz con `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/masas_dos_bandas_causal_20261129/marchar_masas.py`. El archivo recuperable se reconstruye concatenando las partes gzip numeradas y comprobando el SHA-256.
