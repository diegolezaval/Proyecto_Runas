# Contacto interno · el dual certificado acredita 29,625 de 40

La marcha anterior se reproduce en sus 237 filas. El rechazo en s=29,625 está en r=221,3875: la forma E7 controla el máximo de 1,000332157e−4, y cinco celdas exteriores superan el límite. La forma original está muy cerca (1,000375731e−4 en ese mismo radio), por lo que no basta mirar E7 en un punto sin reconstruir toda la envolvente.

## Cribado a la misma entrada, radios e historial

El candidato LP sólo propone multiplicadores; el techo se comprueba de manera independiente para las cinco X, los dos techos de masa y las cajas celulares. Mantiene las tasas, saltos y fuentes de la marcha.

| Emisiones revisadas | LP con masas del primer pase: máximo r≥160 | LP actualizando también las masas: máximo r≥160 |
| ---: | ---: | ---: |
| 1 | 1,000267990e−4 | 1,000113150e−4 |
| 4 | 1,000143287e−4 | 9,994104937e−5 |
| 8 | 1,000011862e−4 | 9,986742613e−5 |
| 16 | **9,999734423e−5** | 9,980588664e−5 |

Con 8 emisiones del LP solo todavía queda una celda fuera; se elige la ventana de 16, la menor de las ensayadas que cierra sin actualizar las masas. Transporta ahorros de 2,948315365e−5 en E4 y 1,605708378e−4 en E6, sin ahorro E7; necesita al menos el 93,40 % del efecto conjunto de los recortes para cerrar. Si se reduce E4 sola, el mínimo requerido es 2,753677447e−5. El contraste alternativo actualiza las masas con las E6/E7 ya acotadas tras el segundo pase; se reserva, no se instala ni se suma al LP solo.

## Marcha con el LP

Se recalcula desde cero, y las primeras 221 filas coinciden exactamente con el control. El LP se activa en s=27,75 y usa los presupuestos propios de cada nuevo candidato. El selector ordinario acredita **29,625 de 40**, con exterior 9,999420444e−5 en esa fila. El núcleo no recibe un ajuste nuevo. No se ha acreditado entrega útil ni se habilita el piloto.

El primer rechazo ahora es s=29,75. Exceden las dos bandas exteriores: [60,160) da 1,017774830e−4 (+1,78 %) y r≥160 da 1,065292826e−4 (+6,53 %). Las restantes tres cotas quedan bajo sus radios; la del núcleo es 9,516323458e−5. Los radios de prueba son [1e−4, 3e−5, 1,5e−7, 1e−4, 1e−4].

**Relevo.** Descomponer conjuntamente las dos bandas que fallan en s=29,75 y recuperar formas activas, radios de los máximos y el historial dominante a igual entrada. Estimar el recorte necesario de E3/E4 y si repetir el pase de masas podría cubrirlo en ambas zonas (en s=29,625 se probó únicamente su efecto exterior a historia fija; no extrapolarlo). Dejar el núcleo sin cambios. No repetir el cribado LP ni marchar una variante que sólo cierra una banda. La puerta del piloto sigue siendo el cruce conjunto atribuible por r60 más entrega útil.

[Protocolo](PROTOCOLO.md) · [Recibo](RECUPERACION.json). Desde la raíz: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/dual_29625_20261129/cribar_lp.py`. Como alternativa, concatenar en orden las partes de gzip y verificar el SHA-256 del recibo.
