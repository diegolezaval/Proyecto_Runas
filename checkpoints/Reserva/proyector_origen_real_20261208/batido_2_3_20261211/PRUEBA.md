# Batido físico y proyección antes del lector

## Recintos y fases

Se conserva el dominio abierto, la geometría FV de masas y caras, y el reloj n=0 en τ=600. La inercia se recalcula con ambas barreras exteriores y dos radios. El segundo autovalor aislado satisface λ₂−6400∈[0,01236402367318890412, 0,01236402367318890414]. En coordenada alternada se enlaza la recurrencia regular de flujo con la razón exterior positiva. En un lugar con potencial exterior positivo se parte de [0,1], se marcha hacia dentro y se conserva el recinto de los cocientes. La supersolución geométrica de razón 0,998 encierra la norma de toda la cola. Se aplica por autoadjunción el filtro (A/6400)^p a cada campo y velocidad, con soporte ampliado en p celdas, y se invierte el factor (λ₂/6400)^p. No se usa una pared como sustituto del semieje. Se verifican las huellas cruzadas del estado y se excluye la columna fantasma.

El modo 3 usa los recintos ya certificados de su forma física y de las seis proyecciones firmadas. Se forman ambas frecuencias de cada campo con a_±=(q∓i v/(sinθ/h))/2. El programa calcula el coeficiente de la convolución de las dos historias, polarizando el flujo directo de las dos caras antes de tomar la parte real o imaginaria; no sustituye fases por módulos. Para cada frecuencia positiva w de suma o diferencia, z=exp(iw), se recupera la primitiva P con `P̂=h F̂/(1−z⁻¹)` y su promedio nativo A con `Â=P̂(1+z⁻¹)/2`. Para la diferencia de ángulos se usa la identidad de la diferencia de cosenos para evitar cancelación. El contraste entre pulsos se resta en el plano complejo al mismo reloj.

Con gₙ=600+nh−63,209155810178025, el trapecio ponderado en un intervalo nativo [a,b] vale `g_b A_b − g_a A_a − hΣ P_n`, con la última suma de a a b−1. Se tabulan ambos extremos con signo, el resto y el flujo directo para tres cortes por pulso y campo; las dos fases de cada batido (suma y diferencia) quedan dentro del balance. La interpolación de la primitiva ya validada en f7c5f2e3 conserva ambos extremos cuando el corte es fraccionario.

El borde crudo no admite una cota uniforme para todos los cortes físicos tardíos. El coeficiente puntual del batido es no nulo en cada pulso; también lo es su resta. Las otras líneas puntuales no coinciden por la inercia y la separación angular. En el interior de la banda física las desviaciones de los enlaces y la diagonal respecto de las constantes asintóticas son O(j⁻²), sumables. A frecuencia interior fija, el producto de transferencias reducido respecto de la rotación límite es convergente e invertible en la cola; no hay estado ℓ² embebido. La medida continua no tiene un átomo en esa frecuencia, tampoco tras el mapa temporal monótono. Si el borde ponderado fuese uniformemente acotado, su A tendería a cero, y el promedio de Aₙ exp(−inw) no podría dar el átomo certificado. Esto prueba sólo una propiedad del cruce libre físico de las líneas con su complemento. No se interpreta como divergencia de la entrada proyectada ni del balance forzado.

## Dos operaciones que no son iguales

Sea P la historia causal, en sus relojes de lanzamiento, con el empalme contado una sola vez como en la lectura publicada. Sean R₃ y R_⊥ las transformadas de la retoma libre de P₃(q,v) y de (I−P₃)(q,v), incluyendo la media fila de inicio y el factor del reloj. Sea T el lector lineal de las dos caras. Entonces

    Y       = T(P + R_⊥ + R₃)
    Y_sin3  = T(P + R_⊥)
    Y−Y_sin3 = T R₃ .

Para cada observable cuadrático F, al hacer la proyección **antes** de aplicar T se retiran de ese observable el término propio F(TR₃) y todas sus polarizaciones con T(P+R_⊥), incluido el cruce con el segundo modo. Quedan los propios y cruces de T P y T R_⊥, las partes regulares del lector de esos datos y cualquier otro término que se haya modelado aparte. El segundo modo no se declara ausente por esta operación. La fase y el balance físico original no se alteran.

Quitar únicamente la parte principal temporal en un polo z₃ no hace la misma operación. Deja el cociente dividido de T, `(T(z)−T(z₃))/(z−z₃)`, y los términos regulares de la transformada. Ese resto es regular en z₃ pero puede tener salto en la banda. En el continuo, R₃ no tiene salto físico (λ₃ está fuera de banda) y, por lo tanto, el cambio del salto al proyectar es `(T₊−T₋)R₃`, con la misma fase y el historial P sin cambios. La comprobación de modo puro da cero después de retirar ambas proyecciones, mientras la corrección regular de banda calculada es distinta de cero. No se resta al prefijo una sinusoide retroactiva. No se altera el presupuesto previo ni se contabiliza otra vez el cruce de 7,21×10⁻¹² E·τ: las cotas que se quieran trasladar al lector proyectado requieren comparar el observable completo.

## Primer contraste en una banda que permanece

Se eligió la banda superior propagante `2,5×10⁻⁵ ≤ k ≤ 5×10⁻⁵`, fuera del extremo terminal ya tratado. Se recupera la forma de cara de P₃ antes del lector (collar, brazos e imagen impar), y se coteja su ganancia en λ₃ con la certificada. Para ambos pulsos, campos y signos se evalúa el cambio regular de la lectura en las dos hojas. La cota de la corrección de rango uno se cubre por subintervalos: en cada pivote p del collar su radio r se propaga mediante

    r_n ≤ δshift + c r_(n−1) / [ |p_c| (|p_c|−r_(n−1)) ] .

Se usa |δshift|≤3200 sin(k_max) δk en el círculo de ρ, se incluyen los extremos radiativos del collar y se exige que D no contenga cero. Esta cota aplica a la corrección, no a la solución del semieje para todos los datos. En los dos extremos se combina la corrección firmada con las dos lecturas archivadas de cierres finitos. La dispersión de esos cierres no encierra el error de frontera. No se han acotado el salto completo entre nodos, su derivada, la contribución al momento de todos los cortes ni los cruces de esta banda con el resto.

El siguiente criterio para esta banda es encerrar el salto y su derivada angular del lector proyectado con condición de salida del semieje, conservando las dos caras y la historia, y usar un corte suave con solapamiento contabilizado una vez. El presupuesto de vacío requiere aún el flujo integrado, el primer momento con sus extremos, el resto propagante, la fuerza futura y sus interferencias, y el error del lector y de pared donde corresponda. El centroide de cada pulso usa su propia energía. No hay un nuevo cargo ni permiso para abrir donantes.
