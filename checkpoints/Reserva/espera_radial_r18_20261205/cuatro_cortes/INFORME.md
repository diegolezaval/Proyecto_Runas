# Cuatro cortes radiales: cambio de rama y residuo

**Límite.** El cambio estacionario por carga no explica la diferencia observada. En los cuatro cortes se resuelve un residuo diferencial de campo, con componente real dentro de r<20, pero una oscilación propia persistente no queda identificada. Sin nuevas evoluciones ni ensayo de acoplamiento.

## Método y controles

R256, h=0,025, cortes τ=240/260/280/300 de paso 2 y 3 (SHA verificados). Fase por producto escalar ponderado interior en r<40, rotando Φ y su velocidad con la misma fase, sin girar χ. Equilibrio FV resuelto en la misma malla a Q(r<40) de cada donante, partiendo del perfil publicado ω≈0,9. Se resta de la diferencia observada la diferencia de los equilibrios, con velocidades iωΦ y χ̇=0.

Se cotejaron tangente y cambio finito, refinamiento de la tangente en h=0,0125, carga ajustada en r<60, fase fijada en r<30 y el control temporal archivado de paso 0,001 frente a 0,0005 después de τ240. Cotejo histórico R256/R512 en el mismo h: máximo hasta r60 de 2,44×10⁻¹² por componente de campo y 2,02×10⁻¹⁰ de velocidad. Sumando variaciones observadas, incluido el aporte de caja, la sensibilidad de Φ es ≤5,5×10⁻¹⁰ RMS en r<20 y ≤8,3×10⁻¹¹ en la corona. No es cota espacial de la evolución histórica; no hay control independiente del paso de todo el tramo hasta τ240 ni una trayectoria fina de campos.

| τ | Rama predicha Φ r<20 | Residuo Φ r<20 | Residuo independiente de fase, módulo de Φ r<20 | Residuo Φ corona 40≤r<60 |
|---:|---:|---:|---:|---:|
| 240 | 1,052e−8 | 1,500e−6 | 1,327e−6 | 2,805e−6 |
| 260 | 1,039e−8 | 9,586e−7 | 9,884e−8 | 2,416e−6 |
| 280 | 1,029e−8 | 7,773e−7 | 7,294e−7 | 2,261e−6 |
| 300 | 1,025e−8 | 6,747e−7 | 4,504e−7 | 1,980e−6 |

Son RMS radiales ponderadas por volumen. En todo r<40 el residuo va de 3,353e−6 a 1,399e−6, frente a 3,6–3,7e−9 de predicción. La rama predice Δω≈−8,65e−10 a −8,43e−10 a partir de ΔQ(r40) de 1,897e−4 a 1,848e−4. En la corona predice ≤1,86e−15 RMS. Residuos absolutos en la cargada dentro de r<20 superan los de la gemela por 84–103 veces. El residuo diferencial de χ allí oscila entre 3,31e−9 y 1,53e−8 RMS; la diferencia de módulo confirma que Φ no es solo un desfase.

## Señal localizada, límite de identificación y lectura de M2

El eje de mayor variación real de Φ y χ dentro de r<20 explica 98,8 % de la variación de los cuatro cortes, pero solo el 62,9 % del cuadrado de la desviación de τ300 al aprender el eje en τ=240,260,280; radio RMS de esa forma 17,57. El ajuste de un solo armónico de amplitud fija con posiciones y velocidades proyectadas (peso de velocidad ×20) deja 38,8 % de error relativo conjunto. Cuatro cortes espaciados Δτ=20 dan Nyquist angular 0,1571 y resolución de ventana ~0,1047: no se identifica una frecuencia, un amortiguamiento ni retención, ni se excluyen transitorios o radiación difusa. La corona mantiene una señal considerable. Los flujos instantáneos FV firmados en r40 y r60 de los cuatro cortes describen la espera, no una predicción de descarga bajo excitación.

Primero se podría leer la proyección radial ℓ=0 de la cuadratura de amplitud de Φ, χ y sus velocidades alrededor de r≈17–20, descontando el perfil cuasiestático. Una fuente radial neutra en χ podría tener solapamiento a través de f(g+hχ), pero no se ha medido ese solapamiento y no inyecta carga por sí sola. Faltan historia interior sincronizada de campos y velocidades durante varios ciclos, respuesta de amplitud y fase al mismo estímulo en ambas donantes y controles sin estímulo con el trabajo medido. Solo entonces se podría examinar la apertura de una banda cargada y atribuir el flujo firmado integrado de r60 al núcleo mediante r40 e inventario de corona. La traza histórica de r60 sola no resuelve la evolución interior.

La lectura se repitió byte a byte desde una copia Git limpia del antecedente. Piloto en pausa.
