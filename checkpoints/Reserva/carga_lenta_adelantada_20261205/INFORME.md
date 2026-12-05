# Paso 3 · banda lenta separada y adelantada: decisión en vacío

**Indeterminado en la primera puerta.** El adelanto reduce mucho la cola entrante estimada, y los valores centrales del presupuesto coinciden con la referencia. El residuo que queda al distinguir entrada y retorno impide acreditar la igualdad con las tolerancias registradas. No se abrieron las donantes ni se validó descarga nuclear.

[Prerregistro](PRERREGISTRO.md) · [Resultado breve](RESUMEN.json) · [Diagnósticos completos](DIAGNOSTICOS.json.gz) · [Recibo](RECIBO.json)

## Señales y mediciones

Una sola forma de la banda lenta, en R576, h=0,025 y dt=0,001, con Φ entrante según la dispersión de Verlet y fase 2,85739 rad en el foco r60, τ22. La banda se inició en τ=−384. Su norma espectral se tomó de la banda lenta archivada, no se optimizó para la descarga. En τ=0 se insertó la portadora cos⁴. El primer ajuste con la referencia dejó amplitud **0,009998784908182923**, frecuencia **3,200309877964589** y centro **120,00255776542276**. No se retocó después. La inserción añadió **0,3380007091248636 E / 0,1055420820009895 Q** al inventario global del vacío y cero al inventario en r60 en ese instante. Esa inspección distingue presupuesto inicial de presupuesto que cruza la cara.

El vacío combinado llegó a τ600. Se midieron también la lenta sola, continuando el mismo prelanzamiento, y la portadora sola con los mismos parámetros. Se guardaron campos y velocidades al paso nativo en las sondas de ambas caras. Los datos densos se conservan locales.

| Magnitud incidente en r60 | Diferencia frente a referencia | Margen diagnóstico | Tolerancia |
|---|---:|---:|---:|
| E | −5,8011e−10 | 1,7974e−7 | 2e−8 |
| Q | +7,7347e−10 | 1,4525e−7 | 2e−8 |
| Centroide energético | −3,6985e−8 | 1,3253e−4 | 2e−5 |

Las variantes de ajuste espectral y de empalme temprano cambian los puntos estimados como máximo en 6,32e−9 E, 2,02e−9 Q y 3,85e−8 en centroide. El margen conservador está dominado por el flujo y momento no asignados después de τ125, no por esa dispersión entre filtros. La asignación no es una cota certificada del error físico; tampoco hay evidencia para descartar sus magnitudes a la precisión requerida. En los controles separados el cambio en el flujo M2 combinado respecto a la suma de los campos aislados alcanza una integral absoluta **4,45e−7 E / 1,18e−7 Q** entre τ125 y 600, aunque el integral firmado casi cancela. No se contabiliza todo como entrada ni se usa la cancelación firmada como cota.

## Cola, alcance y parada

La componente entrante separada estima **4,26e−9 E / 3,84e−9 Q** entre τ125 y 600, **4,66e−11 E / 4,50e−11 Q** entre τ240 y 600, y **2,73e−11 E / 2,62e−11 Q** entre τ300 y 600. Es un resultado de vacío: no acota por sí mismo cuánto modificaría la lectura de una donante. El control no lineal combinado menos aislados en τ300…600 da **2,26e−9 E / 2,14e−9 Q** en el integral absoluto del flujo firmado total en la cara; no separa qué parte de ese efecto viajaría hacia dentro ni proporciona un factor de conversión para el núcleo. Queda sin cota certificada el efecto causal de la cola sobre la lectura, incluido lo que pueda entrar después de τ600.

Repetir la misma adquisición no resuelve la asignación del residuo. Para habilitar la preparación habría que disponer de un presupuesto direccional independiente que acote ese término y de un transporte de la cola hacia el observable de lectura. No se abre una nueva preparación ni se afirma un negativo sobre su posible descarga. Retención, predicción propia de donante, contraste finito, captura, recarga e interrupción quedaron fuera de la etapa habilitada. Ningún piloto ni automatización se inició.

La restauración y calibración M2 consumieron 132,93 s; la extensión y los dos controles aislados, 314,03 s en total, en serie. El primer intento de adquisición terminó antes de integrar un paso por un tipo de dato incorrecto de la interfaz; se corrigió y no se duplicó ninguna evolución. Para la reproducción, `direccion.py DATOS_LOCALES SALIDA` relee sin integrar.
