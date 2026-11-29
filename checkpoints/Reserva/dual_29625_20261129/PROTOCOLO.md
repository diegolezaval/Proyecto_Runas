# Ajuste del dual exterior en el primer rechazo de s=29,625

Origen: `5fda90976150a1d67ac1d0943a4997db27c12d05`. Reconstruir las 237 filas, incluidas entrada, radios y saltos. No tocar el núcleo ni relajar el umbral. Recuperar la envolvente de las tres formas en toda la banda.

1. Con los mismos techos de masa de primer pase, cinco X y cajas de cada candidato, proponer multiplicadores no negativos por LP y comprobar su techo independientemente. Comparar primero sólo la fila del rechazo. Si no basta, comparar las últimas 4, 8 y 16 emisiones transportadas sin modificar las entradas originales. Elegir la ventana más corta que cierre, si hay alguna.
2. Como diagnóstico alternativo, medir a historia fija el efecto de volver a evaluar las restricciones con las E6/E7 validadas tras el segundo pase, sin reoptimizar el núcleo ni X. No sumar el ahorro de este diagnóstico al anterior. Si LP no cierra y el contraste alternativo sí, dejarlo explícitamente reservado, no tratarlo como una marcha.
3. Si LP cierra, ejecutar desde cero conservando el algoritmo idéntico antes de la primera fila elegida. Los nuevos techos se vuelven a calcular sobre la historia de la variante, nunca se toman del archivo congelado. Comprobar el nuevo rechazo o fin de ventana y conservar todas las pruebas. No ejecutar piloto ni inferir transferencia.
