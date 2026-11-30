# Auditoría exterior congelada en s = 31

Repetir las 248 filas de la marcha publicada sin modificar el modelo, el selector, las cotas ni la historia. Limitar la instrumentación a un registro de lectura que tome la última propuesta por fila, incluidas las energías E4 provisional y comprometida. Exigir identidad de los bytes del resultado completo, incluidos E8, E2/E3 y las caras 0,25/0,25.

Reconstruir los cuatro presupuestos de energía exterior con los términos prescritos, la realimentación, Sx y los defectos. Aplicar cada salto sólo a la historia anterior y conservar los factores del integrador; exigir coincidencia con los valores archivados de E4, E6, E7 y E8. Reconstruir celda por celda la envolvente del banco previo, las formas E6/E7 y la forma E8. El punto se obtiene tomando el mínimo por celda y después el máximo de todas las celdas. Exigir el mismo valor, radio y límite de la fila de rechazo publicada.

Mantener idénticos el punto de entrada, las cinco cajas y los términos que queden fuera de cada prueba. Medir primero el recorte mínimo de una energía sola y la sensibilidad local, permitiendo que cambie la forma o la celda que limite. Después medir cuánto tendría que bajar la realimentación transportada de cada energía o de las cuatro a la vez durante las ventanas de 1, 8, 16, 32, 64, 96 o 248 pasos. Quitar un porcentaje es un cribado matemático, no una reducción física ni una nueva cota demostrada. Repetir desde otro clon limpio.

Reproducción: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/exterior_31_20261130/auditar.py`. Para recuperar `resultado.json`, concatenar los fragmentos gzip en orden y descomprimir.
