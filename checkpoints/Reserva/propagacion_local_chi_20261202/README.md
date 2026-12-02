# Propagación local del error de χ hasta las esferas

Se comprueba cuánto puede cambiar la lectura de las dos esferas por usar la [referencia cúbica](../referencia_variable_chi_20261201/README.md) en vez de la solución del sistema semidiscreto de base más tangente. Se conservan las 16 configuraciones, los 4 contrastes, las mallas y cajas anteriores, y se evalúan las cuatro ventanas cortas hasta $s=0,04$. No se integra M2, no se cambia la geometría y no se atribuye al error ninguna entrega física.

## Mayorante y validación

Sean $R,r$ los defectos de base y tangente, $e$ el error de base y $z$ el error tangente, ambos con posición y velocidad de error iniciales nulas. Sobre el tubo $|e|_2\leq 10^{-3}$ por celda, se usa la norma de Frobenius del Hessiano $H$ y de su derivada espacial **en variables de campo** (no derivada en coordenadas físicas), acotadas por sus fórmulas polinómicas en valores absolutos de componentes. Con $A=|L|+\operatorname{diag}(\sup\|H\|_F)$, el error de base admite una envolvente escalar por celda construida para $\rho=\sup|R|_2$; para la tangente se usa $\rho=\sup|r|_2 + \sup\|DH\|_F\sup|x_{\rm ref}|_2\,\bar e$. El sumando añadido transforma error de base en fuerza de error tangente. El módulo de $L$ es entrada a entrada en el laplaciano FV, no la aplicación $|Lu|$.

Para una entrada fija $\rho\geq0$, se acumulan $A^k\rho\,t^{2k+2}/(2k+2)!$ y $A^k\rho\,t^{2k+1}/(2k+1)!$ para posición y velocidad. Se mayoran las colas con la norma de fila de $A$ y un cociente decreciente. La desigualdad estricta $\max \bar e<10^{-3}$ cierra el tubo por continuidad. El operador positivo se contrasta entrada por entrada en una caja diminuta, y una solución forzada de esa caja obtenida con una exponencial densa se mantiene bajo los dos mayorantes.

Se aplican el valor absoluto entrada a entrada del interpolante y el de su derivada normal a las envolventes por celda; los productos de energía y carga se acotan por desigualdad triangular antes de sumar los 512 pesos angulares positivos. Para el integral temporal se multiplica un límite uniforme por la duración. El contraste suma los límites de sus cuatro integrantes con sus pesos absolutos. El cálculo de base aislada conserva el acoplamiento inducido hacia la tangente; el directo de tangente no incluye el de base. La columna conjunta no es una suma exacta de esas dos columnas, porque incluye productos de errores.

## Resultado

En cada celda de la tabla se da el máximo sobre los cuatro contrastes como E / Q. El mayorante es para la **lectura numérica fija** sobre la **malla** y sólo para el error temporal de la referencia; las desigualdades se derivan en aritmética exacta y se evalúan sin redondeo dirigido.

| Ventana | Superficie | Cota conjunta | Sólo base, incluido su acoplamiento | Sólo residuo directo tangente |
|---:|---|---:|---:|---:|
| 0.005 | donante r60 | 1.226769e-12 / 2.085609e-14 | 4.329740e-19 / 1.280795e-21 | 1.226769e-12 / 2.085609e-14 |
| 0.005 | receptora r40 | 1.680355e-14 / 9.737035e-17 | 2.432939e-20 / 1.708991e-22 | 1.680352e-14 / 9.737017e-17 |
| 0.01 | donante r60 | 2.252839e-11 / 7.140320e-13 | 1.094312e-17 / 5.848136e-20 | 2.252837e-11 / 7.140319e-13 |
| 0.01 | receptora r40 | 3.122196e-13 / 3.380860e-15 | 9.117809e-19 / 8.673363e-21 | 3.122180e-13 / 3.380848e-15 |
| 0.02 | donante r60 | 5.720629e-10 / 2.938877e-11 | 5.684413e-16 / 4.814828e-18 | 5.720589e-10 / 2.938873e-11 |
| 0.02 | receptora r40 | 8.129332e-12 / 1.431446e-13 | 6.991995e-17 / 8.526399e-19 | 8.128824e-12 / 1.431404e-13 |
| 0.04 | donante r60 | 3.568341e-08 / 2.291971e-09 | 1.028744e-13 / 1.171626e-15 | 3.567529e-08 / 2.291892e-09 |
| 0.04 | receptora r40 | 5.364146e-10 / 1.182726e-11 | 1.499492e-14 / 2.630353e-16 | 5.349934e-10 / 1.181346e-11 |

Con $s=0,04$, el error máximo de posición de base en los casos es 1.3518969e-04, dentro del tubo. El máximo de cola usado en velocidad es 8.4287006e-58. Los máximos de flujo de la referencia de la ronda previa fueron 6.182518e-15 / 5.786244e-17 en donante y 5.822889e-19 / 6.624295e-20 en receptora. Para juzgar el alcance del resultado hay que considerar la combinación de ese flujo numérico y su error, no usar el tamaño del residuo bruto en los núcleos ni el signo de su proyección.

Este cálculo no incluye el error espacial de la esfera, de la malla ni el resto no lineal para una preparación de amplitud finita. Tampoco puede extenderse a $s=4$ ni a la ventana de la misión mediante proporcionalidad. No valida piloto ni recarga. El próximo incremento verificable es estimar el resto de preparación finita sobre este mismo tramo y comprobar la sensibilidad a la traza numérica; sólo después decidir si conviene encadenar intervalos cortos.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/propagacion_local_chi_20261202/acotar.py
```

Los dos clones limpios dieron el mismo archivo sin comprimir. SHA-256: `0c7bb3518bc7c9123daa244d0c56fa8958e2f0de2b4f8d2f6f3861bd98a955eb`.
