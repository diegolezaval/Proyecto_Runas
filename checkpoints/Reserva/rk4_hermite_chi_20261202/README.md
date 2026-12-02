# Prueba única RK4 + Hermite, base y tangente de χ

Se siguió el [protocolo registrado antes del cálculo](PROTOCOLO.md) en los cuatro casos, a separación 80, malla 0,5 y paso 0,0005. Los bloques contienen diez pasos. Se verificaron primero los cuatro casos en cada bloque antes de intentar el siguiente. No se ejecutó el piloto ni se reactivó la automatización.

## Verificación

El flujo firmado es el contraste de la parte impar en fase, cargada menos gemela, con la orientación saliente en ambas superficies. Se evalúa en la misma traza cúbica de 512 nodos del archivo. Cada paso se reconstruye con las dos posiciones y velocidades RK4 mediante Hermite cúbico; Gauss 4 integra el flujo polinómico de grado a lo sumo seis. Para cada uno de los seis campos canónicos, se forman **todos** los coeficientes de grado 0 a 9 de la ecuación residual. Los de grado 0 y 1 no se anulan por construcción. El archivo conserva los máximos de cada grado y campo por bloque y huellas de los coeficientes con su signo por paso; el código permite regenerar los campos completos y se comprueban todos los grados contra álgebra NumPy independiente en una caja pequeña. No se guardan cientos de gigabytes de matrices de coeficientes. El extractor `exportar_coeficientes.py gota_a010 1 80 paso80.npy` recupera el tensor firmado completo de un paso y exige coincidencia de su huella archivada.

El mayorante usa la suma puntual de módulos de los coeficientes, más una guarda basada en las escalas locales, y su envolvente en los diez pasos. La comparación preserva las masas con signo. La convolución positiva en la malla completa incorpora, sin reinicio, todas las fuentes acotadas de los bloques anteriores y el acoplamiento base–tangente. Un control compara la suma histórica acelerada con la suma directa; un control de osciladores manufacturados contrasta seno, coseno, acoplamiento y forzante. El término nuevo se calcula además con historia nula. Para desglosar el presupuesto, se asigna a historia la diferencia entre el estado mayorado total y el nuevo. Es una asignación dentro del mayorante conjunto, no una cota autónoma de una marcha sólo heredada. La cota total incluye los cruces; no se restan del error admisible. Las cotas siguen siendo semidiscretas y se evalúan sin redondeo dirigido.

## Resultado

Último bloque aceptado: **s=0.400**. Último bloque calculado: **s=0.400**, motivo de parada: **máximo autorizado**.

El control del prefijo s=0,04 pasó en los cuatro casos. Máxima diferencia absoluta con el RK4 archivado al mismo paso: 3.8159115e-25 / 4.4280803e-26 en r60 y 5.4424229e-28 / 8.3929112e-32 en r40 (E / Q).

| Superficie | Flujo firmado acreditado (E / Q) | Cota temporal acumulada (E / Q) | Margen temporal restante (E / Q) |
|---|---:|---:|---:|
| Donante r60 | 4.8554221e-15 / 4.2432438e-15 | 4.5572072e-13 / 2.0677815e-13 | 8.3206730e-08 / 9.2381083e-08 |
| Receptora r40 | -1.0497046e-19 / -5.8886910e-23 | 2.1284130e-17 / 7.7000264e-18 | 8.3207185e-08 / 9.2381289e-08 |

La envolvente máxima de posición de base en los bloques aceptados fue 9.3265282e-04 frente al límite 1e−3. Que sobre margen en las trazas no demuestra que pueda sostenerse ese tubo después del último bloque. Los flujos firmados de las dos superficies no se distinguen de cero con estas cotas.

Aporte de error del último bloque calculado **solamente** (E / Q); no se confunde con el acumulado:

| Superficie | Heredado | Defecto nuevo | Cruces | Total añadido al integral |
|---|---:|---:|---:|---:|
| r60 | 2.3095118e-14 / 1.2388722e-14 | 4.6914505e-18 / 6.1680508e-20 | 9.0171904e-22 / 1.0307013e-25 | 2.3099810e-14 / 1.2388783e-14 |
| r40 | 9.6453739e-19 / 4.1123487e-19 | 3.3462167e-22 / 3.8744473e-25 | 1.4090660e-22 / 1.1030812e-29 | 9.6501292e-19 / 4.1123526e-19 |

Dimensiones separadas de coste, suma de cuatro casos y de todos los bloques intentados:

| Ejecución | RK4 (segundos) | Verificación y trazas (segundos) |
|---|---:|---:|
| Primaria | 203.028 | 1164.252 |
| Réplica limpia | 213.988 | 1208.080 |

El presupuesto temporal es 50 % de los límites E 1,66414371e−7 / Q 1,84762579e−7, es decir, E 8,32071855e−8 / Q 9,23812895e−8 por superficie. El otro 50 % se reserva a partes iguales para preparación finita y error espacial: E 4,160359275e−8 / Q 4,619064475e−8 **para cada partida**. Son reservas, no pruebas de que esas partidas quepan. Para un eventual bloque futuro, la suma de la traza de error que recibe, lo que añade y sus cruces tendría que estar por debajo del margen de la tabla en ambos canales y superficies, **además** de mantener el tubo; margen de flujo no equivale a un tubo acreditado. No se propone ni ejecuta otro bloque.

No se utiliza la tasa global 791,73, no se extrapola al continuo ni al horizonte de descarga. El piloto sigue en espera hasta una predicción conjunta atribuible en r60 por encima del error y con entrega útil.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/rk4_hermite_chi_20261202/ejecutar.py
```

Dos clones limpios, uno después del otro, produjeron datos científicos idénticos. SHA-256 de `resultado.json` sin comprimir: `126d348776f6d9c744d150df2146d48f144c37e41c92c775871862f372db4ac2`. Los tiempos, que dependen del sistema, se guardan aparte de los datos reproducibles.
