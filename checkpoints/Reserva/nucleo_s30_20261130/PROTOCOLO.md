# Protocolo · cota nuclear a historia fija en s=30

Origen: `5fad3d989d4d6acc46d4e49d747b4b690cb03617`. Reproducir desde s=0 las 240 filas y sus detalles, incluido el rechazo en s=30, con mínimo de caras activo desde j=190 y los umbrales exteriores inalterados. Verificar las huellas del motor y de la marcha de referencia. Las dos inserciones en la copia del motor en memoria sólo recopilan emisiones y candidatos del selector.

Descomponer la energía localizada en fuerzas prescritas, resto, desplazamiento Sx y los dos defectos, conservando los pesos causales y saltos originales. Separar el trabajo del núcleo mediante la norma conjunta, reconstruir carga y fase y localizar el máximo de la cuadratura. Para el cribado con la historia congelada, adelantar el mínimo sólo en las filas anteriores a j=190, usando las energías ya transportadas desde s=0. No se atribuye a otros términos ningún ahorro nuevo: se enciende el mismo mínimo, se integra el ahorro de D y se transporta por la rama de fase registrada sin cambiar Q. Evaluar máximos en todas las celdas del núcleo a los radios, fuerzas y cotas exteriores archivados. Comparar además efectos hipotéticos de reducciones individuales en Sx y en el resto.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/nucleo_s30_20261130/auditar.py
```

Reconstrucción sin calcular: `cat resultado.json.gz.parte* | gzip -dc > resultado.json`; verificar huellas en `RECUPERACION.json`. No se instala un cambio, no se repite un piloto ni se mide transferencia. El objetivo de cruce atribuible de energía y carga por r60 más entrega útil conserva sus requisitos.
