# Protocolo: anticipación e intersección sucesiva de cajas exteriores

Se conserva M2, el campo de referencia, el Jacobiano físico, la rampa W=0,20, las cinco bandas y el corte de corona. El control es la marcha de cajas locales publicada: 25,5 acreditado, primer rechazo 25,625. El contraste de preparación verifica todas las filas, los presupuestos, los radios y el piso de ese control.

1. **Cribado directo a historia fija.** Se comparan dos descuentos independientes: aplicar el primer techo a ocho emisiones anteriores a s=21,5, o una segunda intersección de cajas en las últimas 32 emisiones de control. El segundo techo se calcula con X/E del primer techo, válidos con los presupuestos de esa fila. Se reevalúan ganancia, límite celular, cociente L/G y todos los términos del dual, y se conserva el menor mayorante válido. Para reconstruir el efecto en el X final, en la última fila se usa la evaluación penúltima del resto. Se transportan ambas bandas con núcleos y saltos archivados. La reducción directa se juzga sin cambiar las demás emisiones ni sumar las dos historias. El descuento uniforme requerido es un diagnóstico, no una hipótesis de eficacia.
2. **Anticipación con propagación y radios fijos.** Se adelanta la primera intersección desde s=21,5 hasta la fila s=20,5, la primera donde ya existe el dual. Debido al crecimiento observado de los presupuestos posteriores, el ahorro directo no decide por sí solo: se recalculan todas las emisiones que dependan de la nueva historia. Se fuerzan exactamente los radios guardados en cada fila y se usa la misma prueba de aceptación. El cambio no disimula un rechazo; una fila todavía tiene que acreditar entrada y cinco envolventes, y al fallar se detiene.
3. **Combinación con propagación y radios fijos.** Se conserva esa anticipación, y desde s=21,75 se toma la primera comparación válida del mismo candidato y se obtiene el segundo techo. Se recalcula desde el estado aceptado de la fila anterior, no desde una copia ya avanzada. Los productos y núcleos de fuerza de la segunda evaluación se calculan de nuevo, incluidos umbral, dual y parte de núcleo. El gancho nuevo del comparador es opcional y deja intacta la marcha sin él. No se suma ningún descuento de historias distintas. Antes de adaptar radios se exige que la comparación combinada a radios fijos cierre s=25,625.
4. **Marcha con radios adaptados.** Se conserva el mismo selector y se recalculan entrada, radios automáticamente, techo positivo, dos comparaciones y cinco envolventes hasta que una fila no entra o se completa s=40. En r≥160 el piso 0,189 se acredita de nuevo en cada fila con margen neto en la factorización. Se exige reproducir a igualdad exacta las filas anteriores a s=20,5.

Las comparaciones son del tubo de error, no del flujo físico. No habilitan piloto sin cruce conjunto atribuible de energía y carga por r60, mínimos de misión y entrega útil a la receptora.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 cribar_segunda_caja.py
python3 anticipar_caja_fija.py
python3 combinar_cajas.py --fijo
python3 combinar_cajas.py
sha256sum cribado.json anticipacion_fija.json combinacion_fija.json causal.json
```
