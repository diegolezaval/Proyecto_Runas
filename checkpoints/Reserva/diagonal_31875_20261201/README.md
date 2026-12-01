# Contacto interno: cota diagonal de transición en s = 31,875

Cota del núcleo de 1.009261059e-04 a 1.002888145e-04 con historia fija. La banda exterior conserva 9.057637299e-05. **El núcleo todavía supera el límite por 2.888144936e-07.** El tramo validado por trayectoria causal sigue en **31,75 de 40**. No se cambió el control ni se instaló el ajuste.

De 65 subintervalos de la trayectoria auxiliar, la cota de la norma de transición se redujo por este mínimo en 65; en 1 la reducción de la última evaluación fue al menos 10 %. El ahorro medio no ponderado fue 4.394062 % y el máximo 10.187406 %. El 10 % sólo es la referencia del cribado hipotético previo, no un criterio de aceptación por fila.

## Certificado

Para cada celda, sea H=(wU)ᵀ(wU) con U la envolvente no negativa ya usada por el refinador y w el mismo peso del núcleo. Para todo z de componentes positivas, se toma gᵢ=(Hz)ᵢ/zᵢ. La diferencia entre la forma diagonal y H se descompone en una suma Hᵢⱼzᵢzⱼ(vᵢ/zᵢ−vⱼ/zⱼ)² sobre i<j, por lo que la diagonal es un mayorante para todo vector admisible. Se ensayan z basado en la caja, z uniforme y z aproximado por iteración de potencias. La positividad y el mismo recinto se mantienen en cada caso.

Con el presupuesto de banda X² y los máximos pᵢ por componente, para cualquier multiplicador t≥0 se acota el residuo de cada celda por Σᵢ(gᵢ−t)₊pᵢ². También sigue vigente el residuo de la cota por celda A·(B−t)₊/B, con A la cota cuadrática de caja y B la cota cuadrática de norma. Se toma el menor de ambos residuos celda por celda antes de sumar y añadir tX². El valor de t sólo selecciona una de estas cotas verificadas. Las sumas y productos no negativos reciben guardas superiores en precisión extendida; se comprueban 576 casos de prueba, además del argumento algebraico. Se minimiza con la cota instalada, se propagan D, Q y β en paralelo y los radios se cotejan contra la entrada anterior y el punto nuevo.

Dos clones limpios reproducen los datos byte por byte. El recibo conserva los hashes del control previo y el cribado de sensibilidad; el script exige que el control de las 255 filas se reproduzca exactamente antes de calcular la conclusión.

**Siguiente comprobación.** No ampliar la cuadrícula de diagonales. Contrastar un dual que conserve el bloque 3×3 de cada celda: mantener el mismo presupuesto, descomponer la caja por componentes y obtener un techo del residuo cuadrático por bloque, con verificación independiente. Conservar el candidato exterior y descartar el cambio si no alcanza la holgura necesaria. No se cambia M2 ni se habilita piloto; el análisis de la cota no acredita transferencia útil por r=60.

## Recuperación

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/diagonal_31875_20261201/cribar.py
sha256sum checkpoints/Reserva/diagonal_31875_20261201/resultado.json
gzip -dc checkpoints/Reserva/diagonal_31875_20261201/resultado.json.gz | sha256sum
```

SHA-256 de ambas vías: `7c6bc7c29102f9b498dfb42c54e0a5d1fafd14d7b9988fffc0e239554ab98f09`. [Recibo](RECUPERACION.json).
