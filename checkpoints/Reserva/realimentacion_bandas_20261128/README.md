# Radio integrado en el resto de la comparación por bandas

La cota puntual de la donante cargada se acredita hasta **s=23,25 de 40**, frente a s=23,125. El primer rechazo es **s=23,375** y solo limita la banda **60≤r<160**. La modificación está en el resto del balance de error; no modifica el Jacobiano físico de carga, traza y núcleo, el integrador M2, las ventanas de corona ni los umbrales del piloto.

| Prueba | s | 60–160 | ≥160 | Decisión |
|---|---:|---:|---:|---|
| Control | 23,25 | 1,101082e−4 | 6,59510e−5 | No acredita |
| Solo la fila fija | 23,25 | 1,073408e−4 | 6,58444e−5 | No acredita |
| Marcha causal | 23,25 | 9,89001e−5 | 6,55254e−5 | Acredita |
| Marcha causal | 23,375 | 1,095498e−4 | 7,19836e−5 | No acredita |

Los valores de cota se redondearon hacia arriba. En la última fila fija el control usaba el techo celular en 60–160 (0,00952549), aunque entre las 32 últimas emisiones de control el ganador fue 27 veces global y 5 veces celular; nunca ganó la máscara. Con el radio integrado también en el resto por banda, el mínimo de la fila fija pasa al término global (0,00590354). El radio de resto de la banda 60–160 decrece de 0,40099042 a 0,20098713. En la nueva fila de rechazo vuelve a ganar el término global. 

Se integra primero cada entrada de la matriz radio con los semianchos W, W+B/2 y W+B, y después se obtiene el máximo por anillo de las sumas por fila de la matriz simétrica no negativa. Se conserva el mínimo anterior, se comprueba que no crece ninguna banda y se mantienen idénticas las dos bandas interiores. El cribado de la historia antigua sugirió que cuatro emisiones bastaban, pero no se sustituyó ningún término de la historia sin recalcular. Se activó a partir de la fila que termina en **s=22,875** y se reprodujo exactamente el prefijo anterior a la activación. Las dos ejecuciones reprodujeron el mismo resultado byte por byte.

**Siguiente paso del mismo contacto.** Probar activación causal de ambos mayorantes integrados desde el inicio de la misma trayectoria. La prueba anterior introdujo la mejora del resto en solo cuatro emisiones para el primer rechazo, aunque el cribado atribuye margen adicional a las emisiones anteriores. No descontar el prefijo: reconstruirlo desde cero, con los mismos datos y radios seleccionados por el comparador. Comparar toda la ventana hasta el primer rechazo o s=40, sin reabrir piloto ni cambiar los cortes de corona. Si todavía limita el término global en 60–160, identificar qué anillo controla su máximo antes de afinar otra cota.

[Protocolo](PROTOCOLO.md) · [Filas y ramas activas](resultado.json) · [Recibo](RECUPERACION.json)

Reproducción: `OPENBLAS_NUM_THREADS=1 python3 comparar.py`.
