# Protocolo · diagnóstico del núcleo en s=29,875

Reconstruir la marcha causal publicada en `888e10e63eda2800f3a9d30a4ae2cae51548d70d`, sin tocar su motor archivado. La instrumentación de una copia en memoria lee la suma de energía localizada y registra los intentos del selector en la última fila. Exigir igualdad exacta en las 239 filas y sus detalles, incluyendo las entradas, los cinco radios, los mínimos y el primer rechazo. No hay un nuevo cálculo de la trayectoria física.

- Separar el trabajo directo con reparto proporcional de la norma conjunta: la parte interior aporta I²/‖(I,Z+C)‖, transición Z(Z+C)/‖(I,Z+C)‖ y caras C(Z+C)/‖(I,Z+C)‖. Mantener la alternativa triangular y todos los factores de redondeo de la marcha. Sumar carga y defectos por separado.
- Reconciliar la carga con la rama integral o el límite de volumen-energía. Separar fuentes proyectadas por banda, fase, conmutador, fuerza prescrita y defectos. Reconciliar la fase con el mínimo entre volumen, integral original y dual. Evaluar la cuadratura sobre todo el núcleo para localizar la desigualdad activa.
- Separar las cinco emisiones de la energía de caras localizada. Convolucionar cada una con el núcleo y los saltos causales archivados. Comprobar que el mínimo localizado sólo se usó desde j=202. Las comparaciones congelan las entradas de los otros cálculos y la historia energética aceptada; no retroalimentan una marcha. Para una reducción hipotética de emisiones Sx o de caras, propagar únicamente su ahorro acumulado por D y la rama de fase registrada y volver a maximizar en el núcleo.
- Comparar la activación anticipada del mismo mínimo localizado: sólo sustituir caras donde el mínimo ya computado más la geometría existente permitan bajar el límite. Mantener válidas las cotas del cálculo original en todo lo demás. Reportar por separado el porcentaje de recorte que exigiría una corrección hipotética.
- Para el radio [40,60), comparar, si está disponible, el intento con los mismos otros cuatro radios y entrada. Reportar si el radio pequeño incumple su propia banda. La separación de carga es adicional y no pretende acotar efectos indirectos sobre otras energías.

Desde la raíz, con Python, NumPy, SciPy y compilador C:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/nucleo_29875_20261129/auditar.py
```

La recuperación sin ejecutar concatena las partes en orden y descomprime: `cat resultado.json.gz.parte* | gzip -dc > resultado.json`. Verificar las sumas con `RECUPERACION.json`. No se modifica W, M2, el Jacobiano, tolerancias, la fuerza prescrita ni la corona. La puerta del piloto por r=60 y entrega útil permanece cerrada.
