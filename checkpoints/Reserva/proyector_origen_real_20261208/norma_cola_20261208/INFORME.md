# Reserva: prueba de sumabilidad de la cola posterior a τ=900

**Presupuesto indeterminado.** La norma temporal ponderada daría una cota válida para toda la cola, pero no se pudo acreditar su finitud para la traza libre de los dos pulsos después de procesarlos con el lector registrado. El obstáculo concreto es demostrar que desaparece el residuo de cada polo del lector y controlar después el continuo en ambos bordes. No hay tampoco una cota ponderada de la fuerza futura. Esta prueba no autoriza la lectura de donantes.

## Norma y precisión requeridas

Para τ≥900 uso w=τ−c, c=63,209155810178025. Sean X y V las normas ℓ² de los campos y velocidades respectivamente, en **las dos** celdas de r=60 y con peso dt·w (usando media pesa en un extremo de trapecio). Φ se trata como complejo, y χ como real. De las sumas y diferencias de cara y de Cauchy–Schwarz se obtienen, por rama,

- |δM| ≤ 2C₀·(XΦ VΦ + Xχ Vχ/2).
- |δE| ≤ 2C₀·(XΦ VΦ + Xχ Vχ/2)/(900−c).
- |δQ| ≤ C₀·XΦ²/(900−c).

Se usa C₀=4πr²/h=1 809 557,368467721. Estas desigualdades son para la parte dispersiva completa, no para un estado ligado. Para incluir la fuerza futura y su interferencia, en cada factor se suman las normas de las piezas libre y forzada (y de error si éste se acota en la misma norma). Al multiplicar aparecen ambos cruces. Cualquier borde ligado tratado aparte y cualquier error de atribución que no se represente en esa norma se suman por separado; no se les asigna margen cero.

Las energías del prefijo físico son 0,33801702457007254 y 0,3380170249187959 para original y adelantada. Al agregar δEᵢ y δMᵢ a cada rama, el cambio de centroide **de esa rama** es (δMᵢ−(Cᵢ−c)δEᵢ)/(Eᵢ+δEᵢ). Tomando el peor denominador e incluyendo la reserva completa de E, el margen de centroide permite como máximo **6,741516×10⁻⁶ E·τ** de suma de cotas absolutas de momento si no hay otra incertidumbre. Las desigualdades anteriores implican estos objetivos **suficientes** para ambas ramas sumadas, si no hay que reservar margen para otros términos:

| Cantidad ponderada | Techo suficiente con el margen entero |
| --- | ---: |
| Σ ramas (XΦ VΦ + Xχ Vχ/2) | 1,8627527504×10⁻¹² |
| Σ ramas XΦ² | 8,7560784438×10⁻¹² |

No son valores medidos. El producto permitido se reduce si el centroide ya tiene incertidumbre de borde o atribución. Sin una cota de esa parte no se puede sumar un valor nominal de la cola a la diferencia de los pulsos.

## Por qué la prueba libre no se cierra al prolongar el registro

Se evaluó el operador de cara del lector registrado a 65 y 95 cifras. Las dos raíces registradas se encerraron por cambio de signo con aritmética de intervalos y continuantes sin singularidades en cada intervalo. No es un censo de todo el espectro físico.

| Borde | λ del polo auxiliar menos λ del borde espacial | Separación angular nativa, Φ | Separación angular nativa, χ |
| --- | ---: | ---: | ---: |
| Inferior (λ=0) | −6,09005×10⁻²¹ | 3,04502×10⁻²⁴ | 3,04884×10⁻²⁶ |
| Superior (λ=6400) | +3,31057×10⁻⁷ | 2,07060×10⁻¹² | 1,29522×10⁻¹² |

Por ejemplo, en Φ el horizonte de una unidad de fase de separación es ≈3,28×10²⁰ en el borde de masa y ≈4,83×10⁸ en el superior. **Más pasos o una FFT más fina no sustituyen una evaluación espectral de esos residuos.**

Si xₙ pertenece a la ℓ² ponderada, entonces su transformada causal satisface limₐ→₁⁻ (1−a)·X(aζ)=0 sobre el círculo unitario: Cauchy–Schwarz con los pesos (1+n) da como máximo un crecimiento de X proporcional a √log(1/(1−a²)). Un polo simple no retirado con numerador no nulo viola esa condición, por pequeña que sea su amplitud. Para el lector, hay que comprobar ese numerador, **Z_R−K₂ Z_L**, en ambos polos, después de separar los modos físicos y con toda la historia causal. El pequeño cambio libre medido al separar dos modos no hace esa comprobación. Tampoco afirmo que alguno de los polos esté excitado por estos pulsos: falta evaluar o eliminar exactamente su residuo. Acotarlo por un número positivo, sin separar el término discreto, no acredita una norma hasta infinito.

A partir de la retoma, la transformada del estado libre con Z unilateral y n=0 en τ=600 es

> X(z)=q₆₀₀/2 + (A−λ(z))⁻¹[(z⁻¹−z)q₆₀₀/(2dt²)+v₆₀₀/dt],  
> λ(z)=(2−z−z⁻¹)/dt²−m².

A la contribución de este resolvente se suma el prefijo incluyendo el empalme de la adelantada. La fórmula muestra qué cálculo faltaría. Abajo hay una brecha física de sólo ~6,09×10⁻²¹ respecto del continuo; arriba el polo cae en la franja de modos físicos próximos al borde, no entre los dos modos físicos ya aislados. No se puede sustituir el resolvente por una caja finita sin cota de borde ni usar sólo los valores del campo en la cara de la retoma. Tras retirar los términos discretos, queda por demostrar media derivada cuadrado-integrable en frecuencia para las trazas de campo **y** velocidad, o una cota temporal equivalente. Que el extremo de la banda sea estrecho no acota esa cantidad ponderada.

Para un modo espacial real, el flujo propio de energía es una diferencia temporal, no cero en cada corte. Su momento incluye el borde ponderado (τ−c)B. No se puede tomar el límite arbitrario suponiendo ciclos completos ni descartar los cruces entre el modo y la onda. La lectura incidente requiere retirar del observable la contribución ligada identificada; la comprobación de balance físico conserva bordes y cruces.

## Controles que ya se pueden verificar

Los bloques reservados se usaron después de fijar las constantes. Se comprobaron la suma con signo y la desigualdad triangular de los tres aportes usando los valores nativos archivados. En los seis bloques el cierre de E/Q/M fue menor que 10⁻²⁴ en sus unidades. El mayor L1 del cruce ponderado fue 9,72×10⁻¹⁶ E·τ en la adelantada. Estos datos confirman la contabilidad finita, **no** una envolvente para tiempos posteriores. Las series publicadas contienen integrales de flujo, no los dos factores X y V: de un producto pequeño no se pueden recuperar cotas superiores de ambos factores.

Usé la corrección de fuerza de cab6a71: las seis proyecciones por corte son instantáneas. No acotan ni la proyección de la **fuerza futura** sobre los modos ni la contribución de Duhamel al continuo. Para incorporarlas hace falta un mayorante de la fuerza transportada a la cara en la norma de arriba, con la interferencia y el error del lector; no sirve multiplicar el máximo de las retomas por una ventana más larga. La calibración ciega y la sensibilidad a dos contornos FFT no son ese mayorante.

## Datos concretos si se puede abrir un cálculo decisivo

1. De cada rama abierta, `tau600.npz` (q/v completos) para el resolvente y los extremos espectrales. Sólo para la historia anterior a la retoma: `sondas.npy` (celdas 6 y 7, campos) y `proyeccion_y_cola.npy` (columnas 6 a 11, proyección auxiliar), con `empalme.npz` de la adelantada y los manifiestos. Conservar la fase desde cada lanzamiento. Identidad anclada en PAR_RECIBO.json; la retoma de R1024 no sustituye a la abierta.
2. Después, `tau900.npz` de cada rama abierta para partir de un estado tardío al derivar una envolvente de la fuerza futura de M2 y su proyección física. Harían falta una cota de propagación y de la ganancia del lector en ambos extremos, y las colas discretas con sus términos de borde. Recuperar sólo el campo de dos celdas, o sólo otra retoma, no aporta esa cota.

Los archivos crudos de dominio creciente no estaban disponibles en el entorno comprobado. No se volvió a integrar para conseguir una cuarta ventana sin una cota de su resto. Se reprodujeron desde una copia limpia los corchetes de los polos, los márgenes numéricos y los controles de contabilidad. No se abrieron las donantes ni el piloto.
