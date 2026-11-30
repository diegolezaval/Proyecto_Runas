# Protocolo · testigo espacial de E4 y formas localizadas independientes

Base: `d7ebaa8708f53655338e5895bf62390018c6a2c6`. Reproducir desde s=0 las 242 filas y detalles de la marcha j=163. Verificar la huella de la marcha y del diagnóstico anterior, sus máximos y el cribado nuclear. No cambiar la marcha ni su regla de aceptación.

Para el diagnóstico E4, reconstruir las emisiones comprometidas con sus saltos; evaluar el programa lineal de las masas de error no negativas con los techos celulares y de masa. Proponer un testigo primal con el solver, revisar su factibilidad numérica, y certificar por separado un techo dual con multiplicadores no negativos y residuos celulares redondeados hacia fuera. Separar el aporte cuadrático del testigo por zonas de origen. Para resumir ventanas, repartir el resto archivado en la proporción del testigo y ponderar con el núcleo temporal de E4. Este reparto caracteriza la relajación matemática; no es una medición de la trayectoria física.

Para buscar otra forma, evaluar ocho mesetas exponenciales E8 de origen independiente. Mantener el mismo operador, las mismas fuentes físicas y saltos, y certificar cada tasa con las caras discretas. Para cada emisión, usar el mínimo de las cotas por bandas, por cociente con el peso E4 y por dual celular. Añadir sólo techos de masa ya certificados, cuando están disponibles en la marcha original. Desde s=0, propagar con la tasa de ese peso. A la fila rechazada combinar cada E8 con E4 comprometido mediante la forma FV certificada, con ocho multiplicadores positivos, y evaluar todas las celdas de r≥160. E4 provisional queda separado y no se cambia ninguna otra cota.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/soporte_E4_3025_20261130/auditar.py
```

Reconstruir sin ejecutar concatenando las partes en orden y verificando las huellas de `RECUPERACION.json`. No se modifica la marcha causal, no se mide transferencia útil ni se autoriza un piloto.
