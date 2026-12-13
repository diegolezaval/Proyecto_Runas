# Reserva · qué cambia al reunir todo el continuo

13 de diciembre de 2026 · Paso 3 de 6 · Base [bdce32ab](https://github.com/diegolezaval/Proyecto_Runas/tree/bdce32ab225a529cc26f0bdb69a37ca7b94c39e4) · Un trabajador

**La igualdad en vacío sigue indeterminada.** Ya se calculó con signo la cuenta global que faltaba en el modelo numérico, incluidos los dos cruces con el exterior y el aporte conjunto del resto. Los cruces anulan casi todo el efecto de la ventana interior. La incertidumbre física de la suma global aún no está acotada. La mayor sensibilidad que encontré al incluir términos de fuerza aparece en χ.

El control en vacío sirve para saber si la diferencia entre preparaciones ya viene en la radiación incidente. Si una entrada tardía se confunde con energía que salió de la Reserva, la prueba con donantes pierde su interpretación. Por eso se conservan los tres límites registrados, cada uno con toda su incertidumbre.

## 1. De la ventana interior a la suma global

En el complemento libre de B se escribe X = A + Z + D. A es la parte suave dentro de I = [0,01, 0,05] en p. Z es el resto interior y D el exterior. Se calculó primero la forma global, con ambos campos y signos. La tabla muestra cómo se recompone la misma cifra. Se conserva Z+D unido al calcular su aporte propio. Las diferencias son adelantada menos original y los momentos se centran en 63,209155810178025.

| Contribución del continuo libre | ΔM en E·τ, malla fina |
|---|---:|
| A consigo misma y sus dos cruces con Z | −1,538235005 × 10⁻⁶ |
| A con D | +7,730811060 × 10⁻⁷ |
| D con A | +7,536083702 × 10⁻⁷ |
| **Incremento por A frente al resto completo** | **−1,154552897 × 10⁻⁸** |
| Aporte propio de Z+D | +5,079414582 × 10⁻⁶ |
| **Total** | **+5,067869053 × 10⁻⁶** |

El incremento es un subtotal de las tres primeras filas. Al sumar los campos por separado, χ da +5,067820703 × 10⁻⁶ E·τ y Φ da +4,834940001 × 10⁻¹¹ E·τ. La ventana anterior aislaba una interferencia grande de Φ. Afinar exclusivamente ese borde no habría identificado el término que domina la suma.

| Libre, centro y semiancho entre mallas | Original | Adelantada | Diferencia |
|---|---:|---:|---:|
| E | 4,43253608712 × 10⁻⁹ ± 1,72 × 10⁻¹⁸ | 4,43078914400 × 10⁻⁹ ± 5,62 × 10⁻¹⁹ | −1,74694311243 × 10⁻¹² ± 1,16 × 10⁻¹⁸ |
| Q | 1,62047577600 × 10⁻¹⁸ ± 1,05 × 10⁻¹⁹ | 2,28680927527 × 10⁻¹⁴ ± 1,11 × 10⁻¹⁸ | 2,28664722263 × 10⁻¹⁴ ± 9,96 × 10⁻¹⁹ |
| M | 1,06292047430 × 10⁻² ± 1,13 × 10⁻¹¹ | 1,06342726121 × 10⁻² ± 1,13 × 10⁻¹¹ | 5,06786905297 × 10⁻⁶ ± 3,19 × 10⁻¹⁶ |

Los dos cálculos difieren en menos de 6,35 × 10⁻¹⁶ E·τ en el contraste de M. Las dos mallas pueden compartir errores sistemáticos. La prueba de transponer la derivada revela una variación mayor. Los centros y semianchos anteriores describen el intervalo entre ambos resultados numéricos. Los radios de error físico global siguen pendientes. Las energías propias de la cola y los momentos se recuperan antes de formar el contraste.

## 2. Parte de χ que admite una cuenta por intervalos

El cruce del residuo de las caras de χ en la franja angular de masa de anchura 1,28 × 10⁻¹⁹ con la velocidad del perfil completo admite una integral explícita con los intervalos archivados de amplitud. Desde τ=900 hasta infinito resulta **[1,991487; 1,994948] × 10⁻⁶ E·τ** para su contraste. El cálculo usa ambos signos y la diferencia de los saltos antes de tomar módulos. La comprobación por cuadratura con los coeficientes de la malla fina da 1,993217 × 10⁻⁶ E·τ.

| M del cruce, en E·τ | Original | Adelantada |
|---|---:|---:|
| Envolvente de los dos radios estáticos | [4,121477; 4,125321] × 10⁻³ | [4,123470; 4,127315] × 10⁻³ |

Este intervalo se deduce de los resguardos de COLA.json. Cubre el producto indicado, con el peso temporal completo. Quedan fuera la primitiva y las demás frecuencias del factor residual. El límite se justifica en [MASA.md](MASA.md). Es una comprobación de una parte ya incluida en la suma global.

Para el resto se necesita acotar el error en la reconstrucción del salto entre nodos y en sus derivadas, incluida la condición de salida del semieje. Hace falta controlar la cuadratura del valor principal y el borde temporal de la primitiva. La cota para un límite en infinito y una cota uniforme para todos los cortes son afirmaciones distintas.

## 3. Qué cambia al incorporar la fuerza

De la retoma en τ=600 se recuperan el valor de la fuerza no lineal y su derivada mediante los campos y velocidades. Una identidad exacta de diferencias permite separar esos dos términos y guardar en el resto la primera diferencia que falta y todas las segundas diferencias. La tabla es una evaluación numérica **sólo del salto propagante** de esa separación. No se han calculado las fuerzas de los pasos posteriores.

| Término | ΔM en E·τ, malla fina |
|---|---:|
| Continuo libre | +5,067869053 × 10⁻⁶ |
| Dos términos de frontera consigo mismos | +2,150679792 × 10⁻⁶ |
| Interferencia con la libre en ambos órdenes | −6,239701449 × 10⁻⁶ |
| **Cambio combinado** | **−4,089021657 × 10⁻⁶** |
| **Suma provisional de libre y frontera** | **+9,788473960 × 10⁻⁷** |

El cambio combinado reúne sólo la segunda y tercera filas. Al repetir el control de masa con las amplitudes que incluyen la frontera, el contraste de prueba de esa franja baja de 1,99322 × 10⁻⁶ a 5,06083 × 10⁻⁷ E·τ en las dos mallas. El segundo dato carece del intervalo deducido para el primero. El resto de fuerza puede compensar o reforzar ese cambio. En particular, al separar ambas cantidades aparece un polo auxiliar fuera de la banda. El efecto de los términos separados no puede anotarse como un crédito físico.

## 4. Qué precisión falta

El prefijo físico publicado termina en 899,999 para la velocidad centrada. Los escenarios siguientes añaden la cola desde 900. Se mantiene aparte el paso de unión. Cada centroide usa la energía propia del pulso.

| Escenario incompleto | ΔE | ΔQ | Δcentroide |
|---|---:|---:|---:|
| Prefijo medido | 3,48723 × 10⁻¹⁰ | 1,06501 × 10⁻⁹ | −5,56948 × 10⁻⁸ |
| Prefijo y continuo libre | 3,46976 × 10⁻¹⁰ | 1,06503 × 10⁻⁹ | 1,49372 × 10⁻⁵ |
| Prefijo, continuo libre y frontera | 3,46645 × 10⁻¹⁰ | 1,06503 × 10⁻⁹ | 2,84014 × 10⁻⁶ |
| Tolerancias de vacío | 2 × 10⁻⁸ | 2 × 10⁻⁸ | 2 × 10⁻⁵ |

Ambos escenarios con cola quedan nominalmente dentro de los tres límites. En el primero que incluye cola, si las energías fueran exactas, para el centroide bastaría que la suma de ambos errores de momento no superara 1,7113 × 10⁻⁶ E·τ. La referencia compartida de la rama es más restrictiva.

No se suma B otra vez. Los 6,53662266 × 10⁻⁶ E·τ que dejó el [balance corregido de B](https://github.com/diegolezaval/Proyecto_Runas/blob/bdce32ab225a529cc26f0bdb69a37ca7b94c39e4/checkpoints/Reserva/proyector_origen_real_20261208/balance_B_corregido_20261212/INFORME.md) son una referencia compartida de precisión. Si sólo se contrastara con el valor libre nominal, quedarían aproximadamente 1,469 × 10⁻⁶ E·τ para el conjunto de errores y partidas. El cambio calculado al separar la fuerza equivale a unas 2,78 veces esa diferencia. Eso explica por qué no basta la coincidencia de las dos mallas ni se puede afirmar un exceso. La referencia de sustracción, los filtros temporales y las ventanas espectrales ya contenidas en el resultado no se vuelven a sumar.

## 5. Verificaciones y correcciones

* En la conversión de supremo a norma en un arco parametrizado de −1 a 1 faltaba √2. La función constante en dos arcos de jacobiano uno da norma cuadrada 4. El cálculo anterior daba 2. Se corrigió también la restitución del tercer modo en las caras usadas por los productos. En los controles quedaron 320 componentes con intervalos disjuntos antes y después de la corrección, aun con desplazamiento máximo de centro menor que 2,170 × 10⁻¹⁹.
* Bajo los supuestos del [cálculo local corregido](arco/METODO.md), la cota uniforme para Y frente a los dos vecinos pasa de 3,882 × 10⁻⁹ a **4,207 × 10⁻¹² E·τ**. Para Y frente a los dos intervalos exteriores completos dentro de I, vecinos incluidos, es **6,760 × 10⁻⁹ E·τ**. El límite firmado de este último cruce desde τ=900 está en [2,61555, 2,61560] × 10⁻¹² E·τ. La cifra nueva sustituye a la de los vecinos en ese control. Ningún subtotal local se vuelve a cargar al total.
* Los 72 controles del bloque interior entraron en los intervalos propuestos en el cálculo local. El desvío máximo al comparar la suma directa de 128 pasos con la resta de colas en el momento total fue 2,274 × 10⁻¹⁷ E·τ.
* Con una rampa suave en los dos extremos, el máximo cambio de ΔM entre ambos ensayos fue 1,888 × 10⁻¹⁵ E·τ. Al transponer la derivada en el término residual cambió como máximo 1,277 × 10⁻¹¹ E·τ. En el intervalo de prueba 900,000125 a 900,127875 la integral directa en la malla fina dio 2,94459 × 10⁻¹⁴ E·τ. Son pruebas numéricas de estabilidad, sin garantía para todo corte.

## 6. Próxima decisión

El primer error sin radio en la cuenta libre está entre el salto físico y la densidad numérica usada en la suma. Conviene controlar el residuo tras separar el perfil de χ, conservando la fase en las dos caras y usando la derivada sobre el factor que tiene extremo regular. Para la fuerza hace falta el salto proyectado del resto de diferencias desde 600, con su respuesta heredada después de 900, la fuerza posterior, los cruces y los modos asociados. Las proyecciones de dos modos en instantes aislados no determinan ese salto. Falta también el error de atribución del lector. El informe no identifica una violación de las tolerancias.

Se mantienen el prerregistro, las señales y los relojes. M2, donantes, piloto y automatización siguen en pausa. Cargo nuevo de la línea 3 igual a cero.

[Detalle técnico](METODO.md) · [Intervalo de masa](MASA.md) · [Resultados numéricos](evidencia/BALANCE.json) · [Reproducción](REPRODUCCION.md) · [Recibo](RECIBO.json)
