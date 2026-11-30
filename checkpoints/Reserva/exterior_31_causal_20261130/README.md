# Contacto interno · marcha causal hasta s = 31,0

La marcha desde cero, con el selector normal, valida **31,0 de 40**. En s = 31 pasan las cinco bandas. La cota exterior puntual es **7,471738698e-05**, y el control contando la entrada queda en **9,714873845e-05**, 2,85 % por debajo del radio elegido. El primer rechazo ocurre en **s = 31,125**: núcleo 1,011350582e-04 frente a 1,000000000e-04.

| s | Núcleo | [60,160) | Exterior | Resultado |
| --- | ---: | ---: | ---: | --- |
| 30,875 | 8,859338303e-05 | 8,847815187e-05 | 9,714873845e-05 | Pasa |
| 31,0 | 9,461977095e-05 | 9,384825141e-05 | 9,714873845e-05 | Pasa |
| 31,125 | 1,011350582e-04 | 9,961042935e-05 | 7,947714765e-05 | Falla: núcleo |

Se conservan **247 filas iniciales**, sus detalles y los registros anteriores E8 y de transporte de caras exactamente iguales al control. Desde j = 247 se añade al mínimo por celda la forma E6 pura (collar FV de 320 celdas) y la meseta exterior [206,250] con caída 0,15 y coeficiente 16. La nueva energía se propaga desde j = 0 con su propio peso, fuentes y saltos. El presupuesto de realimentación nunca usa el objetivo no certificado del LP: se verifica el dual o se conserva la cota previa. Sólo las filas aceptadas confirman una emisión. Los radios se eligen en marcha, no se fijan por el cribado. En s = 31, coinciden con los de la fila congelada.

Próxima comprobación del mismo contacto: mantener las garantías intermedia y exterior. Reproducir el rechazo del núcleo a la misma entrada y radios y separar D, Q y β; identificar qué fuente domina y cuánto recorte verificable necesita antes de otra marcha. No cambiar M2, W, tolerancias, Jacobiano, fuerza o corona ni habilitar piloto sin cruce atribuible por r60 y entrega útil.

## Reproducción

En un clon limpio, desde este directorio:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python marchar.py
cat resultado.json.gz.parte* | gzip -dc | cmp - resultado.json
```

Dos clones limpios reprodujeron el mismo resultado byte por byte. [Recibo de recuperación](RECUPERACION.json).
