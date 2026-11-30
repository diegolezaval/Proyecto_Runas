# Protocolo · rechazo simultáneo en el núcleo y r≥160

Base: `c098943d8eed183e93d559af7e21f7c28cb125b2`. Repetir la marcha causal j=163 sin cambiar ningún umbral, conservando los mismos cinco radios elegidos y exigiendo igualdad exacta de las 242 filas y sus detalles. El programa compara las huellas del motor y los datos archivados e instrumenta una copia en memoria.

Para el núcleo, comprobar la cuadratura sobre todas las celdas y la descomposición de D, Q, fase y energía localizada. Adelantar sólo el mínimo de caras en el diagnóstico a historia congelada, conservando el resto, y propagar el ahorro de D por la rama de fase registrada. Para el exterior, sumar por separado cada emisión física y los dos defectos con sus núcleos y saltos correctos. En E4 usar el presupuesto comprometido, no el E4 provisional que consume la banda intermedia. Reconciliar E4, E6 y E7 con el archivo. Recuperar sobre todo r≥160 el máximo de la menor de las tres formas válidas.

Probar restricciones de masa mediante un pase diagnóstico adicional: conservar todos los presupuestos ya válidos, usar las energías E6/E7 tras el pase anterior como techos de masa más estrictos, conservar el piso firmado y certificar el nuevo dual. Aplicar estos recortes a las emisiones con la historia congelada, manteniendo E3 y las demás bandas. En las ventanas largas sólo se cuentan recortes cuando existen las restricciones aplicables, en las últimas 96 filas, y no se cambia el operador. Comparar con los recortes hipotéticos que describen la sensibilidad de cada forma. No usar diferencias hipotéticas para declarar una mejora demostrada.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/doble_rechazo_3025_20261130/auditar.py
```

Recuperación sin recalcular: concatenar las partes en orden, descomprimir y comparar con `RECUPERACION.json`. Esta prueba no mide transferencia útil, no abre el piloto y no añade pasos a la marcha aceptada.
