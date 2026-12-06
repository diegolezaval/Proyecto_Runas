# Auditoría del lector direccional de Reserva · τ ≤ 240

**Resultado: indeterminado para las preparaciones físicas. Se cierra esta vía de medición.** No hay nuevas evoluciones M2 ni recalibraciones. El reloj con prefijo nulo no explica la antigua dispersión. Los contrastes con relleno posterior concuerdan mejor, pero el lector completo falla el control finito de entrada conocida. [Método](METODO_RELOJ.md) · [Resultado y recibo](RECIBO_RELOJ.json)

## Referencia, relojes y rejillas

A N=640000 y collar ancho, anteponer ceros desde τ=−384 cambia el estimando de la referencia con retorno en **+4.884981e-15 / +3.816392e-15 / -5.711101e-12** (E / Q / centroide). Sin retorno el cambio es -1.110223e-16 / +2.775558e-17 / -8.659622e-15. Cambiar únicamente la rejilla de 256000 a 640000 en el reloj original, con retorno, da -5.218048e-15 / +8.326673e-17 / +2.009765e-13. No se cambia ni se vuelve a integrar el pulso.

Contraste firmado, adelantada menos referencia, con retorno, desde τ=−384 hasta 240. Todas las filas usan el mismo reloj y la misma rejilla/collar en los dos miembros:

| Ajuste | E / Q / centroide |
|---|---|
| N=640000, ancho | +2.066350e-09 / +2.706393e-09 / -1.452712e-06 |
| N=640000, solo collar estrecho | +2.159566e-09 / +2.780738e-09 / -1.319783e-06 |
| N=672000, solo rejilla | +1.983451e-09 / +2.653599e-09 / -1.090281e-06 |
| N=624000, sin relleno posterior | +1.706634e-08 / +3.913375e-09 / -2.135535e-05 |

Entre las tres filas con relleno posterior, la dispersión es +1.761149e-10 / +1.271384e-10 / +3.624306e-07. Al quitar el relleno posterior (N=624000, mismo reloj y collar ancho), reaparecen el contraste energético cercano a 1,71×10⁻⁸ y el centroide fuera de la tolerancia nominal. La coincidencia de reloj no elimina esa diferencia, y el relleno no puede elegirse como buena representación física sólo porque produzca estimaciones más próximas.
Los nueve contrastes anteriores por ventana y estimando se mantienen sin reemplazarlos (SHA-256 del contraste archivado en el recibo). Para el ajuste ancho N=640000 se obtuvo un contraste E/Q/centroide sin retorno de +3.098583e-10 / +1.025955e-09 / -8.870477e-08; al reponer el retorno, su efecto diferencial (adelantada menos referencia) es +1.756491e-09 / +1.680439e-09 / -1.364007e-06. Se combinan sin contar dos veces el retorno. Aquí se reporta el centroide de cada rama después de dividir por su propia energía; no se confunde con el primer momento.

## Control finito y velocidades

En la lectura fabricada se conoce un retorno de −0,338 E y, en τ=60…240, entrada **2.160668e-08 E, 2.101575e-08 Q** y centroide **178.2779544**, incluyendo coherentemente la fuerza Φ exterior propagante. La fuerza sola aporta 2,00×10⁻⁹ E antes de sus cruces; χ tiene respuesta forzada no propagante. La banda Φ incidente empieza en ω=1.001382658. Se conservan valores no nulos en ambos extremos. Los sesgos del lector completo, sin sustituir por un estimando de onda libre, son:

| Collar en N=640000 | Sesgo E / Q / centroide |
|---|---|
| Ancho | +9.796871e-06 / +2.946097e-06 / +2.044452e+01 |
| Estrecho | +1.247800e-05 / +3.354083e-06 / +2.731869e+01 |

En el control ancho, la velocidad Φ reconstruida difiere de la nativa en hasta 6,93×10⁻⁴ en las sondas reservadas (el máximo ocurre en el extremo final) y 6,44×10⁻⁴ en las caras de r60. En la adelantada real, con retorno y el mismo lector, el máximo en las sondas reservadas es **3.890e-06** para Φ y **7.149e-11** para χ. En el borde final los máximos en el conjunto de sondas cotejadas son 3.890e-06 y 2.693e-12. La velocidad nativa Φ obtenida con el stencil centrado y el vecino exacto de fuera del corte concuerda allí a 1.27e-20 en la adelantada y a 2,51×10⁻¹⁵ en el control. Esto distingue un problema de reconstrucción de un desacuerdo en cómo se guardó la velocidad. El residuo de flujo físico reconstruido tiene L¹ ≈2,1×10⁻⁵ E/Q en el ajuste ancho N=640000; no mide qué parte del residuo es entrante.

La falla del control finito no se cuantifica como error de las trazas reales: tiene extremos y mezcla conocidos, no es la misma trayectoria. Sí impide trasladar a éstas una garantía bajo **2×10⁻⁸ E/Q y 2×10⁻⁵ de centroide**. La dispersión entre configuraciones del lector no reemplaza esa garantía.

## Siguiente frente, no ejecutado

En vez de añadir relleno o variar otra vez el collar, probar una separación **causal en tiempo nativo** con el operador FV–Verlet: reconstruir el canal incidente con el núcleo discreto retardado y la historia de fuerzas del lado exterior, sin periodicidad ni ajuste por bins. Primero, exigir que recupere esta entrada finita con retorno y fuerza exterior, incluidos extremos y primer momento. Después, para trasladar la cota a las preparaciones, cerrar el resto de fuerza fuera del dominio observado y la reflexión de las terminaciones de forma independiente, y comparar con otra colocación de las sondas. Esto ataca el fallo verificado, en lugar de repetir la misma lectura. No se ha verificado aún que los archivos cubran toda esa historia exterior. No se cambia de frente con esta entrega.

Sin acreditar el prefijo, no se prueban las guardas de borde de la extensión, la cola posterior a τ600 y su primer momento, ni el efecto en lectura hasta τ540. No se abrieron retención ni donantes; piloto y automatización en pausa. Las trazas, tablas completas y controles detallados quedan locales.
