# Contacto interno · Gram firmado de Sx en s = 31,625

Se reprodujeron en dos clones limpios las 253 filas del diagnóstico anterior, con salida del control idéntica al JSON publicado. El núcleo sigue fuera de cota. No se instala este método ni las formas espaciales. El último tramo causal acreditado permanece en **s = 31,5 de 40**.

Se aplica el peso de caras 0,25/0,25 al operador firmado completo. Se conservan las entradas reales de acoplamiento entre amplitudes y el bloque de fase proyectado fuera del modo nulo. Los términos de cruce fase–amplitud producidos al redondear se cubren con una cota de norma separada. Se construye la matriz de Gram de salida mediante los resolventes de amplitud y de fase. Se comprueban sus residuos, la cota superior del mayor valor propio por Cholesky y el dual cuadrático con un presupuesto D común. Carga y fase se incluyen como vectores afines, con sus signos libres; los dos bloques de salida son disjuntos. Para cada multiplicador μ se verifica la cota de las resoluciones mediante el residuo y el margen μ−λ. Los ensayos de vectores duales (propio máximo, dirección del desplazamiento y muestra reproducible) alcanzaron a lo sumo 0.9987967 veces la cota. Este contraste no sustituye el certificado.

En **96 de 96 emisiones** el candidato mejora la cota actual. Se transporta sólo el recorte positivo, con los mismos saltos, antes de recalcular trabajo y fase. Se prueban por separado el FB vigente y el FB temprano ya certificado; no se alteran entradas, radios ni la marcha de control.

| Inicio FB | Ventana Sx | Recorte ponderado | Cota nuclear | Pasa con entrada |
|---:|---:|---:|---:|:---:|
| 209 | 0 | 0.00000 % | 1.040289225e-04 | No |
| 209 | 8 | 1.93276 % | 1.039728438e-04 | No |
| 209 | 16 | 1.95001 % | 1.038557129e-04 | No |
| 209 | 32 | 1.95036 % | 1.035782122e-04 | No |
| 209 | 64 | 1.94018 % | 1.032280923e-04 | No |
| 209 | 96 | 1.94169 % | 1.031154262e-04 | No |
| 185 | 0 | 0.00000 % | 1.039092965e-04 | No |
| 185 | 8 | 1.93276 % | 1.038532207e-04 | No |
| 185 | 16 | 1.95001 % | 1.037360955e-04 | No |
| 185 | 32 | 1.95036 % | 1.034586070e-04 | No |
| 185 | 64 | 1.94018 % | 1.031085013e-04 | No |
| 185 | 96 | 1.94169 % | 1.029958399e-04 | No |

En el mejor escenario la cota nuclear puntual es **1.029958399e-04** frente a 10⁻⁴. La banda media y el exterior retienen los candidatos mínimos del cribado anterior. No es una medición de transferencia. Se preservan M2, W, tolerancias, Jacobiano, fuerza, corona, Θ, M3, main y el requisito de cruce atribuible de E y Q por r60 con entrega útil.

**Siguiente comprobación del mismo contacto.** Comprobar un mayorante acoplado para la aportación de Sx a D que use el solapamiento del modo dominante con el funcional de caras. No sustituirlo por más recortes de ventanas del mismo certificado. Mantener la puerta del piloto.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/sx_gram_31625_20261201/cribar.py`

SHA-256 del JSON: `c0d2c97b7123ce22c4ecdadcafee788501302da6ff31e609379a829ec00893df`. Las partes se concatenan en orden y se descomprimen con gzip.
