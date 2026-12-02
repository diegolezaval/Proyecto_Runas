# Residuo RK4–Hermite: cota cuadrática con signo

Se compara únicamente el mayorante de residuo sobre la trayectoria de referencia publicada. El [protocolo](PROTOCOLO.md) se fijó antes de calcular. Se conservan separación 80, malla 0,5, paso 0,0005, propagador, traza, controles y presupuestos. No se modifica el integrador ni se lanza piloto.

Para los grados 0, 1 y 2 se conservan los signos celda a celda y se evalúan ambos extremos y, cuando existe en el interior, el vértice $\theta_*=-a_1/(2a_2)$. El valor del polinomio en el vértice se calcula como $a_0-a_1^2/(4a_2)$. Se añade la suma de los módulos de grados 3…9 y la guarda de construcción del residuo que ya usaba el archivo. La aritmética del candidato usa precisión extendida para extremos y vértice, un margen adicional de 64 veces el épsilon de float64 multiplicado por las escalas locales, y un salto de float64 hacia arriba tras convertir. Finalmente se toma el mínimo con la cota publicada. Esto cubre las nuevas operaciones de la comparación; no convierte toda la trayectoria ni la guarda previa en aritmética de intervalos con redondeo dirigido.

## Primer bloque, cargada +π/2

Se verificaron las veinte huellas de los diez pasos (base y tangente). El control reproduce exactamente 9.1996729208e-11; el candidato da 8.1125395417e-12. Descenso 91.182 %, frente al margen fijado 1.0e-22. Ambas cotas se propagaron sobre los mismos valores RK4–Hermite.

## Cuatro casos hasta s=0,4

Se cotejaron 6400 huellas, los diez grados del residuo por campo y los flujos de todos los bloques. Los flujos firmados son idénticos a los archivados, y pasan el prefijo y los controles de energía y carga en las dos superficies. No se relajó el presupuesto ni se usaron sus reservas de preparación finita o discretización espacial.

| Caso | Fase | Posición anterior en s=0,4 | Nueva cota |
|---|---:|---:|---:|
| cargada | +1 | 9.32652820e-04 | 1.20541252e-04 |
| cargada | -1 | 9.11880409e-04 | 1.22454433e-04 |
| gemela | +1 | 1.28060712e-04 | 5.61358794e-05 |
| gemela | -1 | 1.27735184e-04 | 5.61724148e-05 |

Objetivo de la peor cargada ≤8,52e−4: **cumplido** (1.22454433e-04).

| Superficie | Flujo firmado E / Q (saliente) | Cota temporal anterior E / Q | Cota temporal nueva E / Q |
|---|---:|---:|---:|
| Donante r60 | 4.855422e-15 / 4.243244e-15 | 4.557207e-13 / 2.067781e-13 | 3.900927e-14 / 1.769987e-14 |
| Receptora r40 | -1.049705e-19 / -5.888691e-23 | 2.128413e-17 / 7.700026e-18 | 1.798851e-18 / 6.592946e-19 |

Una cota de posición más pequeña no demuestra una descarga. Estos flujos no se distinguen conjuntamente de cero con el mayorante temporal. No se analiza más allá de s=0,4.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/residuo_cuadratico_signado_20261202/contrastar.py
```

Dos clones limpios ejecutados en secuencia produjeron el mismo archivo científico. SHA-256 sin comprimir: `8807f9a4af08dfbde9afaa51abf3f17113d6e8f36325c6584f89e75608cd2e05`. Piloto y automatización permanecen en pausa.
