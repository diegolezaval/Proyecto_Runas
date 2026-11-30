# Proyección del desplazamiento directamente en el peso de caras

Reproducir los 247 pasos y la auditoría del núcleo sin instalar el recorte. Usar los coeficientes del estado radial en cada subintervalo y la envolvente original (D,Q,β) que entra al refinador. No retocar ni el operador corregido ni la solución de referencia.

El peso de salida de la proyección resolvente es ahora exactamente la raíz del peso con que se transporta la energía de caras, en vez de proyectar Sx con el peso ancho E1 y convertirlo después con una escalera de máximos. Se conserva el resolvente completo de entrada. Separar el soporte donde S no es cero en cortes r=5, 8, 10 y 11. Para cada corte certificar las dos restricciones y su unión, con control de residuo del inverso, hueco, reserva de Cholesky y resto de mezcla. Cada restricción de salida conserva todos los grados de libertad físicos de entrada; no es una condición de frontera nueva. Tomar el menor de los candidatos válidos y del límite publicado, en el mismo peso de salida y con los factores de seguridad.

Distribuir sólo ese descuento de emisión mediante los multiplicadores de transporte y saltos archivados. Volver a tomar el mínimo de la cota local y la antigua de caras; recalcular sobre historia congelada la rama de trabajo conjunto, D y el efecto inducido en β. Exigir identidad de los datos de control al quitar el candidato. Una cota congelada menor que el umbral no valida una marcha causal. Repetir la prueba en un clon limpio e identificar el margen residual antes de decidir si instalar.

Reproducción: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/sx_proyectado_30875_20261130/cribar.py`. Las piezas ordenadas de gzip recuperan `resultado.json`.
