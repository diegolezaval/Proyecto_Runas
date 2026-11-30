# Protocolo · marcha causal con el mínimo de caras desde j=163

Base de esta entrega: `ebe1f823a316bd81ca14701af75de7b6132cec0c`. El cribado de s=30 a historia fija mostró que activar el mínimo de caras en s=20,5 dejaría la cota en 9,894212112e−5 frente a 1e−4. Aquí se recalcula desde s=0, con el selector normal y sin sustituir las entradas por resultados congelados.

Comprobar la huella del motor y la huella del control causal con activación j=190 antes de ejecutar. En una copia en memoria, sustituir sólo el umbral de `candidate_face`. La envolvente de caras sigue siendo el mínimo entre el original y el techo localizado. Los límites de masa conjunta (j=163), piso exterior (j=202), LP certificado (j≥221) y forma mixta (j≥182) se conservan.

Exigir igualdad de las primeras 163 filas y sus detalles contra j=190. En cada candidato comprobar que la aceptación equivale a comparar el máximo entre entrada y punto con sus cinco radios. La siguiente entrada debe coincidir con el punto aceptado. Comprobar márgenes de piso y certificados en las filas con ajuste de masa. Registrar la última fila aceptada, el primer rechazo y sus bandas. Repetir desde un clon limpio para comparar el JSON completo.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/caras_j163_causal_20261130/marchar.py
```

Sin ejecución, concatenar las partes en orden y descomprimir: `cat resultado.json.gz.parte* | gzip -dc > resultado.json`. Verificar las huellas en `RECUPERACION.json`. Sin cambios de M2, W, tolerancias, Jacobiano, fuerza prescrita ni corona. No se abre el piloto ni se mide nueva transferencia útil.
