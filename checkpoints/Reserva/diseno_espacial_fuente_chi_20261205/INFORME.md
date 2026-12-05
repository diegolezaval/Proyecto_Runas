# Reserva, paso 3 · sensibilidad espacial de la fuente neutra lenta

[Prerregistro](PRERREGISTRO.md) · [Resultados](RESULTADO.json) · [Sensibilidad por radio](SENSIBILIDAD_POR_RADIO.csv) · [Recibo](RECIBO.json) · [Control temporal publicado](../exploracion_descarga_radial_20261205/INFORME.md)

## Método y alcance

Se conservaron las preparaciones históricas en τ300, R512, h=0,025, dt=0,001, la fuente neutra lenta en χ (la temporal de 0,4 durante 32) y la media trapezoidal de acumulados con signo en la ventana 200…240. El perfil nominal p₀ es cos⁴(πr/12) dentro de r<6. Los gradientes se calculan con respecto a p en **todo r<40** y para cada donante por separado. Para intensidades comparables se fija la norma de volumen FV ||p||≤||p₀||≈1,62758; se exige |p|≤1, trabajo firmado dentro del 5 % del nominal por donante y los techos originales de trabajo firmado y positivo. La fuente no aporta carga directamente.

El adjunto discreto usa la forma de patada y deriva de Verlet, con velocidad de cara reconstruida en el nodo. Propaga hacia atrás los pesos de toda la ventana de **flujos acumulados**, no sólo los de una señal instantánea. Diferencia FE y FQ en ambas caras y por separado el trabajo efectivo W, calculado con la fuente media de los extremos por el cambio de χ en el paso. Para E se toma FE−W en cada donante antes de calcular la ventaja D. La sensibilidad del cambio de inventario diferencial en la corona es g_D40−g_D60; no se confunde con una fuente situada en la corona. La fuerza, el borde y los flujos FV originales se conservan.

Se guardaron puntos de reinicio cada 1 unidad; los bloques se reprodujeron desde ellos guardando campos completos y sólo las velocidades de cara entre puntos. En cada bloque se exigió igualdad exacta de campos y velocidades completos en el siguiente punto. Las series apagadas y la señal histórica ya medida se reutilizan por huellas. No se ensaya ningún perfil espacial nuevo para ajustar el gradiente.

## Verificación sobre la señal original

En las dos ramas se reprodujeron exactamente las 241 filas comparadas de flujos acumulados, trabajo firmado e inventarios del ensayo finito original. Su W es 2,20226×10⁻⁶ para la cargada y 2,20244×10⁻⁶ para la gemela; los W positivos por paso publicados son 2,24780×10⁻⁶ y 2,24787×10⁻⁶. La contracción de cada adjunto con p₀ se comparó con una propagación tangente independiente en ese sentido: máximo desacuerdo 5,56×10⁻¹⁸ en los cinco observables de ambas donantes. El desacuerdo máximo al contrastar las contracciones con la pendiente del barrido temporal archivado fue 1,91×10⁻¹⁰; ese barrido es sólo una comprobación de escala.

Como prueba de curvatura disponible, se extrapoló la aproximación afín desde p₀ hacia p₀/2 y se comparó con la rama pequeña previamente medida. En r60 el error residual de la **ventaja** fue 7,96×10⁻¹² E y 7,57×10⁻¹² Q. En cambio, el de la **salida propia** de las dos donantes ronda 1,23×10⁻⁶ E y 1,36×10⁻⁶ Q. Por tanto la linealización no basta para estimar la salida propia finita, y el buen residual diferencial en esa única dirección de escala no acota el resto al cambiar espacialmente el soporte.

## Límite medido: r40 sigue siendo el cuello de botella

Cada columna da un superior para el **modelo afín**, optimizando cada componente por separado, no una salida realizable simultánea ni una cota no lineal. Con gradiente por celda gᵢ=∂Y/∂pᵢ, su norma dual es ||g/√w||. Para igual intensidad, Y(p)≤Y₀−g·p₀+||p₀||·||g/√w|| en el modelo afín. La columna más generosa ya omite el presupuesto de trabajo, el límite puntual y la necesidad de una misma señal para todos los observables. La columna con trabajo añade la banda relativa por rama al modelo (sigue relajando la condición sobre trabajo positivo por paso).

| Ventaja | Nominal | Superior local, ||p−p₀||≤0,25||p₀|| | Superior con igual intensidad, sin restricción de trabajo | Superior afín con trabajo firmado comparable |
|---|---:|---:|---:|---:|
| E en r40 | +1,977×10⁻⁹ | 4,104×10⁻⁹ | 8,523×10⁻⁹ | 3,938×10⁻⁹ |
| Q en r40 | +1,684×10⁻⁹ | 3,408×10⁻⁹ | 6,909×10⁻⁹ | 3,133×10⁻⁹ |
| E en r60 | +3,506×10⁻⁸ | 5,957×10⁻⁸ | 9,801×10⁻⁸ | 4,880×10⁻⁸ |
| Q en r60 | +3,438×10⁻⁸ | 5,838×10⁻⁸ | 9,594×10⁻⁸ | 4,779×10⁻⁸ |

Aun sin imponer trabajo, en r40 se llega como máximo al 0,512 % del mínimo de E y al 0,374 % del de Q dentro de este modelo; en r60 al 5,89 % y 5,19 %. Todo queda por debajo de los mínimos 1,66414371×10⁻⁶ E y 1,84762579×10⁻⁶ Q, **antes** de restar el margen 3U. No se identifica una sola señal elegible ni se calcula un 3U espacial o del continuo que esta exploración no mide.

El gradiente diferencial de r60 tiene una norma dual 11,5 veces mayor que el de r40 en E y 13,9 veces mayor en Q. La mayor fracción de norma dual cuadrada de r40 corresponde a **fuente** en 6≤r<12 (63,1 % E / 61,9 % Q), no al soporte original. Eso no equivale a energía extraída en ese anillo. El gradiente de la **corona** tiene norma del 92,2 % y 93,3 % de la del gradiente de r60, respectivamente. En la bola local registrada, hasta los límites superiores del cambio diferencial de inventario de corona siguen negativos (−1,05×10⁻⁸ E y −1,03×10⁻⁸ Q). El balance sigue favoreciendo una explicación por inventario de corona, no por una ventaja nuclear a escala de misión.

**Cierre.** No se seleccionó ni se probó ningún perfil espacial nuevo a amplitud finita. Sigue indeterminado si una redistribución fuertemente no lineal, fuera del control de aproximación disponible, o un mecanismo de lectura distinto podría producir una ventaja nuclear. El resultado no descarta toda manipulación de la fuente. Piloto, captura, recarga y automatización siguen en pausa.

## Coste y reproducción

Dos reproducciones de la trayectoria nominal con tangente y dos relecturas por bloques con adjunto, en serie. Adquisición y cálculo: 1002,38 s; memoria de campos dentro de un bloque ≈492 MB más adjuntos, velocidades de cara y puntos almacenados localmente. Los dos archivos de lectura se reprodujeron byte a byte desde copia limpia en 0,61 s, sin repetir las trayectorias. Se publican el resumen y las normas e integrales por franja radial de 1 unidad; los puntos, gradientes nativos y campos se conservan en local.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python medir.py RAIZ_REPO DATOS_TEMPORALES_PREVIOS ADQUISICION_NUEVA
OPENBLAS_NUM_THREADS=1 python analizar.py RAIZ_REPO DATOS_TEMPORALES_PREVIOS ADQUISICION LECTURA_NUEVA
```
