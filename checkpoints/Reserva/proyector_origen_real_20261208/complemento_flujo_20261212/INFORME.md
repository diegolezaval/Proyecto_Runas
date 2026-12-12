# Reserva · complemento libre: prueba firmada y límite de la certificación

Base: `8a123e1c04d47cd89350eec616afdb0740dd0eb6`. Sin evoluciones, con un trabajador. El [balance B corregido](../balance_B_corregido_20261212/INFORME.md) no se abre ni se repite.

## Dictamen

**El producto global de normas separadas queda descartado como estimador de decisión.** Para Φ adelantada sola, la cota que propondría ese producto es de al menos 216,64 E·τ, más de 33 millones de veces la referencia conjunta de 6,53662×10⁻⁶ E·τ. Las cuatro filas suman un mínimo de 1,7413×10⁹ E·τ para *ese estimador*, no para el flujo. No se acredita exceso físico ni divergencia. El [perfil auxiliar aislado](adjunto/METODO.md#6-control-con-signo-del-perfil-auxiliar-de-masa) conserva su cota conjunta de 5,382×10⁻¹⁰ E·τ con ambos bordes. Es un control incluido en el complemento, no un cargo separado.

**La identidad de flujo funciona, pero el autoaporte completo y la igualdad en vacío siguen indeterminados.** Comprobamos con la reconstrucción proyectada de Φ adelantada el flujo directo, el residuo por hoja, los dos extremos de la primitiva P, su suma interior y el término ponderado con signo. No usamos separación angular en el autoaporte.

## Reproducción y controles independientes

Se verificaron el ZIP del adjunto, sus 20 huellas de miembros, 15 dependencias fijadas y la reconstrucción de las ocho partes de τ=600. Las siete salidas del adjunto se regeneraron byte por byte. Los dos dominios de la prueba estática nunca se trataron como promedios ni fuentes de una cota por dispersión.

- La retoma estática respeta el flujo de masas y caras desde el origen: el Green de una carga puntual en j=ℓ da diferencia radial nula antes de ℓ y de magnitud `w_ℓ/(1600(j+1)²)` después, y satisface las filas físicas exactamente. El corte exterior en la prueba tiene cola de Euler–Maclaurin y cota Volterra; no se tomó el truncamiento como pared física. Las dos prolongaciones del observador se suman con signo antes de acotarlas. Se contrastó por separado el lector con eliminación de alta precisión, incluido el signo de la fase espacial y la cancelación del cero inferior antes de dividir.
- Se usó el prefijo proyectado de 600 000 y 984 000 filas desde cada lanzamiento; la muestra τ=600 queda en la retoma y no en el prefijo. En la adelantada se verificó el estado previo del empalme en el índice 384 000 y se añadió su ajuste una vez. Las dos hojas espaciales comparten el mismo reloj temporal en cada signo. Se contrastaron los resguardos de binary128 y los pivotes del lector con las envolventes del adjunto y se mantuvo el cociente espectral normalizado una vez por 2πi. La anchura del núcleo causal y su fuga no se extrapolaron a todo el intervalo de masa.
- El código de reconstrucción independiente toma el Green regular/saliente en ambas hojas para las dos caras, forma `R`, `L` y `d=L−TR` **por hoja** y sólo después toma el salto. Resta el tercer modo regular de la retoma y aplica el complemento de la ventana B. El espectro incluye ambos signos, los dos bordes y el interior. El final saliente de la reconstrucción puntual usa continuación por onda plana a J; el cambio de J es un contraste, no una cota de ese error. En particular no reemplaza la condición de Weyl en el extremo superior.
- La igualdad algebraica se prueba en racionales y en la señal reconstruida. Para una fracción fija de paso interpolamos ambos factores antes de formar los productos, no el flujo ya multiplicado. La suma por partes conserva ambos bordes, y es válida antes de integrar sobre la fracción en cualquier corte. Este control verifica la identidad y el cómputo, no la reconstrucción física uniforme.

### Control uniforme auxiliar no ponderado en masa

Aplicando las cotas por hoja en `0≤p≤1,57×10⁻¹¹` (`p=π−k`), para cualquier corte se obtiene **≤1,451×10⁻¹⁶ E y ≤9,057×10⁻²² Q** para el autoaporte de un recorte de ese tramo (sumados ambos pulsos y campos). Son cotas de E y Q, no de E·τ, y no incluyen cruces. Se usaron `|R_σ|≤N_σ/[π |D′_*| (1−ε_D) √(a²+p²)]`, `|d_σ|≤0,50343 N_σ/π` y `dθ/dp≤1,6p/ω₀`, con `N_σ` el máximo incluyendo radio. Parseval acota el producto sin peso y las normas L¹ espectrales encierran ambos extremos de la primitiva. En Q se conserva `h(J_b−J_{a-1})` y χ no aporta. [Cotas por pulso y campo](evidencia/umbral.json). No cargar aparte este recorte.

### Contraste finito en Φ adelantada

Ventana diagnóstica de 100 pasos en torno a τ=900. Tabla a media muestra, en E·τ. Las otras fracciones (0, 1/8, 7/8 y 1) están en el [resumen reproducible](evidencia/resumen.json). También se verificaron [60 igualdades racionales](evidencia/fracciones.json) para E, Q y momento con cortes de verdad fraccionarios: integración directa de cada muestra recortada frente a suma por partes y cuadratura exacta de grado 3.

| N de la malla angular | Empalme exterior J | M directo | Borde inicial | Borde final | Suma interior de P | Residuo ponderado |
|---:|---:|---:|---:|---:|---:|---:|
| 2²¹ | 64 000 | +1,68023×10⁻⁹ | +6,39368×10⁻¹⁰ | −6,40040×10⁻¹⁰ | +7,56783×10⁻¹⁴ | +1,68083×10⁻⁹ |
| 2²² | 80 000 | +2,49833×10⁻¹⁴ | +3,47485×10⁻¹⁴ | −3,50573×10⁻¹⁴ | +4,12917×10⁻¹⁸ | +2,52878×10⁻¹⁴ |
| 2²³ | 100 000 | +3,76083×10⁻¹⁴ | +4,47876×10⁻¹⁴ | −4,50473×10⁻¹⁴ | +5,31378×10⁻¹⁸ | +3,78628×10⁻¹⁴ |

En la resolución fina, E≈4,49408×10⁻¹⁷ y Q≈4,19255×10⁻¹⁷ en esa suma de 100 muestras a media fase. Para todas las fracciones de la tabla fina, la discrepancia directa–identidad es <2,78×10⁻¹⁸ E por unidad de tiempo, <2,54×10⁻¹⁸ Q por unidad de tiempo y <1,48×10⁻¹⁹ E·τ para la suma ponderada. Eso comprueba la fórmula sobre la misma señal aproximada: **no** es el error de la señal. La diferencia gruesa–media es 1,68021×10⁻⁹ E·τ y la media–fina 1,26251×10⁻¹⁴ E·τ (~51 % del valor medio). No inferimos convergencia relativa ni usamos la diferencia como incertidumbre. La parte angular regular se integra por una rejilla periódica (2 097,152, 4 194,304 y 8 388,608 unidades de τ); sus imágenes y la terminación saliente J no están acotadas por esta prueba. Los extremos se muestrean además con paneles geométricos en p o k. Esto conserva su contribución de prueba a cortes finitos, pero no resuelve su derivada: en el umbral inferior el desfase angular de la transición cae por debajo de la resolución de la frecuencia portadora en binary64; en el borde superior la recurrencia puntual en binary64 también redondea λ a su valor de borde cuando k es del orden de 10⁻⁸ o menor. La pequeña escala de esa ventana no acredita todos los cortes. No se escala el barrido puntual a las otras tres filas para simular una cota conjunta.

## Primera desigualdad pendiente en la cola

El control `|(K₁−T)/D|` vale por hoja (≤0,50343 en el núcleo de masa; ≤35994 k en el límite superior). Por sí solo **no** acota el salto de fase y variación necesario para controlar, para cualquier corte, `h Σ |(τ−c) d·δR|` ni `(τ−c)P`. En el cálculo finito el término con `d·δR` domina el residuo firmado; en la cola infinita no se ha identificado la contribución física dominante. Un límite de valor o de norma sin peso no basta: multiplicar una densidad por `exp(iNθ)` no cambia ese límite y puede desplazar un flujo finito a tiempos arbitrariamente tardíos. Por eso no hay una cota del primer momento a partir de los datos puntuales. En el extremo inferior, la escala angular de la transición es 3,045×10⁻²⁴ (unas 3,284×10²⁰ unidades de τ en Φ). El refinamiento uniforme no es una alternativa para enmarcarla.

La meta de orden de magnitud para el producto ponderado de Φ es **<1,80614×10⁻¹²** antes de aplicar `2C`, incluso si el resto fuera cero. Análogamente la suma interior de P tendría que estar por debajo de `3,61228×10⁻¹²` antes de aplicar `C`, si usara todo el margen. No son cuotas disponibles por separado ni errores medidos. El borde terminal debe tender a cero o conservar una cota válida con ambos extremos para cada corte; no se desecha porque sea pequeño en una ventana.

### Alternativa que evita extender la malla de tiempo

Restar el perfil analítico de masa en las mismas dos caras, con corte suave, antes de encerrar el residuo. Mantener el autoaporte del perfil y sus cruces dentro de la contabilidad de la identidad, sin duplicar el control. En las colas, buscar cotas **de valor y dos derivadas** del salto residual en el ángulo de Verlet, en ambas hojas, después de aplicar el multiplicador y antes de tomar módulos. Para una amplitud con corte suave y `|y^j H^{(j)}|≤B y^α`, `j=0,1,2`, `−1<α<1`, partir en `1/n` e integrar dos veces por partes da `|H_n|≤B[(1+α)⁻¹+2+(1−α)⁻¹] n^(-1-α)`; el mismo argumento con sólo la primera integral cubre `1/n≥b`. Probar α=0 para el continuo superior de R y α=1/2 para d permitiría sumar el producto superior y controlar el borde. En masa retener explícitamente `y+δ` y el cruce con la velocidad del perfil: con `|d_n|≤K n^-3/2` el [control de escala](evidencia/criterio.json) integra ese cruce con el tramo intermedio logarítmico y la decadencia posterior, sin volver a usar el producto global. En χ los coeficientes de ese cruce serían ~0,068 E·τ por unidad de K en cada pulso; sólo si todo lo demás fuera cero, K tendría que ser menor de ~9,6×10⁻⁵ para cada uno por separado. Es una prueba suficiente, no una estimación del K físico. El primer dato nuevo es una envolvente de derivadas del salto residual con fase, no otra densidad puntual de más precisión. Empezar con el régimen analítico de masa y un panel superpuesto en el borde superior, no con más subdivisiones del interior.

## Balance y pausas

Siguen disponibles, **compartidos**, ≈6,53662×10⁻⁶ E·τ tras B y las partidas ya registradas. El perfil y la comprobación de masa no son cargos. Permanecen aparte el autoaporte completo del complemento, los modos, la fuerza (incluida la respuesta heredada entre τ=600 y 900 si se usa esa retoma), sus cruces y la incertidumbre del lector. Cada centroide se decide con la energía de su propio pulso. Tolerancias sin cambio: 2×10⁻⁸ E, 2×10⁻⁸ Q y 2×10⁻⁵ de centroide. Cargo nuevo de la línea 3: cero. M2, donantes, piloto y automatización en pausa.

## Cómo reproducir

```bash
bash reproducir.sh /ruta/al/repositorio-en-8a123e1c /ruta/a/las-ocho-partes /ruta/a/salida-nueva
```

GNU/Linux x86-64, Python con NumPy, SciPy y mpmath, GCC con libquadmath. Se fijan las dependencias de la rama por hash. Se verifican las siete salidas del adjunto por separado y las salidas nuevas con [EVIDENCIA.sha256](EVIDENCIA.sha256). Las ocho partes y los estados crudos no se publican. Ver coste y alcance en [RECIBO.json](RECIBO.json).
