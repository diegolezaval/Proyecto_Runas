# Viabilidad del modo cuadrupolar M2

**Dictamen: no proponer campaña 2D.** El tercer armónico de la referencia estacionaria sí permite corriente conjunta de energía y carga. Su magnitud es demasiado pequeña para respaldar una hipótesis de ventaja al nivel de los mínimos; no hay una incertidumbre acotada de la respuesta diferencial sobre las donantes reales. Esto no demuestra que toda excitación cuadrupolar carezca de salida.

## Preparar y leer la forma

Fuente del modo: tratado 14.5 y perfil estacionario ω=0,9 de la rama P06. Usar la forma axisimétrica \(P_2(\cos\theta)\), normalizada con \(\max_r|a+b|=1\), y \(\epsilon=0,005\). En el marco giratorio, la primera respuesta es \(\delta\Phi=\epsilon e^{i\omega t}(a e^{i\Omega t}+b^* e^{-i\Omega t})P_2\) y \(\delta\chi=\epsilon(c e^{i\Omega t}+c^*e^{-i\Omega t})P_2\). Inicializar también las velocidades derivando esas fases, no aplicar solo una deformación de densidad. Añadir la misma forma a los NPZ cargada y gemela de τ=300 tras el giro común de convención (fase de cada núcleo); comparar cada una con su propio estado sin excitación. Aplicar un ajuste de velocidad de fase radial para no añadir carga. Integrar después, si se autorizara, la corriente firmada total sobre las esferas r40/r60, medir el inventario de núcleo y corona y leer por separado la proyección sobre el cuadrupolo y los armónicos salientes, sin confundir amplitud local con flujo.

El cálculo angular-FV instantáneo verificó ambas huellas de τ=300. Sin el ajuste, la forma añadiría 0,03364294 de carga a cada donante. Después del ajuste la variación total queda ≤4,55×10⁻¹³ en magnitud en estas cuentas. El trabajo auxiliar total de preparar forma **más** corrección, como incremento de energía inicial, es +8,49916476×10⁻⁴ en la cargada y +8,49914920×10⁻⁴ en la gemela; diferencia +1,556×10⁻⁹, no extracción. En una contabilidad de campaña se debita una vez el trabajo real de preparación o, de modo equivalente, se explica mediante el inventario inicial y la evolución de la energía añadida; si se realiza con fuente, se mide su integral de potencia efectiva. Una receta de Cauchy no es un actuador probado. El ajuste y la excitación pueden crear transitorios; este cálculo inicial no demuestra retención ni pureza en la dinámica real.

## Primer canal secular abierto

A orden lineal la integral de \(P_2\) en la esfera es cero. A segundo orden hay productos con componente monopolar, pero la componente estacionaria y los canales \(\omega\pm\Omega\), \(\omega\pm2\Omega\) quedan bajo el umbral exterior \(|\nu|=1\). Los campos evanescentes pueden intercambiar inventario o generar flujos locales reactivos; no constituyen un flujo saliente secular. Con \(\Omega=0,04378349927\), el primer canal positivo abierto es \(\nu_3=\omega+3\Omega=1,031350498\), \(k_3=0,252356592\). El compañero \(\omega-3\Omega\) y χ siguen cerrados.

La fuente de orden ε³ incluye el término directo cúbico y la cascada de la primera armónica con la solución forzada de la segunda. \(P_2^2\) genera ℓ=0,2,4; en el tercer armónico se proyectan ℓ=0,2,4,6. Se resolvieron los sistemas radiales forzados imponiendo condiciones de decaimiento o salida esférica según el canal. El flujo radiativo en esfera se obtiene de la norma de cada amplitud saliente reducida \(A_\ell\), sin sumar amplitudes de diferentes ℓ:

\[
 \overline F_Q=8\pi k_3\epsilon^6\sum_{\ell=0,2,4,6}\frac{|A_\ell|^2}{2\ell+1},\qquad
 \overline F_E=\nu_3\overline F_Q.
\]

En el mundo M2 estacionario es positiva también la carga; no hay rama de carga opuesta abierta a este orden. Para ε=0,005, tasas de referencia **+9,4310×10⁻¹⁴ E y +9,1443×10⁻¹⁴ Q** por unidad de s. Máxima variación observada respecto de la última malla/caja: 6,6×10⁻¹⁸ E / 6,2×10⁻¹⁸ Q en las tasas (redondeada hacia arriba). No equivale a 3U para las dos donantes. Aun multiplicando por 480 sin descontar tránsito ni decaimiento, la escala estacionaria sería 4,53×10⁻¹¹ E / 4,39×10⁻¹¹ Q: unas 37.000 y 42.000 veces por debajo de 1,66414371×10⁻⁶ y 1,84762579×10⁻⁶. No son cotas de los fondos reales. El frente de grupo de esa banda tarda ≈163,5 desde r20 hasta r60; una prueba de s≤40 no verifica este canal desde el núcleo.

## Incertidumbre, comparación y coste

La cargada y la gemela permiten comparar los costes iniciales, no inferir la diferencia de los coeficientes radiativos a partir del mismo perfil estacionario. El contraste dinámico real no está identificado: faltan respuesta sobre ambos fondos no estacionarios, contaminación por radiación de fondo y su interferencia, permanencia del modo, efecto dinámico de la puesta a carga fija, y controles de malla, paso, caja y cola. No se asigna D=0 ni una cota a partir de la variación de malla estacionaria. La regla de cancelación angular lineal sí vale alrededor de un fondo radial dependiente del tiempo; el escalamiento del canal secular de referencia no descarta otros términos del contraste real.

Cribado de cinco pares malla/caja y preparación instantánea: ≈2,2 s medidos; repetición matemática idéntica excluyendo cronómetros. Referencia de coste, no propuesta de campaña: un antecedente Galerkin CP12/P4 de R220, L4, caso EPS consumió 12.281 s (3 h 25 min) por rama hasta 160. A esa cadencia, cuatro ramas hasta 480 serían del orden de 41 h seriales (≈20,5 h si dos controles radiales fueran reutilizables), antes de refinamiento. No es un benchmark de esta excitación ni de un 2D axisimétrico con ℓ≥6; habría que cronometrar un prefijo si se abriera. Hoy el criterio de viabilidad no se cumple. No hubo evolución 2D, más amplitudes ni piloto.
