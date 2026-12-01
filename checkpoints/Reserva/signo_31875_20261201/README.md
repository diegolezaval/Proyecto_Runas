# Contacto interno: Jacobiano intervalar firmado en s = 31,875

Cota del núcleo de 1.002853400e-04 a 1.002853236e-04; exterior 9.057637299e-05. El término firmado gana en 8 de 65 subintervalos frente al mínimo no firmado en la misma entrada. **El núcleo todavía excede el límite por 2.853236231e-07.** Sigue acreditado **31,75 de 40**. No se aplica el candidato al selector y no se habilita piloto.

## Qué se comprobó

Se reconstruye para cada celda la misma matriz central C y el mismo radio de error R del recinto de la marcha; la igualdad con la envolvente no firmada `abs(C)+R` se comprueba en todas las llamadas. Para un vector x de magnitudes v y signos s, cada fila está acotada por `abs(Cx)+Rv`. Para acotar su norma se maximiza sobre los signos de salida t; se prueban 32 pares (s,t), ya que invertir s y t simultáneamente conserva el producto de signos. No se supone que el Jacobiano verdadero pueda tomar todos los extremos de su intervalo de forma independiente.

Para cada par se forma el Gram de la matriz firmada con el mismo peso radial. El margen de redondeo se calcula con una cota de las magnitudes de las sumas antes de cancelar; se sustituyen por cero únicamente las entradas negativas de ese Gram superior, lo que no lo reduce sobre v≥0. Se combina el residuo dual de una diagonal mayorante con el de la caja por celda, se toma el máximo por celda sobre los 32 patrones y se suma con el mismo presupuesto cuadrático. El mínimo con los certificados anteriores conserva la validez. 1536 vectores de contraste comparan el cálculo con el supremo del intervalo para cada vector fijo.

El cálculo conserva los 255 registros y presupuestos del control; las cotas alternativas se propagan sólo en paralelo. El punto de comparación de cada banda sigue siendo el máximo de la entrada anterior y la cota nueva frente al radio archivado.

**Siguiente comprobación.** Cerrar la secuencia de refinamientos locales de esta cota de transición: no se justifica repetir la misma familia para pasar el umbral. Conservar el último tramo acreditado, el candidato exterior y el resultado negativo. Avisar antes de abrir una tarea distinta; la próxima tarea es cribar el contacto con el mediador χ preparado antes del solapamiento, en lugar de iniciar con su desajuste libre. Antes de una evolución, comprobar en archivos qué falta del contraste, presupuestar el trabajo de preparación y preregistrar controles cargada/gemela, fases opuestas y referencia sin preparación; conservar los mismos umbrales y r60. Sin cambios en M2, recintos, tolerancias ni la puerta de cruce atribuible y entrega útil por r=60.

## Recuperación

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/signo_31875_20261201/cribar.py
sha256sum checkpoints/Reserva/signo_31875_20261201/resultado.json
gzip -dc checkpoints/Reserva/signo_31875_20261201/resultado.json.gz | sha256sum
```

Dos clones limpios dan los mismos bytes: `d54e09e71507464dd3598236fc9432d4fd99d18359c171204ab8a7506e1b4282`. [Recibo](RECUPERACION.json).
