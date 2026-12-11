# Primitiva propia y cruce físico en la cara

## Modo propio

Se fija n=0 en τ=600. Para cada campo, h=0,001, gₙ=600+nh−63,209155810178025, μ=m²+λ₃, cosθ=1−h²μ/2 y v se convierte a unidades de campo con h/sinθ. Si a₊ y a₋ son las amplitudes firmadas de las dos frecuencias, β=D a₊conj(a₋), con D=Cγ[(eᴿ)²−(eᴸ)²]/2 y C=4π·60²/Δr. La forma espacial real es la misma para posición y velocidad. En ambas caras físicas el flujo propio de carga se anula por proporcionalidad y la energía es la diferencia de la primitiva B: hFₙ=Bₙ−Bₙ₋₁. Con z=exp(2iθ), Lₙ=2 Re(β exp(iθ) zⁿ) es la parte no constante de Bₙ.

Definimos Aₙ=(Lₙ₋₁+Lₙ)/2 y Jₙ=(h/sinθ) Im(β zⁿ). Se cumple Jₙ₊₁−Jₙ=hLₙ. Con los medios pesos extremos, el trapecio de gF es [gA−J] de a a b; el término constante de B cancela exactamente. Se conservan g_b A_b y −g_a A_a por separado. La cota uniforme del resto usa 2h|β|/sinθ y no necesita que los pulsos cancelen.

Dentro de una celda, u∈[0,1], A(t) combina Lₙ₋₁,Lₙ,Lₙ₊₁ con pesos ((1−u)²/2,(1+2u−2u²)/2,u²/2). J(t) combina Jₙ₋₁ hasta Jₙ₊₂ con pesos ((1−u)³,4−6u²+3u³,1+3u+3u²−3u³,u³)/6. Se tiene A′=F interpolado linealmente y J′=A. Los pesos de J son convexos, así que el mismo recinto sirve dentro de las celdas. Cuando ambos cortes son nativos se usa el trapecio registrado; al hacer la integral interpolada, J(tₙ)=Jₙ+h²Fₙ/6. El control directo entre muestras integra el producto de dos funciones afines por separado en cada fragmento de celda.

## Primitiva del cruce físico

Para un par de formas físicas e,f del operador FV positivo y el mismo campo, sea S=4πΣ_{j≤L} wⱼ eⱼ fⱼ. Al telescopar hasta la cara, C(eᴸ fᴿ−fᴸ eᴿ)=(λ_e−λ_f)S. Con u,v las historias escalares, μ̄=m²+(λ_e+λ_f)/2, Δ la diferencia hacia delante y Dₜ la diferencia temporal centrada, se toman

    Kₙ = Re(conj(Δuₙ) Δvₙ)/h² + μ̄ Re(conj(uₙ₊₁)vₙ + conj(uₙ)vₙ₊₁)/2
    Jₙ = Im(conj(uₙ)vₙ₊₁ − conj(uₙ₊₁)vₙ)/h .

Sustituir Verlet da Δ₋K/h=(λ_e−λ_f) Re(conj(Dₜu)v−conj(Dₜv)u)/2 y Δ₋J/h=(λ_e−λ_f) Im(conj(u)v). Por tanto las primitivas completas son B_cruce+2γ S K para E y 2 S J para Q en Φ. B_cruce se polariza en las caras físicas, sin descartar ninguna de las dos colocaciones. Se comprobaron las dos identidades con 36 contrastes racionales frente al flujo directo. La fórmula se extiende al complemento espectral por el teorema espectral: el vector de prueba 4π1_{j≤L}e tiene norma ≤4π y la identidad telescópica es entre funcionales lineales; no presupone autofunciones del continuo normalizadas en FV.

## Qué encierran las amplitudes

Para cada pulso y campo sea A=|a₊|+|a₋| del modo y U=||q||+||v||/s_min del complemento en una banda, s_min=inf(sinθ/h). Para un funcional ℓ, la variación total (VT) de su medida temporal es ≤||ℓ||U, por Cauchy–Schwarz en la medida espectral; las dos frecuencias se suman antes de acotar. Un desplazamiento temporal conserva la VT y una diferencia hacia delante dividida por h cuesta como máximo √μ_max. En las dos celdas ||ℓ_j||=1/√w_j.

Se divide en λ<6000 y λ≥6000. En la primera banda se usa la norma FV de las retomas completas, con redondeo hacia arriba (suma no negativa, margen relativo 10⁻⁹ y absoluto 10⁻²⁹⁰ antes de la raíz). En la segunda, las normas certificadas del filtro de grado 24 se multiplican por (6400/6000)²⁴. Esto usa exclusivamente la definición de ese filtro y los recintos de norma del cálculo previo, no sus amplitudes después del lector. La cota espacial máxima 6595 y el hueco de la tercera línea se verifican con la inercia publicada. En la banda baja la cuerda es ≥h²·400/(2 sinθ₃); en la alta se usa la cuerda mínima verificada en el adjunto. Se conserva tanto el signo propio como el opuesto.

Si T_E y T_Q mayoran la VT de las primitivas, los flujos sin peso satisfacen 2T_E y 2T_Q para cualquier corte. Para cualquier componente no constante Pₙ=H zⁿ de la primitiva mixta, sumar el interior del primer momento multiplica por h/(z−1); su diferencia de extremos cuesta ≤2h|H|/|z−1|. Sumando en VT se obtiene 2h T_E/gap. Las mismas combinaciones convexas conservan el recinto entre muestras. El término ponderado de la primitiva mixta permanece en los dos cortes y ≤T_E(|τₐ−c|+|τᵦ−c|). Sin descomponer las líneas puntuales y controlar el decaimiento del continuo, esta última cota no decide el primer momento físico para todo τ futuro.

El resultado supone evolución libre desde la retoma. La fuerza futura proyectada sobre e₃ y la fuerza sobre el complemento son partidas separadas; el hueco espacial de las soluciones libres no excluye excitación forzada a la frecuencia de e₃. No se han absorbido sus interferencias en ninguna cota libre. Se siguió la distinción entre balance físico y lectura de entrada; no se abre ningún nuevo presupuesto.

## Reproducir

Con Python, mpmath y NumPy: `bash reproducir.sh /ruta/Proyecto_Runas` reproduce el modo propio usando sólo tres JSON de la misma revisión. Si se pasa el directorio de las ocho partes como segundo argumento, también reconstruye las retomas y reproduce el cruce físico. Las salidas se comparan byte por byte; la comprobación independiente del adjunto se basa en coincidencia de cotas e intervalos solapados, no en identidad de código.
