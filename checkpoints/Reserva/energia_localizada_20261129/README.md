# Contacto interno: sexta norma de energía localizada

En s=28,75, la marcha de control reproduce la cota exterior **1,033991744e−4** con los mismos cinco radios. El máximo está en r=167,3875; lo fija la forma de 320 celdas de extensión, λ=0 y peso vecino 1. La nueva norma usa el dominio existente y no reemplaza las otras cinco.

Se evaluaron seis pesos y ocho combinaciones de conversión por peso. La mejor candidata individual usa la meseta [160,184], decaimiento 0,25 y la forma E4²+E6². Su tasa de caras es 0,1533324 frente a 0,3071435 del peso exterior original. Conservados los saltos del control, E6 es 0,02222562, frente a E4=0,05721152. El nuevo techo bajó a **9,027161504e−5** en toda la banda exterior, tomando el mínimo punto a punto con el control. El mínimo de todas las formas daría 9,020302346e−5 y desplaza el máximo a r=191,8625; ninguna celda de la banda queda sobre el límite. Se selecciona la mejor candidata individual para no instalar seis pesos por una ganancia marginal.

El cribado congelado no certifica por sí solo s=28,75. No se amplía el dominio físico ni se modifica M2. El piloto exige cruce atribuible conjunto en r60 y entrega útil.

## Marcha causal

Se conserva la trayectoria anterior hasta s=28,625. La energía adicional se acumula desde el origen y la forma ganadora interviene en la prueba de aceptación desde s=28,75. La nueva frontera es **28,875 de 40**. En s=28,875, el núcleo queda en 9,781744352e−5 y el exterior en 9,651900968e−5. En s=29 fallan dos bandas: el núcleo (1,052998375e−4) y r≥160 (1,032300010e−4, máximo r=191,6375). El exterior se evalúa sobre todo su dominio: un arreglo que recupere solo el máximo anterior cerca de r=167 no es suficiente.

**Relevo.** Reconciliar ambas cotas a la misma entrada y radios en s=29. Separar en el núcleo las caras, Sx y las otras emisiones de E1; en el exterior, recuperar la forma que domina en el máximo y desglosar E4 y E6 con el mismo historial. Calcular los dos márgenes conjuntamente antes de otra marcha. No restaurar la tolerancia anterior ni ampliar la corona. Los mínimos de cruce por r60 y la entrega útil siguen siendo requisitos de piloto.

Dos clones limpios reprodujeron el cribado y la marcha byte por byte.

[Protocolo y archivos](PROTOCOLO.md) · [Recibo](RECUPERACION.json)
