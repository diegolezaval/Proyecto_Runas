# Contacto interno · energía localizada alrededor del rechazo en s = 31,75

Se reprodujeron las 254 filas en dos clones limpios, con recibos idénticos. El tramo causal sigue acreditado hasta **31,625 de 40**. El ensayo no instala cambios.

## Método

Se ensayaron seis energías positivas localizadas alrededor del bloque r=91,1375 a 92,5625. Cada peso vale uno en su meseta y decae exponencialmente a ambos lados. La tasa se calcula con los flujos radiales del mismo operador. Cada energía se transporta desde j=0 con los saltos archivados. El término prescrito usa norma ponderada, FB usa la menor de sus cotas por dominación de peso y por presupuestos espaciales, Sx usa dominación restringida al soporte de su operador. Se conservan las cotas de posición y velocidad. El cribado no transmite nada al selector.

Se probaron 180 formas puras o combinadas con E2/E3 en collares de 80 y 320 celdas. Se conserva el piso del control medio (0.1699999999); cada forma usa pivotes LDL guardados y contraste independiente por LU. La envolvente toma el mínimo por celda con el control de 60 formas.

| Meseta radial | Decaimiento | Tasa de propagación | Energía local E9 | Fracción de FB | Mejor cota sin envolvente previa (58 celdas) |
|---|---:|---:|---:|---:|---:|
| [90, 94] | 0.15 | 0.0919419937 | 3.377266737e-02 | 99.9906% | 1.041097450e-04 |
| [88, 96] | 0.15 | 0.0919419937 | 3.378205187e-02 | 99.9890% | 1.038395486e-04 |
| [85, 99] | 0.15 | 0.0919419937 | 3.380241759e-02 | 99.9863% | 1.038060406e-04 |
| [90, 94] | 0.25 | 0.153332379 | 3.815921773e-02 | 99.9975% | 1.076130952e-04 |
| [88, 96] | 0.25 | 0.153332379 | 3.815951287e-02 | 99.9968% | 1.071690030e-04 |
| [85, 99] | 0.25 | 0.153332379 | 3.816014120e-02 | 99.9954% | 1.070926996e-04 |

## Resultado

| Magnitud | Control | Con formas localizadas |
|---|---:|---:|
| Cota máxima, banda [60,160) | 1.010502227e-04 | 1.010502227e-04 |
| Celdas medias fuera del límite | 58 | 58 |

Mejoraron 0 celdas del perfil. FB representa entre 99.9863% y 99.9975% del presupuesto transportado de E9. Esta atribución describe la cota, no una medición del campo. El núcleo conserva 1.020941169e-04 con el certificado previo de solapamiento. El límite de ambas bandas es 1e-4. La cota es el resultado de un mayorante numérico con historia fija, no una medición nueva de energía entregada.

Se mantienen M2, W, tolerancias, Jacobiano, fuerza, corona, Θ, M3, main, selector y radios. No se abre el piloto: se sigue exigiendo cruce atribuible simultáneo de E y Q por r60 y entrega útil.

**Siguiente comprobación.** No ampliar otra vez la cuadrícula de pesos a ciegas. Separar en el mismo contacto el solapamiento FB–Sx por subregiones y cuantificar el techo del ahorro antes de una marcha; en la banda media, identificar qué fuentes agotan el presupuesto localizado antes de introducir otra forma.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/energia_local_3175_20261201/cribar.py`

SHA-256 del JSON: `abaa83f383d2d19f6b53c2c930c5bf021d09b930bf81d0ef0809d3479e73c57f`. Concatenar las partes en orden antes de descomprimir con gzip.
