# Protocolo · adelanto causal del mínimo de caras

Origen documental: `9d1e8b3f274b0b693b286bab71b9240ddedeac59`. El diagnóstico a historia congelada dejó el núcleo de s=29,875 en 9,869528798e−5 con activación desde j=190, frente al límite 1e−4. Esta marcha no parte de los presupuestos congelados: comienza desde s=0, recalcula los cinco radios con el selector normal y propaga sólo las emisiones de filas aceptadas.

Se usa el mismo motor archivado con una única sustitución comprobada en memoria: en `candidate_face`, cambiar el umbral de 202 a 190. La cota sigue siendo el mínimo entre las caras originales y γ por la energía localizada con su factor de redondeo. No se cambia la propagación de energía de caras desde el origen. El piso exterior conserva j=202; el ajuste de masa conjunta, j=163; la conversión mixta y el LP con certificado, sus umbrales anteriores.

Se exige igualdad exacta de filas completas y sus detalles en las primeras 190. En toda fila se compara el máximo de entrada y punto con sus cinco radios. Se revisa continuidad exacta entre filas, con márgenes del piso y de los certificados cuando hay un ajuste de masa. El archivo conserva cada decisión y el primer rechazo. El control causal de 239 filas ya se reprodujo íntegro, en dos clones, en el diagnóstico de origen y aquí se verifica su SHA-256.

Desde un clon limpio en la raíz:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/caras_anticipadas_causal_20261129/marchar.py
```

Para recuperar sin ejecutar, concatenar las partes en orden y descomprimir: `cat resultado.json.gz.parte* | gzip -dc > resultado.json`. Comparar las huellas de `RECUPERACION.json`. No se cambia el integrador M2, tolerancias, ventana W, Jacobiano, fuente prescrita ni corona. Esta marcha no mide transferencia útil ni abre el piloto.
