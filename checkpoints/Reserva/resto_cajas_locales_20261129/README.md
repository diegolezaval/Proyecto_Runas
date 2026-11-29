# Reserva: cajas locales en la realimentación exterior

## Qué limitaba el mayorante

Se recuperaron exactamente las 203 filas de la rampa de control. En las últimas 32 emisiones, el dual de cinco normas es el mínimo ganador de **las 32 en las dos bandas**, frente al global, la máscara, el techo celular anterior y el umbral por bandas. Los multiplicadores elegidos usan una sola norma en las 32 emisiones de r≥160; en 60–160 usan dos en 31 emisiones y tres en una. Las normas aportan entre 98,72 % y 99,64 % del objetivo exterior del dual. Esto identifica dónde mirar, pero no prueba que un óptimo primal sature esas restricciones.

El término incremental dependiente del error se separó del ancho de referencia. Al hacer la intersección espacial, el ancho de referencia se mantiene exactamente; no se suma con signo opuesto entre emisiones. La mayor fracción temporal por celda varía entre 0,97 % y 4,79 % en 60–160 y entre 17,85 % y 42,58 % en r≥160 a lo largo de esas emisiones. Son máximos espaciales de la fracción entre dos mayorantes separados, no una atribución del total. La separación permite recortar la parte incremental al reducir el radio local sin deducir el término temporal.

## Comparación congelada en s=25,375

| Banda | Cota antes, con piso 0,189 exterior | Cota con cajas locales | Ahorro en E | Ahorro en X |
|---|---:|---:|---:|---:|
| 60≤r<160 | 8,096552700e−5 | 7,210634365e−5 | 0,001477533 | 0,001931485 |
| r≥160 | 1,039679767e−4 | 9,314372026e−5 | 0,005944071 | 0,007423066 |

El ahorro congelado exterior es 22,19 % de la realimentación reciente transportada a E. En r≥160, la mediana del cociente entre radio local y radio uniforme va de 38,55 % a 82,12 % en esas 32 emisiones. Se mantiene cada radio de control y se deja que los límites puntuales corten solo las celdas que pueden acreditar un techo menor. No se reduce un radio basándose en la solución desconocida ni se interpreta la diferencia como error físico medido.

[Protocolo y reproducción](PROTOCOLO.md) · [Control fijo y auditoría del dual](resultado.json.gz)

## Marcha causal

**El tramo acreditado sube de s=25,25 a s=25,5 de 40.** Se activó la mejora desde la fila que termina en s=21,5 y se exigió igualdad exacta de todas las anteriores. En cada candidato, las cajas nuevas se obtuvieron de un cálculo provisional sin el nuevo techo. Las cotas siguientes son el resultado de marchar con esas cajas causales, no las de la tabla congelada.

| s al final | Núcleo r<10 | 60≤r<160 | r≥160 | Resultado |
|---|---:|---:|---:|---|
| 25,375 | 7,551528348e−5 | 6,968858719e−5 | 9,011568323e−5 | Acreditado |
| 25,5 | 8,189381355e−5 | 7,418331751e−5 | 9,614989710e−5 | Acreditado |
| 25,625 | 8,887597545e−5 | 7,902640558e−5 | 1,026981593e−4 | Rechazado solo por r≥160 |

El margen de factorización al comprobar el piso 0,189 supera 9,60e−7 en los 34 intervalos afectados. El selector de radios no cambió; se registraron 53 candidatos desde la activación. En s=25,625 se usaron radios [1e−4, 2e−5, 3e−8, 1e−4, 1e−4]. No cambian M2, el Jacobiano físico ni la corona. El tubo acreditado no demuestra cruce atribuible por r60 ni entrega útil; no se abre el piloto.

A presupuestos fijos en s=25,625, el máximo está en r=166,4625 y la forma activa tiene 320 celdas de extensión, λ=0 y α=0,25. Con X y E de la banda vecina fijos, faltaría ahorrar 0,001525607 en E exterior: 6,63 % del resto exterior transportado en las 32 emisiones recientes. Es una orientación congelada, no un ahorro acreditado. [Orientación](orientacion.json)

**Relevo.** En s=25,625 reconstruir primero el objetivo E/X y la envolvente exterior a historia fija, incluidos los multiplicadores y si el máximo puntual aún usa la forma mixta. Medir el margen de una segunda intersección de cajas, alimentada solo por una comparación provisional ya válida con la primera mejora, y el margen recuperable de activarla antes de s=21,5 donde el dual ya exista. Separar esas dos palancas y no sumar ahorros de historias distintas. No densificar la misma familia espacial sin una estimación que lo justifique. Solo marchar el cambio que cierre a caja fija y preserve los controles. Sin cruce conjunto atribuible por r60, mínimos en energía y carga y entrega útil, conservar el piloto pendiente.

[Marcha causal](causal.json.gz) · [Recibo de reproducción](RECUPERACION.json)
