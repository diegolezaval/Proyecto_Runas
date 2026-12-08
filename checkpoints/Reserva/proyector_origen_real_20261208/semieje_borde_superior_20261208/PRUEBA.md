# Envolvente espacial y temporal del extremo superior

## Operador y salida

Se usa el operador físico del semieje con el origen regular del stencil FV, no una extrapolación de la geometría del lector auxiliar. Con D_j=3j²+3j+1, w_j=D_j/192000 y u_j=(−1)^j√w_j q_j, el Jacobi alternado tiene diagonal 3200+1600/D_j y enlaces positivos a_j=1600/√(1−1/(3j²)), j≥1. En λ=3200+3200 cos k, la ecuación homogénea es

`u_(j+1)−2cos(k)u_j+u_(j−1)=b_j u_j+c_j u_(j−1)`,

donde b_j=2cos(k)(1600/a_(j+1)−1)−1600/(D_j a_(j+1)) y c_j=1−a_j/a_(j+1). Para j≥1 y 0<k≤2·10⁻⁴, |b_j|+|c_j|≤4/(3j²). La base libre de dos columnas se ancla en J y tiene columnas exp(±ik(j−J)). Si v son las coordenadas en esta base, v_(j+1)=(I+E_j)v_j, con

`E_(σ,r),j = σ (b_j+c_j exp(−irk))/(2i sin k) · exp(i(r−σ)k(j−J))`.

El límite saliente se fija en +∞, no en J. S=4/[3(J−1)sin k] acota Σ||E_j||∞, M=1/(1−S), ε=S·M. La ecuación volterriana v_j=e₊−Σ_(m≥j) E_m v_m da ||v_j||∞≤M y ||v_j−e₊||∞≤ε cuando S<1. Con J=ceil(16/k)+1, S<0,083334. El mismo argumento funciona en un intervalo cerrado de k si la cota de S usa su k mínimo y J se congela en el intervalo. Las dos hojas son conjugadas para fuentes reales; se combinan las dos fuentes reales de Φ **después** de seleccionar la hoja.

Una derivación absoluta ingenua de la fase de E_j exigiría Σ j|b_j|: b_j∼−2/(3j²) cuando k→0, y para k positivo cercano al borde sigue teniendo coeficiente no nulo en j⁻². No se usó esa desigualdad. Sólo se diferencia la fase en las entradas fuera de la diagonal, que conservan exp(±2ik(j−J)). Escribiendo e_j=1−√(1−1/(3(j+1)²)), se descompone b_j=−2cos(k)e_j−1/D_j+e_j/D_j. Cada magnitud de esta descomposición, y |c_j| aparte, es decreciente. Para c_j esto se deduce de la convexidad decreciente de −log(1−1/(3j²)). La suma de las envolventes es ≤13/(9j²). A una secuencia decreciente f≥0 se le puede aplicar TV((j−J)f_j)≤2Σf_j. Al multiplicar por v_j se suma su variación, acotada con Σ||E_j||·M. Por Abel discreto, el término oscilante se divide por |1−exp(2ik)|=2sin k. La derivación de la amplitud no oscilante usa |b'_j|≤2sin(k)/(3(j+1)²). Esto da

`||∂_k v||∞ ≤ M² ([2/3+1/(3sin k)+4/(3sin² k)]/(J−1) + (3+S)(13/9)/[2sin² k(J−1)])`.

La suma derivada converge localmente para k>0, uniformemente en compactos de k con el mismo J, por el mismo control de variación (válido también para cualquier cola de la suma); no se intercambia una derivada con una serie absolutamente divergente. Para la salida en J da k||∂_k v_J||∞<1. La condición de Robin es el cociente f_(J−1)/f_J, con f la onda saliente; en particular f_J no se anula.

## Proyector completo y lectura causal

A λ=6400, la recurrencia de la solución regular y0=1 es

`(j+1)²(y_(j+1)−y_j)−j²(y_j−y_(j−1))=−(2/3)y_j`.

La vía racional usa esa recurrencia y diferencias finitas de Euler. La otra usa F(z)=(1−z)^(a−1)·₂F₁(a,a;1;z). Para z<0, Pfaff reduce a ₂F₁(a,conj(a);1;z/(z−1))/(1−z); para z cerca de +1, se normalizan dos soluciones conjugadas en 1−z cotejando F y F' en z=1/2. Los cocientes de módulos de sus coeficientes son <1. Ambas vías encierran la suma pedida, no un corte arbitrario de la serie original. Se incluye la otra raíz geométrica, el collar y la corrección de la prolongación impar. Los parámetros escalares son los binary64 congelados, usados como valores exactos en la definición geométrica del proyector; el prefijo usa las proyecciones nativas efectivamente guardadas. No se redefine la física como un operador con una malla de radios redondeados a distancias arbitrariamente grandes.

A k>0 las sumas exteriores conservan las dos continuaciones geométricas: en la base rotante se separa la onda geométrica y se encierra el resto mediante la variación de v_j y de (j+1/2)/√w_j. El denominador de cada brazo de Abel es 1+ρ_aux exp(±ik); no se reemplaza el brazo alternado por una suma absoluta sin fases para la lectura en los puntos. Los recintos puntuales del Green se calculan mediante dos soluciones reales p,s con a_j(p_(j−1)s_j−s_(j−1)p_j)=1. El Green es p_min(s_max+m p_max), con m fijado al hacer s+m p saliente. En la coordenada rotante real del regular, las dos contribuciones al denominador son conjugadas, con igual módulo. Esto permite pasar del disco de Jost a un recinto de m; el numerador de m−m_plano conserva esa cancelación. Se preacondicionan los términos compactos con

`(A−λ)^−1 b = (A−λ)^−1 (A/λ)^24 b − (1/λ)Σ_(j=0)^23(A/λ)^j b`.

La parte analítica se vuelve a sumar: aunque no salta sola, sí lo hace al actuar T± sobre ella. Se guardan las dos hojas, no se alimenta sólo el salto del Green a una cara. La historia axial de lanzamiento entra como prefijo polinomial con fase y con un empalme de τ=0. En la retoma de τ=600 se inicia la continuación libre del cálculo anterior: el cálculo no acota la fuerza no lineal posterior.

En las recurrencias puntuales se controla el redondeo propagando el defecto multiplicativo de la base calculada: con M_p la cota de sus entradas y det_min la cota inferior de su determinante, cada paso tiene defecto relativo ≤4096 u M_p²/det_min en binary128 (u=2⁻¹¹² aquí es conservador para el redondeo unitario). Se incluye el margen del determinante calculado y se invalida el resultado antes de que la suma de defectos llegue a 10⁻⁴. Las sumas compactas, el preacondicionador de 24 pasos y la rotación del historial se encierran aparte. Los recintos aquí son del modelo geométrico definido en el párrafo anterior, no certificaciones de error de malla M2. El control independiente de Green por un sistema tridiagonal y la onda plana dentro del recinto de salida no establece una cota de la física por sí solo.

## Todas las bandas angulares del intervalo terminal

Aquí se usan cotas **más amplias** que los recintos puntuales. Son deliberadamente explícitas, para distinguir existencia de una cota de precisión útil.

Para el problema regular, use t=j+1, p̂_j=j²(y_j−y_(j−1)) y Y_j=(√t y_j,p̂_j/√t). El incremento de p̂ es −C_j y_j, con C_j=2/3+4 sin²(k/2)(j²+j+1/3). La parte 1/t de la matriz de Y es M₀=[[1/2,1],[-2/3,−1/2]], antisimétrica para el producto G=[[2/3,1/2],[1/2,1]], con I/4≼G≼3I/2. Desarrollar √(1+1/t) y su inversa a primer orden, con residuo, da ||T_j||_G≤1+4/t²+5 k²t y ||k∂_k T_j||_G≤10 k²t. El determinante de T_j es uno. Hasta i=ceil(1/k), el producto y su inversa tienen norma <10⁴, porque Σ4/t²≤4π²/6 y Σ5 k²t<2,51. El dato inicial de la base regular tiene norma entre 350 y 400 en G; el de la segunda solución, <1. Por producto diferenciado, k||∂_k Y_j||_G<2,1·10⁷ en ese tramo.

En i, al pasar al par (u_j/√(j+1), √(j+1)(u_j−u_(j−1))), cada diagonal de la transformación desde Y está entre 0,0038 y 0,0041 y el término fuera de la diagonal tiene módulo <0,004. Con i≈1/k esto da

`||Y_i||_G/(2000√k) ≤ |v_i,+|=|v_i,−| ≤ 0,03||Y_i||_G/√k`

para soluciones reales. En i…∞, Σ||E_j||≤1,34 y cada paso tiene ||E_j||<0,001; productos e inversos tienen norma <exp(2), sin pedir una contracción global allí. Para la derivada del producto hasta un j finito, |k(j−J)|≤17+kj y la suma de la parte no oscilante de k∂E es ≤3Σ 4/[3 j² sin k]. Diferenciar también la fase fija en i y usar el límite para ∂_k Y_i. En particular son suficientes |p_j|,|s_j|≤2·10⁶√(j+1) y |k p'_j|,|k s'_j|≤3·10¹⁰(1+k_max j)√(j+1). Al evaluar en J, los Wronskianos con la onda plana se forman **en la base de ondas**: el factor es 2sin k, no una resta de dos magnitudes de orden k^(-1/2). El denominador del regular para la onda de Jost es ≥5·10⁻⁷√k, los numeradores ≤4·10⁶√k y las derivadas ponderadas por k, ≤10¹¹√k. De aquí |m|≤10¹³ y |k m'|≤10³¹. Estos números son cotas redondeadas hacia arriba y no estimaciones del m medido.

Insertando estas cotas en p_min(s_max+m p_max), y en su derivada, se obtienen coeficientes 10²⁶ y 10⁴⁴ respectivamente por (i+1)²(j+1)². Las fuentes son compactas y los dos pesos proyectores tienen momentos geométricos finitos de ese orden. [COBERTURA.json](COBERTURA.json) usa ambas retomas y prefijos con esta envolvente, incluida la contribución analítica de la historia. En el collar, dentro del arco indicado, los signos de los pivotes imaginarios se conservan por las fracciones continuas. Su parte imaginaria se transporta con los cocientes a/|pivote|², lo que da |Im D|≥1,85 k con el intervalo de disco usado. Para k≤10⁻⁶ se usa además |D|>2,6·10⁻⁵. Se cota la derivada del collar por Cauchy en el disco que no tiene pivotes nulos. Los cortes de la tabla de cobertura se expresan en x=distancia angular **temporal de Verlet**, no en λ ni en k: 0,006 k²≤x≤0,011 k² y |x∂_x|≤|k∂_k|. Por debajo del último corte x₀=6·10⁻¹⁵ la familia x∈[2^(-n-1)x₀,2^(-n)x₀], n=0,1,…, queda cubierta por las mismas fórmulas; no se extrapola una regresión de las muestras.

En el corte regularizado: |X|+|xX'| y sus equivalentes de velocidad están dominados por constantes, y |d|, |x d'| y sus velocidades por una constante por √x (conservar ΔK₁·R_prom o, equivalentemente, las dos hojas de (K₁−κ)R). Las normas fraccionarias resultan **finitas** para el continuo de este extremo: para 0<s<1 bastan ∫|A|²x^(-2s) y ∫|A'|²x^(2−2s). Son integrables con β=0 y s=1/4 o con β=1/2 y s=3/4, respectivamente; el cutoff suave se incluye en la derivada. Esto permite Cauchy–Schwarz con pesos temporales |n|^(1/2) y |n|^(3/2) en las dos sumas cuadráticas. Sólo para el continuo, partir la integral de Fourier en x=1/n e integrar por partes en el interior da q_n=O((1+log n)/n) en ambas caras; por tanto el término de borde n B_n del **continuo consigo mismo** tiende a cero. No se retira el extremo para cortes finitos, ni se aplica ese paso a productos con un modo que no decae.

## El cruce puntual requiere otra desigualdad

En el cruce continuo–modo, si el modo tiene separación angular g>0 del extremo, aparece un núcleo geométrico con denominador |1−exp(i(g+x))|². La suma ordinaria hasta N no es ese núcleo de Abel: además resta el término exp(i(N+1)(g+x))[(N+1)/(1−exp(i(g+x)))+exp(i(g+x))/(1−exp(i(g+x)))²]. Se necesita una cota controlada por los coeficientes modales, incluyendo este extremo, uniformemente al acumularse g→0. La cota de amplitud conjunta de d40526d no acota esa suma. Se conservaron por separado ese término, el borde de B del cruce y los cruces con los polos artificiales aislados de la contabilidad del lector. No se les asigna cero, y no se sustituye el cálculo para cortes arbitrarios por promedios de ciclos o por un valor de Abel. La prueba no acota ese cruce ni resuelve la cola total.
