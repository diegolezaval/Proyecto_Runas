# Borde superior abierto: prolongación, salto y primer momento

**Versión corregida.** El enlace radial simétrico incluía una omisión en `f5da9616`. Este informe y las tablas enlazadas lo sustituyen. [Fe de erratas y comprobaciones](FE_DE_ERRATAS.md).

**Dictamen: indeterminado para el presupuesto.** Validé la salida del semieje y la prolongación geométrica completa del proyector. En el extremo superior, la parte continua tiene las normas fraccionarias necesarias con la descomposición firmada de `d40526d`. La cota numérica obtenida para su primer momento es demasiado amplia y el cruce con los modos acumulados sigue sin cota para todo corte final. **No se demostró divergencia del flujo firmado.**

## Controles reproducidos

- A λ=6400 y z=−0,9999999999980490, la suma de la cola j≥2480 es **17,41985258561611449633938…**, con concordancia de la recurrencia FV transformada por Euler y de la función hipergeométrica. Se calcula la cola desde j=2480, no la suma desde el origen. También quedaron incluidos el otro brazo geométrico, el tramo interior, el collar y la prolongación impar. Este control opera en los parámetros geométricos congelados.
- Para el semieje, con J=ceil(16/k)+1, el disco de Volterra encierra la salida sin pared: S<0,083334. Se controla la derivada de la salida por sumación por partes de su fase. La vía que toma el módulo de todos los términos antes de derivar falla porque Σ j|b_j| diverge; no es un fallo de la salida ni del flujo.
- En el arco de trabajo (0<k≤2×10⁻⁴) certificamos |Im D|≥**1,85 k**; para k≤10⁻⁶ se dispone además de |D|>**2,6×10⁻⁵**. El control independiente tridiagonal y el valor plano de referencia quedaron dentro de los recintos evaluados con ambas prolongaciones. No se usó la diferencia entre dos cierres finitos como cota del semieje.

## Dos hojas, dos pulsos y todas las bandas del extremo

[RESULTADO.json](RESULTADO.json) contiene seis evaluaciones puntuales de las dos hojas de cada cara, con fase, para Φ y χ, ambos signos y ambos pulsos. También contiene el salto tras separar los polos del lector, X, v, d y su velocidad, además de recintos conjuntos de Weyl, proyecciones y sus derivadas k∂_k. Incluye el prefijo desde cada lanzamiento y su derivada angular, contando una sola vez el empalme de la adelantada; no toma sólo el salto del resolvente físico. Las bandas en **ángulo temporal de Verlet** tienen recintos de amplitud y derivada en [COBERTURA.json](COBERTURA.json). La tabla finita se combina con una envolvente de todas las bandas x∈[2^(-n-1)x₀,2^(-n)x₀], con n≥0 y x₀=6×10⁻¹⁵ rad. No son exponentes ajustados a las seis muestras ni a los tres bloques reservados.

Para el continuo, la envolvente da X,v=O(1) y d,δ_t d=O(√x), también al aplicar x∂_x. Ello basta para H^(1/4) y H^(3/4), respectivamente. Conserva la diferencia temporal del flujo de energía de la parte con relación real κ entre caras y la cancelación de su carga propia. Se conserva el término de borde ponderado para cortes arbitrarios; para el continuo **consigo mismo** se demuestra que su extremo final tiende a cero, no que se pueda omitir en cualquier corte. [Demostración y constantes](PRUEBA.md).

## Primera desigualdad que no cierra

El criterio práctico falla **ya para la contribución oblicua del continuo en el último intervalo angular**, antes de añadir los modos. La suma de los dos límites superiores que arroja la envolvente es del orden de **1,6×10¹⁹³ E·τ**, frente a **6,74×10⁻⁶ E·τ compartidos**. Esa cifra enorme es un límite del método, **no** una estimación del flujo. Procede de combinar a módulo separado los dos Green (y en particular la derivada del cociente de Weyl) con los momentos absolutos de las prolongaciones geométricas. Tampoco sirve sustituir esa envolvente por los valores centrales de las muestras. El mayorante oblicuo decrece sólo como √x₀ al encoger ese corte: reducirlo a fuerza de partir bandas dejaría más de 1.300 bandas adicionales por certificar antes de que el mismo mayorante terminal cupiera. La prioridad es estrechar las constantes, no aumentar la resolución de esta cota absoluta.

Para el cruce con los modos acumulados queda otra desigualdad independiente: faltan los **pesos modales según la distancia al borde** y el control de la suma ponderada para cortes finales ordinarios. El denominador angular del cruce es de orden (g+x)² si g es la distancia del modo al borde; la suma hasta N contiene además un extremo proporcional a N/(1−exp(i(g+x))). El control modal uniforme de `d40526d` no acota ninguna de esas contribuciones al acumularse g→0. No se asignó ese término a cero ni se sustituyó por un límite de Abel.

El cálculo que reduciría ambas incertidumbres es encerrar **el cociente normalizado de Weyl y su derivada junto con las funcionales proyectadas**, manteniendo su fase (incluida la cancelación alternada) en el empalme entre la región de Euler y la región saliente. Separar después los pesos puntuales por su separación angular, y aplicar la suma finita con el extremo explícito al cruce. Aumentar sólo el radio o prolongar sólo la evolución no prueba esas desigualdades.

Los tres bloques reservados de τ=600…900 se mantuvieron al margen de las constantes; [CONTROL.json](CONTROL.json) conserva su contraste independiente de la identidad de flujo finita. No validan un presupuesto infinito. No se abrió el resto de la banda para certificar la misión ni se cargó ningún remanente a la fuerza futura, sus cruces o el error del lector.

## Reproducción

Un trabajador, **0 pasos nuevos de M2**, sin pared en el modelo certificado. El cálculo usa las retomas verificadas de τ=600 y se repite desde los ocho ZIP, con cotejo de huellas internas. Las energías propias de corte siguen siendo ≈0,3380170245701 y 0,3380170249188 para original y adelantada; la corrección de centroide usaría cada energía por separado, no el promedio. No se declara aquí ningún centroide nuevo ni un remanente certificado.

[Protocolo](METODO.md) · [Recibo](RECIBO.json) · [Reproducción](reproducir.sh). Las donantes, el piloto y la automatización siguen en pausa.
