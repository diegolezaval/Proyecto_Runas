# Auditoría congelada del núcleo en s = 30,875

Reproducir byte por byte la marcha causal con E8 y E2/E3, sin variar radios, entrada o historia. Instrumentar sólo en memoria y conservar los originales. Verificar el rechazo aislado del núcleo en j=246. Evaluar cuál de las dos ramas del conversor nuclear certifica la fila y localizar su máximo en la malla.

Reconstruir el presupuesto D a partir de fuerza prescrita, interior, transición, caras, carga, defectos y desplazamiento. Llevar por separado Q y β respetando los mínimos y el orden del propagador, y contrastar las sumas con cada fila. Reconstruir la convolución de energía local de caras con los multiplicadores de saltos ya calculados por el motor. Separar las cinco fuentes sin inferir que eliminar una sea físicamente posible.

Medir a iguales entrada y radios los recortes necesarios de D, Q y β al final. Sobre ventanas de 1, 8, 16, 32, 64, 96 y 247 pasos descontar fracciones hipotéticas de la cota de caras o de cada fuente de la energía local. Propagar sólo el cambio de la cota que corresponde con la rama de trabajo conjunta y con la recurrencia de β; congelar el resto. No instalar esos recortes. Contrastar además el adelanto de la misma cota de caras como cribado sobre historia congelada, no como prueba de una nueva marcha.

Reproducción desde un clon limpio: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/nucleo_30875_20261130/auditar.py`. Concatenar las partes gzip en orden y descomprimir para comprobar `resultado.json`. Esta auditoría no modifica el modelo ni certifica entrega útil.
