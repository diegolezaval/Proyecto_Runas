# Reproducción

Se necesita una copia científica fijada en `af7a3092b722c00ddb7f4a61d9a211b2c5f729ba`, las ocho partes de τ=600 y los dos adjuntos privados ya entregados:

- `Reserva_cola_pareada_db593dbc`: en la copia de trabajo, usar su directorio extraído en `checkpoints/Reserva/proyector_origen_real_20261208/cola_pareada_20261212/paquete/Reserva_cola_pareada_db593dbc`. El manifiesto publicado en la rama no incluye `ORDEN_DOT.md`; el manifiesto original sí y es el fijado por la entrada nueva. No agregarlo a Git.
- `Reserva_saltos_af7a3092`: el ZIP debe corresponder al SHA-256 `6a1031f3f3dfa8798e3b4d9ecc5b4bcb761b337989b29579a587a0107a14b143`. Extraerlo en otro directorio.

Usar Python 3 con NumPy, SciPy y mpmath, más GCC y libquadmath. No activar `PYTHONOPTIMIZE`. El lanzador ejecuta todas las etapas en serie y limita BLAS y OpenMP a un hilo. No abre una evolución M2. A partir de esta carpeta:

```bash
bash propio/reproducir.sh /ruta/copia-af7a3092 /ruta/ocho-partes /ruta/salida-nueva /ruta/Reserva_saltos_af7a3092
(cd /ruta/salida-nueva && sha256sum -c /ruta/a/esta/carpeta/EVIDENCIA.sha256)
```

La réplica de las 11 salidas del adjunto también se compara en su subcarpeta `adjunto`. Los ficheros temporales de nodos son sólo diagnósticos: no forman parte de la publicación, no sustituyen la amplitud continua encerrada y se vuelven a construir de las ocho partes. `CARTA.json` mide escalas de trabajo, no un error del flujo. El contraste de los nodos y el de la parte de masa no se suman.
