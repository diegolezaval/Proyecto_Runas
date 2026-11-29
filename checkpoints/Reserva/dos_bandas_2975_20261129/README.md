# Contacto interno · diagnóstico de ambas bandas en s=29,75

La marcha LP reproduce sus 238 filas y conserva **29,625 de 40**. En la primera rechazada, la forma mixta de [60,160) controla en r=60,0125 y da 1,017774830e−4. En r≥160 el máximo es 1,065292826e−4 en r=221,4875; allí manda la conversión original, apenas por debajo de E7, y 715 celdas exceden el límite. Los otros tres radios cierran.

## Por qué falla y cuánto falta

La realimentación explica 72,85 % de E3, 81,46 % de E4, 96,59 % de E6 y 96,70 % de E7. Se reconstruyen los cuatro totales a partir de las emisiones y de todos los saltos, sin omitir la fuerza prescrita ni los defectos. Con las demás cantidades fijas, E3 necesita bajar 1,7464 % (0,0002964484) para cerrar [60,160); E4 necesita bajar 6,3711 % (0,0049616673) para cerrar r≥160. No basta quitar por separado E6 o E7, ni quitar E4 para el tramo medio. Un recorte uniforme de la realimentación en las últimas 32 emisiones tendría que ser de al menos 4,33 % para el tramo medio y 17,06 % para el exterior.

## Contraste de las dos restricciones de masa ampliadas

Se usan las dos energías localizadas ya acotadas tras el pase original para restringir masa desde r=60, manteniendo también las restricciones originales. Se comprueba el piso firmado de cada celda y los multiplicadores del dual. Las energías se reconstruyen con las X y radios congelados; la conversión del tramo medio no descuenta la reducción de la última emisión de E4, pues la forma original lee su valor provisional.

| Emisiones recientes | Máximo [60,160) | Máximo r≥160 |
| ---: | ---: | ---: |
| Control | 1,017774830e−4 | 1,065292826e−4 |
| 1 | 1,011321175e−4 | 1,065060262e−4 |
| 4 | 9,866197536e−5 | 1,064328162e−4 |
| 16 | 8,996626117e−5 | 1,062688050e−4 |
| 32 | 8,529237342e−5 | 1,061862764e−4 |
| 96 | **8,242392962e−5** | **9,524492962e−5** |

El contraste de 96 conserva las 21 filas que no tienen par celular y mejora las 75 restantes, empezando en s=20,5. Reduce E3, E4, E6 y E7 en 0,003227783, 0,007710709, 0,003689081 y 0,004016385, respectivamente. De las ventanas ensayadas, sólo esa cierra las dos bandas completas. El máximo exterior se mueve a r=223,1375 con cero celdas fuera. No hay ajuste causal instalado ni evidencia de transferencia útil.

**Relevo.** Probar la variante desde s=0, con j=163/s=20,5 como primera aplicación del nuevo mínimo, sin usar ahorros archivados como sustituto de los presupuestos del candidato. Conservar los comparadores previos y reevaluar la forma mixta del tramo medio con E3 del nuevo pase y E4 provisional; recalcular los historiales de E3, E4, E6 y E7 sólo con filas aceptadas. Las primeras 163 filas deben quedar intactas; el control de la etapa anterior, que compara un prefijo más largo, debe limitarse explícitamente a las filas anteriores a esta intervención. Comprobar radios fijos y luego el selector ordinario. No ajustar el núcleo ni alterar M2, W, fuente prescrita, tolerancias o la puerta del piloto.

[Protocolo](PROTOCOLO.md) · [Recibo](RECUPERACION.json). Desde la raíz: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/dos_bandas_2975_20261129/diagnosticar.py`. También se pueden concatenar las partes gzip en orden y cotejar el SHA-256 del resultado.
