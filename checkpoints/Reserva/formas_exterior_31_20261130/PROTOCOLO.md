# Formas localizadas y collar de energías en el exterior

Reproducir la auditoría publicada de s=31 y, por ella, toda la marcha, sin cambiar historia, entrada ni radios. Separar los tramos contiguos que exceden el límite. Comparar pesos radiales localizados que prolongan o desplazan la meseta de E8 hacia r≈254. Para cada peso recalcular la tasa discreta, las emisiones prescritas, el límite de realimentación y su holgura dual, la proyección Sx por cociente en el soporte no nulo y los defectos.

Transportar el presupuesto completo de cada peso desde j=0 con sus saltos cronológicos. Combinar ese presupuesto con E4 por la forma FV conservadora, que exige pivotes con margen. No tomar términos de distintos pesos dentro de una misma cota. Comparar también la forma conjunta E4 y E3 para mejorar el collar cerca de r160, usando sólo energías ya disponibles. Añadir cada forma al banco anterior sin quitar las vigentes; tomar mínimos por celda y comprobar toda la banda exterior, no sólo el radio del máximo previo. Examinar primero una forma sola y luego si se necesita combinar dos.

La prueba es de historia fija y no instala el candidato, aun si pasa. Replicar desde otro clon limpio. Reproducción: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/formas_exterior_31_20261130/cribar.py`. Concatenar las partes gzip en orden para recuperar `resultado.json`.
