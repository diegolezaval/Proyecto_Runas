# Borde superior del lector causal · paso 3 de Reserva

**Dictamen: indeterminado.** Se acredita el control geométrico y una cota uniforme de la amplitud conjunta de los modos físicos próximos a λ=6400. No se acredita una cota del flujo y de su primer momento para todo τ>900. No se demostró que el flujo firmado diverja. No se abrió el resto de la banda como prueba de cierre ni se ejecutaron nuevas evoluciones M2.

## Qué se reprodujo

Desde `0340b045`, con un trabajador: se verificaron las dos retomas de τ=600 y sus historias por sus huellas internas y por los bytes de campos y velocidades. Se conservó el reloj de cada lanzamiento; la fila de τ=600 se cuenta en la retoma y el salto de τ=0 de la adelantada se incorpora una sola vez. Los tres bloques reservados sólo intervienen al final, como control independiente de la contabilidad finita.

Con el stencil FV escrito con h=1/40, la recurrencia racional da

`κ = −1,00043662499050680548304769937978055…`.

La proyección racional se comprobó de manera independiente con fracciones exactas. En el **disco complejo** |ρ+1|≤10⁻⁴, el cociente |K₁(ρ)−κ|/|ρ+1| está acotado por **1,036341**, mejor que 1,037. Se certifica por diferencias, propagando por separado el pivote en −1 y el radio relativo de su variación. Si δ=ρ+1, el desplazamiento de s=1600(ρ+1/ρ−2) es δ²·1600/ρ. En el paso P=s+b−c/P_anterior, si |ΔP_anterior|≤B|δ| y |P₀|−10⁻⁴B>0, el nuevo coeficiente no excede 1600·10⁻⁴/(1−10⁻⁴)+cB/(|P₀|(|P₀|−10⁻⁴B)). Se incluyen las condiciones radiativas iniciales de cada recurrencia. Las envolventes y pivotes están en [RESULTADO.json](RESULTADO.json).

## Corte propagante y polos

Se separan los polos artificiales por su parte principal meromorfa exacta, no restando oscilaciones con coeficientes redondeados. Esto deja intacto el salto a través de la banda. Para R=(U_R−K₂U_L)/D y L=K₁R, se lee el salto de ambas caras sobre las dos hojas, del **producto completo**: U contiene el prefijo y la transformada unilateral de la retoma. En particular, ΔT·P del prefijo no se anula aunque P sea polinomial. Se verificó el control con prefijo unitario derecho, sin retoma: salto izquierdo ≃ +1,00041675349i para el orden de hojas del control.

[RESULTADO.json](RESULTADO.json) da las amplitudes complejas Δq/(2πi) y Δv/(2πi) de cada cara por pulso, Φ y χ, y signo de frecuencia. La fase corresponde al paso nativo y al reloj de cada lanzamiento. Incluye d=q_L−κq_R y su velocidad. Como lectura de escala, en k=2,5×10⁻⁵ el máximo módulo de d para los cuatro canales campo-signo es 1,68×10⁻¹⁵ en la original y 3,46×10⁻¹⁵ en la adelantada, con el cierre de 480000 celdas. Se usaron cuatro separaciones del borde, parametrizadas por ρ=−exp(−ik) y su conjugada, desde k=2,5×10⁻⁵ hasta 2×10⁻⁴, y dos cierres exteriores (360000 y 480000 celdas). Se aplicaron los pesos auxiliares del registro a las historias y a las soluciones del resolvente. Los cierres del diagnóstico truncan el solapamiento auxiliar y usan una condición saliente plana corregida por r: su dispersión **no es** una cota del semieje, del solapamiento no truncado ni de la variación entre las muestras. No se extrapolaron.

Tampoco se aplicó |K₁−κ| de una sola hoja a la magnitud del salto como si fuera un multiplicador real: el cálculo correcto es Δd=(K₁_prom−κ)ΔR+ΔK₁·R_prom. Esta distinción es importante para los cruces y para probar un decaimiento en la variable angular de Verlet.

## Modos físicos que se acumulan junto al borde

En λ∈[6400,6400,001] se encerró un hueco del espectro físico que contiene el polo artificial superior, en `−0,9999860157203378397624676894357 < ρ < −0,9999852157203378397624676894357`. A ambos extremos hay tres autovalores físicos superiores. Se usó la inercia de λ−A por pivotes intervalares, dos radios y dos extremos de la condición exterior; la cola exterior alternada es positiva allí por dominancia diagonal. La inercia no cambia dentro del intervalo, de modo que no hay un punto físico oculto en ese hueco. Las continuaciones de K₁ y K₂ son negativas y crecientes en el tramo real del cluster (pivotes negativos y decrecientes), y D es creciente. Sobre el espectro físico de ese tramo resulta |D|>8,0159×10⁻⁷ y ||T||₂<2,496×10⁶. Los modos físicos aislados más alejados no se incluyen en esta cota de cluster.

La cota del paquete usa el operador físico A en la norma radial FV. Para el proyector espectral Pₕ sobre λ≥6400, ||Pₕu||≤||(A/6400)^k u||. Se probaron grados 8…64, con todo el soporte generado por el filtro y margen aritmético conservador, para cada campo y velocidad de las retomas. El proyector físico de interés está contenido en Pₕ. La ganancia anterior se compone con las dos funcionales de cara y con las prolongaciones geométricas del proyector auxiliar; se cubren las dos frecuencias de Verlet simultáneamente con las envolventes de campos y velocidades. La cota de amplitud **no** es una cota de tiempo integrado.

Las cotas por cara (norma de Φ complejo y valor absoluto de χ real), redondeadas hacia arriba, son:

| Pulso | q Φ | v Φ | d Φ | δ_t d Φ | q χ | v χ | d χ | δ_t d χ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 5,51×10⁻¹⁰ | 5,91×10⁻⁸ | 4,42×10⁻¹³ | 4,74×10⁻¹¹ | 2,17×10⁻¹³ | 2,13×10⁻¹¹ | 1,74×10⁻¹⁶ | 1,71×10⁻¹⁴ |
| Adelantada | 5,79×10⁻¹⁰ | 6,20×10⁻⁸ | 4,65×10⁻¹³ | 4,98×10⁻¹¹ | 2,30×10⁻¹³ | 2,30×10⁻¹¹ | 1,85×10⁻¹⁶ | 1,85×10⁻¹⁴ |

## Flujo firmado y término que no cierra

Sea X=q_R, d=q_L−κX, v=δ_t X y dot d=δ_t d, con δ_t diferencia centrada al paso nativo. Para cada campo, C=4π60²/h y γ=1 para Φ y 1/2 para χ. El flujo de energía es

`E_n = (B_n−B_(n−1))/dt + Cγ Re(conj(dot d_n) X_n − conj(v_n) d_n)`,

donde `B_n = Cγ/2 Re(conj(q_R,n) q_R,n+1 − conj(q_L,n) q_L,n+1)`. Para Φ, `Q_n=2C Im(conj(d_n) X_n)`; χ no aporta carga propia. Con d=0 se anula el flujo propio de carga y el de energía queda como diferencia temporal. Para pesos trapezoidales w_n que incluyen τ_n−c, la suma asociada a B retiene **w_b B_b−w_a B_(a−1)** y el sumando interior **−Σ(w_(n+1)−w_n)B_n**. Se comprobó para cortes arbitrarios, no sólo ciclos completos.

[CRUCES.json](CRUCES.json) cuantifica cotas conservadoras para el cluster y su interferencia con los polos artificiales separados en τ=900…1000, incluido ese borde. En ese tramo, la cota del primer momento del cluster es 8,85×10⁻⁹ (original) y 9,75×10⁻⁹ (adelantada) E·τ; el cruce cluster–polos está por debajo de 6,0×10⁻¹⁶ y 8,6×10⁻¹⁵ E·τ, respectivamente. No incluye el cruce con la radiación no acotada. Para la radiación, el primer término sin cota infinita es **el resto ponderado del borde superior**, en particular el producto de d y su velocidad con las trazas propagantes y con el paquete modal, y el extremo final de B_n. La cota uniforme del paquete no controla una suma ponderada ni permite descartar el término de borde. Tampoco acota los cruces entre frecuencias que se acercan al borde. Ni la dispersión de cierres ni los bloques reservados prueban una divergencia física.

El siguiente cálculo discriminante es encerrar por bandas diádicas el salto completo y su derivada para X, d y sus velocidades, con una condición de Weyl/Jost del semieje (no con el cierre plano), desde el dato congelado de τ=600. En el borde puede usarse la solución regular exacta, en coordenadas alternadas, para contrastar la prolongación auxiliar. Hay que conservar la fase y acotar el cruce con los modos mediante su medida espectral puntual y sumación por partes. Para el cruce continuo–continuo, una opción suficiente para la parte oblicua es la pareja de normas temporales con pesos |n|^(1/2) para X,v y |n|^(3/2) para d,δ_t d (en las sumas cuadráticas), por Cauchy–Schwarz. El equivalente son seminormas angulares de orden 1/4 y 3/4. Ello requiere, por separado, acotar el extremo final de B y las interacciones con el espectro puntual; no implica por sí solo que existan. Esta vía no exige que ambas caras tengan separadamente la norma temporal ponderada con peso |n|. Si una cota absoluta para el resto de radiación y los cruces no cabe en el margen, habrá que probar cancelación en el flujo; una norma demasiado grande no demuestra divergencia.

Los bloques reservados 600…700, 700…800 y 800…900 se cotejan con el cierre archivado en [CONTROL.json](CONTROL.json). Comprueban contabilidad finita, no validan una envolvente aún inexistente.

## Presupuesto y reproducción

Para cada pulso se usa su propia energía de corte (original ≈0,3380170245701; adelantada ≈0,3380170249188). Con c=63,209155810178025 y M el primer momento centrado, la corrección exacta de cada centroide es `(δM−(centroide_corte−c) δE)/(E_corte+δE)`. Se mantienen los márgenes brutos conjuntos: 1,965128×10⁻⁸ E, 1,893499×10⁻⁸ Q y 1,994431×10⁻⁵ en centroide. Los **6,74×10⁻⁶ E·τ son un máximo compartido**, no un saldo ya certificado para fuerza futura, cruces o error del lector. No se puede asignar aún un remanente positivo defendible.

[Protocolo previo](METODO.md) · [Datos](RESULTADO.json) · [Cruces finitos](CRUCES.json) · [Recibo](RECIBO.json) · [Reproducción limpia](reproducir.sh). Donantes, piloto y automatización continúan en pausa.
