# Contacto interno · caja física y Gram de Sx en s = 31,625

Se repitieron las 253 filas de control hasta el primer rechazo en dos clones limpios. El JSON del diagnóstico de Gram publicado se obtuvo byte por byte. El tramo causal validado sigue en **s = 31,5 de 40**. El núcleo no pasa. No se instala el cambio.

Se construyen los límites por componente desde los radios archivados, las cotas de núcleo y transición y el mismo cambio a coordenadas canónicas que usa el refinador de realimentación. Aplicar los valores absolutos del operador firmado y el peso de caras da un techo para cada coordenada de salida. La reconstrucción de la caja se hace para el candidato de cada fila, no a partir de un único estado representativo.

El certificado de Gram se combina con la caja sin descontar una estimación de error. Para pesos diagonales 0 ≤ wᵢ ≤ 1 se separan la contribución ponderada por 1−w y la acotada por ∑ wᵢ bᵢ². La primera conserva el mismo presupuesto conjunto D, con transformaciones de amplitud/fase, una guarda espectral y el dual cuadrático. Se proponen 3 perfiles a partir del testigo aproximado de la primera fila observada; los límites de caja se recalculan en todas las filas. Coordenadas inicialmente por fuera en el testigo aproximado de amplitud/fase: 0/0 (máximos relativos 0,901 y 0,650); el testigo sólo guía la selección, no es el certificado.

En **0 de 96** emisiones la caja o el híbrido mejoran el Gram publicado. Se conserva el mínimo con todas las cotas previas, sin sumar ahorros alternativos. Se propaga ese único descuento por emisión con el mismo historial y saltos. El mejor valor nuclear es **1.029958399e-04** frente a 10⁻⁴; el control con Gram solo queda en **1.029958399e-04**.

| Inicio FB | Ventana | Conversión | Recorte ponderado de Sx | Cota nuclear | ¿Pasa? |
|---:|---:|:---|---:|---:|:---:|
| 209 | 32 | gram | 1.95036 % | 1.035782122e-04 | No |
| 209 | 64 | gram | 1.94018 % | 1.032280923e-04 | No |
| 209 | 96 | gram | 1.94169 % | 1.031154262e-04 | No |
| 209 | 32 | caja | 1.95036 % | 1.035782122e-04 | No |
| 209 | 64 | caja | 1.94018 % | 1.032280923e-04 | No |
| 209 | 96 | caja | 1.94169 % | 1.031154262e-04 | No |
| 209 | 32 | hibrido | 1.95036 % | 1.035782122e-04 | No |
| 209 | 64 | hibrido | 1.94018 % | 1.032280923e-04 | No |
| 209 | 96 | hibrido | 1.94169 % | 1.031154262e-04 | No |
| 185 | 32 | gram | 1.95036 % | 1.034586070e-04 | No |
| 185 | 64 | gram | 1.94018 % | 1.031085013e-04 | No |
| 185 | 96 | gram | 1.94169 % | 1.029958399e-04 | No |
| 185 | 32 | caja | 1.95036 % | 1.034586070e-04 | No |
| 185 | 64 | caja | 1.94018 % | 1.031085013e-04 | No |
| 185 | 96 | caja | 1.94169 % | 1.029958399e-04 | No |
| 185 | 32 | hibrido | 1.95036 % | 1.034586070e-04 | No |
| 185 | 64 | hibrido | 1.94018 % | 1.031085013e-04 | No |
| 185 | 96 | hibrido | 1.94169 % | 1.029958399e-04 | No |

La prueba no cambia radios, selector, marcha M2, W, tolerancias, Jacobiano, fuerza, corona, Θ, M3 ni main. No autoriza piloto sin cruce atribuible de E y Q por r60 y entrega útil.

**Siguiente comprobación del mismo contacto.** No prolongar las ventanas de este certificado. Separar y cuantificar en la trayectoria congelada los términos que llegan al presupuesto nuclear D, en particular el acoplamiento del trabajo de caras con la parte de transición y el residuo. Contrastar un mayorante conjunto con esa geometría antes de otra marcha.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/sx_caja_31625_20261201/cribar.py`

SHA-256 del JSON: `52e0f1eca96e2eaea8f8747701b595651f92cd506d45feb255a6f124a635829e`. Las partes, en orden, se concatenan antes de descomprimir con gzip.
