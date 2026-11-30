# Protocolo · marcha causal conjunta de E8 y caras

Base de esta entrega: `4ff819e87b1b7c396666403b786a708e84106fbf`. Usar el perfil único del cribado [206,241], colas 0,15 y multiplicador 32. Cambiar el instante del mínimo localizado de caras a j=100. Mantener piso exterior desde j=202, masa desde j=163, conversión mixta desde j=182 y LP desde j=221 según el motor previo.

Desde s=0, calcular E8 con las fuentes de cada candidato, su tasa verificada de caras discretas, los saltos firmados y la misma historia causal. Seleccionar el mínimo de realimentación de tres cotas válidas: razón de pesos de E4, cotas por bandas, y dual con techos celulares y de masa. Añadir las restricciones nuevas a ese dual sólo cuando están certificadas en la fila por el motor archivado. No usar como cota el objetivo primal del solver. Tras obtener E4 comprometible, a partir de j=221 combinar la forma de E4²+32 E8² con el mínimo por celda anterior. Maximizarlas sobre r≥160; hasta el inicio heredado de E6 se combina con la forma original sin adelantar E6 ni E7. La forma sola no controla los bordes. Un candidato rechazado no se incorpora a la historia.

Reproducir las primeras 100 filas y sus detalles exactamente contra j=163; la bitácora nueva E8 se guarda por separado. Recalcular lo siguiente con el selector normal, registrar la primera fila que rechace y sus límites, y comparar dos clones limpios byte por byte. No importar ningún ahorro de la prueba congelada.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/e8_caras_causal_20261130/marchar.py
```

Recuperar sin calcular concatenando las partes en orden, descomprimiendo y comparando las huellas de `RECUPERACION.json`. No cambiar M2, W, tolerancias, Jacobiano, fuerza prescrita o corona. No se mide transferencia útil ni se abre el piloto.
