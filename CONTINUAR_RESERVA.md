# Relevo de la Reserva · paso 3 de 6

**Último estado (5 de diciembre):** diagnóstico de r≈18 cerrado en τ=497. Revisión de diseño 0,010/0,005 cerrada sin nuevas corridas; acredita depósito, no una ventaja de lectura verificable. [Balance de diseño y controles](checkpoints/Reserva/balance_diseno_par_0010_0005_20261205/README.md) · [Cierre de r≈18](checkpoints/Reserva/espera_radial_r18_extension_20261205/INFORME.md).

**Exploración radial cerrada (5 de diciembre).** Sobre 0,010 y la gemela histórica a τ300, la única lectura neutra lenta ensayada a amplitud finita dio salida propia en ambas, pero una ventaja en r60 de sólo +3,51×10⁻⁸ E y +3,44×10⁻⁸ Q. Más del 94 % del diferencial exterior se explica por la corona; no se acredita una ventaja nuclear. La familia queda cerrada en este presupuesto, sin pasar al control de paso ni al piloto. No se reabren r≈18 ni el par 0,010/0,005. [Protocolo, informe y reproducción](checkpoints/Reserva/exploracion_descarga_radial_20261205/INFORME.md).

**Diseño espacial cerrado (5 de diciembre).** El adjunto del Verlet original verificó las sensibilidades de las dos donantes de τ300. Incluso el superior afín a igual intensidad, relajando trabajo, queda en r40 en 8,52×10⁻⁹ E y 6,91×10⁻⁹ Q; en r60 en 9,80×10⁻⁸ E y 9,59×10⁻⁸ Q. Son límites del modelo afín, no de la dinámica no lineal. No se ensayó un perfil nuevo a amplitud finita. [Informe, gradientes por radio y recibo](checkpoints/Reserva/diseno_espacial_fuente_chi_20261205/INFORME.md).

**Forma de carga: familia cerrada (5 de diciembre).** El 0,010 se reprodujo exactamente en τ300 y en la lectura nominal. Un diagnóstico de forma a igual energía, carga y llegada retuvo algo más, pero no mejoró la ventaja nuclear con la misma fuente lenta en χ. En r60 el superior afín por canal quedó en 3,52×10⁻⁸ E y 3,45×10⁻⁸ Q; en r40, en 1,99×10⁻⁹ E y 1,70×10⁻⁹ Q. La corona sigue explicando más del 94 % del diferencial exterior medido. No se probó candidato de misión a amplitud finita. [Informe y recibo](checkpoints/Reserva/diseno_forma_pulso_carga_20261205/INFORME.md).

**Gradiente radial completo de la carga (5 de diciembre).** Estudio local cerrado. El techo conjunto para una forma admisible es 8.04 % del objetivo; al relajar la suavidad y optimizar cada canal por separado, los techos afines en s=200…240 de r60, incluido margen numérico, son 2.14732e-6 E y 2.42792e-6 Q. Se reproducen las dos sensibilidades y sus compensaciones incidentes encadenando lectura, espera y carga. No hubo prueba finita nueva; receptora, piloto y automatización siguen en pausa. [Informe, resultado y recibo](checkpoints/Reserva/gradiente_radial_carga_20261205/INFORME.md).

**Puerta vigente del paso 3.** Sigue pendiente una preparación emparejada, verificada tras la misma espera, y una sola lectura con predicción diferencial comprobable en **ambos** canales. En la misma ventana de r60, tras descontar el control propio sin lectura y contabilizar una sola vez los aportes auxiliares, el límite inferior con margen 3U debe superar **1,66414371×10⁻⁶ E y 1,84762579×10⁻⁶ Q**, tanto para la salida atribuible de la cargada como para su ventaja frente a la comparadora. El flujo por r40, la pérdida de núcleo y el inventario de la corona deben respaldar el origen nuclear. No se autoriza ninguna corrida nueva. Piloto, captura, recarga y automatización siguen en pausa.

**Antecedente archivado:** revisión del retorno radial terminada, sin reapertura. [Informe, script y huellas](checkpoints/Reserva/revision_archivada_retorno_20261205/README.md).

Trabaja en `ciencia/cp12-p4-validacion`. Revisa primero el último commit de esa rama por si existe un avance posterior. El [plan completo de Rúnica](PLAN_PROYECTO_RUNICA.md) describe los seis pasos. El relevo del 26 de noviembre de 2026 incorpora la sensibilidad de la extracción a la carga de equilibrio.

**Punto de partida.** P4 quedó validado en el dominio del paso 1 y el acceso finito de Reserva se midió en el paso 2. En el paso 3, la donante retuvo el exceso hasta τ300 y la primera descarga hacia la receptora aprobó 0 de 4 contrastes. Después, el paquete incidente de carga negativa extrajo energía y carga de la donante cargada y de su gemela. En r = 60 la diferencia quedó dentro de la incertidumbre. Su cota superior fue 0,14976 % del exceso de energía almacenado y 0,01334 % del exceso de carga, frente al objetivo del 1 %. [Primera descarga](checkpoints/Reserva/paso3_20261118/INFORME_DESCARGA.md) · [Último ensayo y reproducción](checkpoints/Reserva/mision_paquete_negativo_20261125/README.md) · [Recibo de recuperación](checkpoints/Reserva/mision_paquete_negativo_20261125/RECIBO_GITHUB.json)

**Sensibilidad comprobada el 26 de noviembre.** La diferencia de flujos r40−r60 concuerda con el cambio de inventario en la corona. En carga representa el 0,01592 % del exceso histórico. En tres perfiles de equilibrio con el mismo paquete las dos pendientes tienen signos opuestos. La mayor proyección favorable queda por debajo de una millonésima del objetivo en ambos canales. El piloto motivado por esta variación de carga queda suspendido. [Resultados, controles y reproducción](checkpoints/Reserva/sensibilidad_carga_20261126/README.md)

## Estado del paso 3 · auditoría pasiva completada

La pérdida espontánea del núcleo resolvió ambos signos positivos. Sus cotas superiores fueron 0,6744 % del exceso de energía y 0,5967 % del exceso de carga, por debajo del 1 % en s = 400…480. La disminución neta del inventario previo de la corona explica la mayor parte del saldo exterior. Esta vía se cierra para la misión ensayada. Los criterios vigentes dejan pendientes captura y recarga. El siguiente ensayo requiere seleccionar un mecanismo físicamente distinto con una predicción de salida conjunta controlada en r60 y un control capaz de separarla de la fuga pasiva. [Auditoría reproducible](checkpoints/Reserva/auditoria_pasiva_20261126/README.md)

## Contacto interno · primer cribado completado

La superposición de perfiles preparados genera corriente impar de fase, pero su proyección rígida viola la continuidad de carga. En la configuración que aparenta superar ambos umbrales, el defecto de inventario supera 37 veces el flujo de carga. La predicción de entrega queda indeterminada y el piloto sigue sin habilitarse. Se mantiene el mismo frente. La siguiente tarea barata es evaluar el rango, condicionamiento y residuo de una reducción con poblaciones y fases variables, con controles independientes por núcleo y conservación global, antes de cualquier evolución. [Estudio, protocolo y datos](checkpoints/Reserva/contacto_interno_20261126/README.md)

## Contacto interno · prueba de cuatro coordenadas

Se evaluó la corrección tangente de poblaciones y fases en los dos núcleos y el espacio completo. El Jacobiano resuelve dos direcciones de inventario; la reducción deja fuera al menos el 99,80 % de la norma inicial de la fuerza adicional y falla los balances independientes. El mediador χ explica el 98,43–98,67 % de la norma cuadrática del contacto en esta métrica. Esta base queda descartada para predecir descarga. El siguiente cálculo del mismo frente es probar la respuesta estática inducida de χ y el coste de la deformación, con residuos independientes antes de cualquier evolución. [Matrices, método y controles](checkpoints/Reserva/tangente_contacto_20261126/README.md)

## Contacto interno · respuesta estática de χ

La corrección estática inducida reduce la fuerza adicional en Φ al 0,483–0,530 % de la inicial en los 36 casos de la malla fina. El defecto dinámico instantáneo del seguimiento es pequeño bajo las trayectorias aisladas, pero el montaje archivado parte de desplazamiento y velocidad añadidos nulos. Los valores de energía de preparación no miden entrega. El siguiente cálculo del mismo contacto es acotar el transitorio de arranque con la energía del operador H congelado y su hueco de masa, evaluar su efecto en Φ y precisar el error por fuente variable. El piloto sigue sin habilitarse. [Método, presupuestos y controles](checkpoints/Reserva/respuesta_chi_contacto_20261126/README.md)

## Contacto interno · cota del transitorio congelado

En los 108 estados archivados se acotó el máximo del integral firmado del desajuste homogéneo de χ en L² por 2,136 × 10⁻⁷, frente a 5,012 × 10⁻³ para la cota sin cancelación (T=240). No mide energía ni carga entregada. El piloto sigue sin habilitarse. La siguiente puerta del mismo frente es decidir si puede acotarse el término por fuente y operador variables con una trayectoria de referencia con cobertura temporal, y comprobar que la retroacción en Φ y los balances por núcleo sean identificables antes de cualquier piloto. Si faltan datos suficientes, dejar constancia y no inferir entrega del cálculo congelado. [Método y cotas](checkpoints/Reserva/transitorio_chi_contacto_20261126/README.md)

## Contacto interno · cobertura para H variable

La auditoría verificó 20 series y sondas sin paquete e inspeccionó los ocho ZIP de Reserva. No hay perfiles radiales aislados en el interior de las ventanas s=0…40, 80 o 240, ni un certificado que permita acotar la variación de H y de la fuente entre muestras. En s=240 hay recibos de estados finales de otra campaña radial sin actuador. Las sondas no identifican el solapamiento en el volumen; la cota firmada del operador congelado conserva su alcance original. Siguiente tarea del mismo contacto: evaluar la admisibilidad de una referencia radial linealizada, inicializada en la cargada y la gemela reales de τ300, mediante residuo volumétrico y control de error para la ventana corta. El piloto sigue sin habilitarse. [Auditoría, desigualdad de energía y control de fase](checkpoints/Reserva/cobertura_contacto_variable_20261126/README.md)

## Contacto interno · referencia radial aislada hasta s = 40

La linealización afín del equilibrio con los estados de τ300 reproduce las pérdidas diferenciales observadas de las dos donantes en r40 y r60. La mayor discrepancia alcanza el 0,778 % del umbral de misión correspondiente. Las fuentes del residuo de Taylor explican el signo y la escala de esa discrepancia. La estimación de estabilidad con masas de vacío es demasiado amplia para certificar el volumen o el contacto con H variable. El piloto sigue pendiente de una predicción conjunta controlada. Siguiente diagnóstico del mismo contacto: probar coercividad de la energía cuadrática rotante en la malla publicada, contabilizando por separado la fase y la carga tangentes, y decidir si puede controlar el defecto forzado en la ventana corta. [Método, series y controles independientes](checkpoints/Reserva/referencia_radial_contacto_20261127/README.md)

## Contacto interno · estabilidad radial a carga fija

La malla FV fina tiene un modo libre de amplitud negativo (−0,02280880). A carga fija el mínimo sube a +0,19016252 y la primera fase tras simetría vale +0,18501748. El interpolante tiene defecto relativo de fase 3,5950e−6; al corregir el equilibrio FV baja a 4,67e−13. El control homogéneo supera la puerta espectral. Sigue pendiente el error forzado del volumen en s=0…40. El siguiente diagnóstico separará fuerza transversal, carga, fase común y defecto del interpolante, con un resto entre muestras, antes de usar los huecos para una cota de trayectoria. El piloto sigue sin habilitarse. [Resultados y método](checkpoints/Reserva/hessiano_contacto_20261127/README.md)

## Contacto interno · error forzado del volumen

En s=0…40 se verificó la respuesta estática de carga del operador FV y se acotó el defecto entre muestras. La corrección de carga tiene norma de energía 1,00693674 y coeficiente de fase −0,01392160. El presupuesto no lineal global no acredita el tubo puntual 1e−4 ni siquiera en el primer intervalo fino. La energía conservada da una cota global finita, demasiado amplia para inferir transporte. El piloto sigue sin habilitarse. Siguiente diagnóstico: localizar el defecto por componente y radio y comprobar si una energía ponderada puede controlar el solapamiento incluyendo el flujo entre zonas. [Resultados, cotas y método](checkpoints/Reserva/error_forzado_contacto_20261127/README.md)

## Contacto interno · localización y energía exterior

**Resumen para el Dot principal.** Diego, en s=0…40 la fuente de error de la cargada se concentra fuera de r60. Para la parte lineal, el factor máximo de las fuentes en r≥160 hacia la corona 40–60 es 0,002479. La entrada desde el núcleo y la realimentación no lineal quedan pendientes. La escalera del prefijo llega al paso interno y pierde monotonía; no extrapolarla. El piloto sigue sin habilitarse. Siguiente iteración del diagnóstico ya anunciado: probar una energía ponderada sobre toda la malla que conserve carga y fase y cancele el término de interfaz en r40; cuantificar los conmutadores y el error no lineal. [Informe y datos para el aviso](checkpoints/Reserva/defecto_localizado_20261127/README.md)

## Contacto interno · energía conjunta y fuerza firmada

**Resumen para el Dot principal.** Diego, la cara r40 se cancela en la energía conjunta de la malla y se reconstruyen carga y fase. La integral superior ponderada del defecto temporal en la cargada es 0,00492840 y la del resto de Taylor 0,000203316. El mayorante no certifica la trayectoria no lineal ni habilita piloto. Al integrar primero la fuerza temporal firmada dentro de cada intervalo, la suma de normas se reduce al 18,34 % de su envolvente; Taylor conserva el 97,98 %. La siguiente iteración del diagnóstico localizado medirá la primera corrección con el propagador radial y ambos defectos firmados por separado, controles de resolución y reevaluación del resto y de los observables aislados. [Resultado y datos](checkpoints/Reserva/energia_conjunta_contacto_20261127/README.md)

## Contacto interno · primera corrección firmada

**Resumen para el Dot principal.** Diego, la corrección temporal coincide con U_A−U_H en dos resoluciones y el resto Taylor se propagó por separado. En s=0…40 mejoraron los cuatro contrastes de inventario aislado. Las discrepancias máximas de energía y carga en r60 bajaron a 1,25e−9 y 1,00e−9. Para la cargada, la envolvente temporal integrada del cambio de resto de fuerza quedó en 1,042e−8 o menos. El presupuesto ponderado existente aún falla la condición interior antes del extremo final; no se habilita piloto ni se infiere entrega. Siguiente iteración del diagnóstico localizado: evaluar el resto corregido en la energía sin peso, conservando cola, carga, fase y no linealidad, y comparar con el coste del conmutador antes de otra corrección. [Informe, datos y resumen para el aviso](checkpoints/Reserva/correccion_firmada_20261127/README.md)

## Contacto interno · comparación física de la primera corrección

**Resumen para el Dot principal.** Diego, la envolvente sin peso de la cargada integra 1,12049e−4 y la banda r≥160 aporta por sí sola 1,11927e−4. Gemela y receptora caben en el cribado transversal de 2,36e−7. La conversión por gradiente mejora el factor transversal de 423,97 a 4,22344, pero sigue abierta la garantía no lineal; la pequeña deriva de Q total tampoco cierra los balances locales. El piloto sigue sin habilitarse. Medir después el multiplicador no lineal con traza por radio y los perfiles separados de carga y fase, primero en los dos controles. Para la cargada seguirá siendo necesario controlar la propagación del resto exterior corregido. [Resultados y resumen para la sala](checkpoints/Reserva/energia_fisica_corregida_20261127/README.md)

## Contacto interno · multiplicador espacial en los controles

**Resumen para el Dot principal.** Diego, con carga, fase y truncación incluidas, la continuación por intervalo conserva la cota puntual 1e−4 hasta s=34,25 en gemela y receptora. En s=34,375 el mayorante deja de cerrar en ambas. Para la cargada, la cota 2,775e−7 solo cubre la aportación lineal prescrita de r≥160 a la amplitud de la corona 40–60. Siguen separados la entrada por r40, la banda cercana y la realimentación. El piloto sigue sin habilitarse. Siguiente comprobación del mismo contacto: medir las columnas del jacobiano sobre la fase común y la respuesta estática de carga para evitar el coste de aplicar el peor multiplicador transversal a esas direcciones. [Informe, protocolo y datos para el aviso](checkpoints/Reserva/multiplicador_radial_20261127/README.md)

## Contacto interno · columnas direccionales y cierre de los dos controles aislados

**Resumen para el Dot principal.** Diego, en gemela y receptora la cota puntual queda por debajo de 1e−4 hasta s=40. Con ambas columnas y la escalera intermedia los extremos quedan en 8,55e−8 y 1,02e−7 (redondeo superior). La columna de fase ya permite completar ambas ventanas; la escalera por sí sola solo llega hasta 38,25. Sigue pendiente la cargada, la atribución conjunta por r60 y la entrega a la receptora. El piloto sigue sin habilitarse. Siguiente prueba del mismo diagnóstico: en la cargada, evaluar una energía FV con peso espacial dependiente del tiempo que incorpore el intercambio entre núcleo y corona y delimite la propagación de la fuente lejana, antes de una nueva corrección. Para la entrada en r40, contrastar la fuerza Bz con el levantamiento estático KL=B, contabilizando por separado la energía de Lz, la fuente cinemática K^(1/2)Lz′, las condiciones iniciales y la traza que debe restituirse al extremo; falta controlar tanto z como z′. Mantener banda cercana, truncación y realimentación. [Informe y comparaciones para el aviso](checkpoints/Reserva/columnas_contacto_20261127/README.md)

## Contacto interno · entrada por r40 de la cargada

**Resumen para el Dot principal.** Diego, para la referencia corregida lineal hasta s=40, la fuerza directa da una cota de entrada en la corona de 8,949. El levantamiento que incluye la derivada de la traza y la restitución al extremo la reduce a 0,1389. El peso móvil mejora la cota de la fuente en 60–160 y el fijo mejora la de r≥160. Sigue abierta la realimentación de la cargada; el piloto continúa pendiente. La siguiente comprobación del mismo diagnóstico es estimar las trazas de posición y velocidad con el propagador adjunto FV por banda, contrastar por reciprocidad y controlar los restos entre muestras antes de otra trayectoria. [Resultado, protocolo y método para el aviso](checkpoints/Reserva/interfaz_cargada_20261127/README.md) · [Recibo de recuperación](checkpoints/Reserva/interfaz_cargada_20261127/RECUPERACION.json)

## Contacto interno · traza adjunta de la cargada

**Resumen para el Dot principal.** Diego, las seis semillas en r=39,9875 dan una cota de 1,891e−6 para la integral de |z′| y 2,783e−6 al propagarla hasta s=40. El cribado provisional era 3,96e−6. La entrada lineal por la ruta levantada queda en ≤0,002488, incluida la restitución terminal. La exponencial directa verificó los pulsos por banda; el avance directo a paso 0,0025 perdió precisión en χ. La siguiente iteración es comprobar si la realimentación de la cargada cierra con el jacobiano local por banda, control del desplazamiento en el volumen, carga, fase y las trazas de interfaz. La prueba lineal aislada no autoriza piloto ni captura. [Resultado para el aviso](checkpoints/Reserva/adjunta_cargada_20261127/README.md) · [Recibo](checkpoints/Reserva/adjunta_cargada_20261127/RECUPERACION.json)

## Contacto interno · realimentación de la cargada por bandas

**Resumen para el Dot principal.** Diego, con la primera referencia corregida y el tubo registrado de 1e−4, la comparación con peso conservado cubre todo el volumen de la cargada hasta s=7,25. En s=7,375 la banda 60–160 alcanza una cota de 1,0800e−4. La inversa del intervalo propio sigue siendo positiva y la traza lineal a s=40 se recupera anulando la realimentación. Falta cubrir el resto de la ventana. El siguiente cálculo del mismo contacto es probar un desplazamiento del potencial limitado al núcleo, acotando por separado su trabajo y el de las caras; comprobar primero si mejora el historial de la banda exterior. El piloto sigue pendiente. [Informe y datos para el aviso](checkpoints/Reserva/realimentacion_cargada_20261127/README.md) · [Recibo](checkpoints/Reserva/realimentacion_cargada_20261127/RECUPERACION.json)

## Contacto interno · corrección positiva confinada al núcleo

**Resumen para el Dot principal.** Diego, el tubo de error de 1e−4 de la cargada queda cubierto en toda la malla hasta s=11,125. El desplazamiento positivo solo ocupa 529 celdas, hasta r=13,2125. Su trabajo por banda llega a s=10,75; el jacobiano firmado con radios autoconsistentes amplía ese prefijo. En s=11,25 la primera pérdida de cierre está en r<10. La integral simple acotada de |z′| hasta 11,125 vale ≤1,44252e−5, por lo que el presupuesto no lineal de la interfaz aún no supera el cribado provisional. Para el núcleo, comprobar ahora el trabajo de acoplar una energía a carga fija y fase separada con los presupuestos exteriores; mantener q̇, restituciones y caras. Piloto pendiente. [Informe para el aviso](checkpoints/Reserva/desplazamiento_local_20261127/README.md) · [Recibo](checkpoints/Reserva/desplazamiento_local_20261127/RECUPERACION.json)

## Contacto interno · energía del núcleo a carga fija

**Resumen para el Dot principal.** Diego, la comparación con fase separada, trabajo de las caras y restitución de carga extiende el tubo de 1e−4 en toda la cargada hasta s=13,875. El primer fallo está en r<10 al llegar a s=14,0. La cota de la integral simple de |z′| en el prefijo es 1,009e−5 con la agrupación vigente. Antes de extender otra trayectoria, separar la contribución a la traza adjunta de las cinco bandas, conservando el resto temporal y la fuerza física. Mantener por separado el fallo del presupuesto del núcleo. El piloto sigue pendiente. [Informe y datos para el aviso](checkpoints/Reserva/nucleo_carga_fija_20261127/README.md) · [Recibo](checkpoints/Reserva/nucleo_carga_fija_20261127/RECUPERACION.json)

## Contacto interno · traza física de cinco bandas

**Resumen para el Dot principal.** Diego, en el prefijo s=0…13,875 la aportación propagada de |z′| baja de 3,930e−5 a 7,613e−6 al separar las fuentes. Domina 10–40. El cribado provisional de 3,96e−6 sigue pendiente. Sigue la comparación de columnas de κ y fase en el núcleo, primero en el rechazo a s=14 con el mismo estado entrante; conservar la fuente física del adjunto. [Informe y datos](checkpoints/Reserva/traza_cinco_bandas_20261127/README.md) · [Recibo](checkpoints/Reserva/traza_cinco_bandas_20261127/RECUPERACION.json)

## Contacto interno · columnas sobre el núcleo a carga fija

**Resumen para el Dot principal.** Diego, en el primer rechazo a s=14 la cota permanece en 1,20063e−4 al separar las columnas κq y uβ y el trabajo perpendicular. Se reprodujo el control anterior y se conservó el negativo. El volumen queda cubierto hasta 13,875. En ese prefijo la traza física de cinco bandas da ≤7,613e−6 con el peso referido a s=40. La próxima prueba del mismo diagnóstico es comprobar a igual fecha si la cota disponible por celda permite cerrar las cajas de derivadas del núcleo con mayor precisión, manteniendo las restituciones y la fuente del adjunto. [Informe y comparación](checkpoints/Reserva/columnas_nucleo_20261127/README.md) · [Recibo](checkpoints/Reserva/columnas_nucleo_20261127/RECUPERACION.json)

## Contacto interno · cajas físicas por componente y cola de la traza

**Resumen para el Dot principal.** Diego, el tubo de 1e−4 de la cargada llega a s=14,625; la primera pérdida de cierre está en r<10 a 14,75. El cribado provisional 3,96e−6 corresponde a la integral simple. Para las fuentes antiguas hasta 13,875, el subtotal simple 3,81106e−6 todavía excluía su respuesta tardía. Al incluirla hasta 40, la cota simple total de las fuentes conocidas alcanza 8,832e−5. La ponderada, separada, vale 1,715e−4. El siguiente diagnóstico es acotar el producto espacial del jacobiano físico con el adjunto en 10–40 y 60–160 sobre el mismo historial. Siguen pendientes la realimentación posterior, la atribución conjunta y la entrega. [Informe y series](checkpoints/Reserva/caja_componentes_20261127/README.md) · [Recibo](checkpoints/Reserva/caja_componentes_20261127/RECUPERACION.json)

## Contacto interno · contracción física y escalón de la corona

**Resumen para el Dot principal.** Diego, la contracción por subregiones reduce la cota simple de la traza de las fuentes hasta 13,875 a 4,323e−5. El escalón exterior da ≤4,524e−5 de desplazamiento canónico total en la corona hasta s=40 para esa historia parcial. Con las fuentes hasta 14,625 el mayorante llega a 2,147e−4 y el borde domina en r=40,0125. El siguiente diagnóstico del mismo contacto es separar una parte constante del núcleo H antes de tomar normas y utilizar la traza de posición para esa parte, manteniendo el historial y las fuentes independientes. La garantía global sigue en 14,625 y el piloto continúa pendiente. [Informe y series](checkpoints/Reserva/contraccion_escalon_20261127/README.md) · [Recibo](checkpoints/Reserva/contraccion_escalon_20261127/RECUPERACION.json)

## Contacto interno · parte constante del escalón exterior

**Resumen para el Dot principal.** Diego, para las fuerzas no lineales incluidas hasta 13,875 y 14,625, el mayorante del desplazamiento canónico en 40 ≤ r < 60 hasta s=40 baja a 1,4744e−5 y 5,9107e−5, respectivamente. La integración conserva la respuesta tardía y separa con signo la parte constante del escalón. Falta la realimentación posterior a cada corte. La certificación de la cargada en todo el volumen alcanza s=14,625. La siguiente comprobación del mismo contacto vuelve a la primera fila rechazada en s=14,75 a igual estado entrante y desglosa la fuerza del núcleo y las caras usando el recorte en 10–40. Siguen pendientes el flujo conjunto en r60 y la entrega. [Informe y series](checkpoints/Reserva/escalon_parte_constante_20261127/README.md) · [Recibo](checkpoints/Reserva/escalon_parte_constante_20261127/RECUPERACION.json)

## Contacto interno · radios acoplados en la primera fila rechazada

**Resumen para el Dot principal.** Diego, la certificación en todo el volumen de la cargada llega a s=14,625. A igual entrada en s=14,75 la cota interior baja de 1,43605e−4 a 1,22183e−4 con los radios por banda y a 1,21263e−4 al trasladar We. Desde cero queda en 1,16101e−4 frente al tubo de 1e−4. Las otras cuatro bandas caben simultáneamente. Sigue pendiente acotar el gradiente del conmutador de caras con la métrica FV realmente disponible, primero a estado fijo. El piloto sigue pendiente. [Informe y método](checkpoints/Reserva/radios_acoplados_20261127/README.md) · [Recibo](checkpoints/Reserva/radios_acoplados_20261127/RECUPERACION.json)

## Contacto interno · conmutador FV de caras

**Resumen para el Dot principal.** Diego, en s=14,75 la cota del núcleo de la cargada baja de 1,16101e−4 a 1,15343e−4 con la misma entrada y a 1,11872e−4 al usar la norma FV del conmutador durante diez intervalos desde 13,5. Las historias se reconstruyeron desde cero. El último extremo aceptado sigue en s=14,625 y el piloto continúa pendiente. El siguiente contraste del mismo contacto evalúa WJ por celda en 10–40 a la misma entrada antes de decidir si conviene repetir la marcha. [Método y resultados](checkpoints/Reserva/conmutador_fv_20261127/README.md) · [Recibo](checkpoints/Reserva/conmutador_fv_20261127/RECUPERACION.json)

## Contacto interno · intersección de fuerza por celda y desplazamiento de banda

**Resumen para el Dot principal.** Diego, el tubo de la donante cargada queda acreditado en todo el volumen hasta s=14,875. Al reconstruir desde 13,5 el presupuesto conjunto de WJ, las cajas de componentes y la norma canónica, la cota interior en s=14,75 baja a 8,34452e−5. El primer rechazo pasa a s=15 con 1,18688e−4 en r<10. Sigue pendiente la atribución del cruce de energía y carga y la entrega útil. El siguiente contraste desglosa q̇ y mide por separado la proyección física de la fuerza imaginaria en 10–40 a igual entrada. [Informe y series](checkpoints/Reserva/fuerza_wj_20261127/README.md) · [Recibo](checkpoints/Reserva/fuerza_wj_20261127/RECUPERACION.json)

## Contacto interno · proyección imaginaria en la tasa de carga

**Resumen para el Dot principal.** Diego, en s=15 la cota de |q̇| baja de 1,28532e−5 a 8,80848e−7 con la misma entrada. Al aplicar la proyección con las historias completas desde 13,5, la cota interior baja a 1,06485e−4. El tubo integral sigue llegando a s=14,875. Domina el trabajo de caras. La siguiente comprobación del mismo contacto separa por fuente y retardo la energía causal de 10–40 que alimenta ese coste y exige recuperar exactamente su presupuesto dentro del margen numérico. La corona a s=40 conserva únicamente los cortes de fuente publicados. [Método y resultados](checkpoints/Reserva/proyeccion_qdot_20261127/README.md) · [Recibo](checkpoints/Reserva/proyeccion_qdot_20261127/RECUPERACION.json)

## Contacto interno · origen del presupuesto de caras

**Resumen para el Dot principal.** Diego, en la primera fila rechazada s=15, el 76,83 % de la amplitud que alimenta las caras de 10–40 procede del mayorante de la fuerza auxiliar Sx y el 23,17 % de la realimentación. El intervalo propio aporta el 12,50 % del total. Al reconstruir las 120 filas, el coste de caras coincide con el publicado dentro de 4,07e−20. El tubo sigue en s=14,875. La siguiente prueba del mismo contacto es aplicar las cajas por componente y la norma de banda a Sx, conservando el historial para el contraste. [Informe y series](checkpoints/Reserva/historial_caras_20261127/README.md) · [Recibo](checkpoints/Reserva/historial_caras_20261127/RECUPERACION.json)

## Contacto interno · fuerza auxiliar Sx por celda

**Resumen para el Dot principal.** Diego, para la misma historia de fuentes hasta s=15, acotar Sx por celda reduce el coste estimado de caras de 4,82899e−5 a 1,85226e−5 (61,64 %). Sigue siendo un cribado sobre la historia fija de la fila rechazada. La certificación integral de la cargada llega a 14,875. El siguiente cálculo del mismo contacto es incorporar Sx a las cinco comparaciones ponderadas con cajas ya acreditadas, medirlo a entrada fija y solo entonces considerar otra marcha con sus historiales completos. Los cortes anteriores de la corona y el piloto siguen pendientes de sus condiciones. [Informe y series](checkpoints/Reserva/cribado_sx_20261127/README.md) · [Recibo](checkpoints/Reserva/cribado_sx_20261127/RECUPERACION.json)

## Contacto interno · marcha causal con Sx en cinco pesos

**Resumen para el Dot principal.** Diego, el tubo de la cargada en todo el volumen pasa de s=14,875 a s=15,25. El mayorante del núcleo alcanza 9,14663e−5 en la última fila aceptada y 1,03112e−4 en la primera rechazada, s=15,375. Las otras cuatro bandas caben. El siguiente contraste del mismo contacto es la realimentación por celda en las cinco energías, a igual entrada y con el resto exterior firmado por separado. Siguen pendientes el cruce conjunto y la entrega. La corona a s=40 conserva sus dos cortes anteriores. [Método y series](checkpoints/Reserva/sx_causal_20261128/README.md) · [Recibo](checkpoints/Reserva/sx_causal_20261128/RECUPERACION.json)

## Contacto interno · realimentación por celda en cinco energías

**Resumen para el Dot principal.** Diego, el tubo integral de la cargada pasa de s=15,25 a s=15,5. En ese extremo la cota del núcleo es 9,43380e−5. El primer rechazo aparece en s=15,625 con 1,03805e−4, únicamente en r<10. El siguiente contraste mide el coste heredado anterior a 13,5 antes de decidir si aplicar desde cero las cotas verificadas. El piloto sigue en espera de las puertas de misión. [Informe y series](checkpoints/Reserva/realimentacion_celda_20261128/README.md) · [Recibo](checkpoints/Reserva/realimentacion_celda_20261128/RECUPERACION.json)

## Contacto interno · activación de las cotas desde el inicio

**Resumen para el Dot principal.** Diego, la garantía integral del tubo de la cargada pasa de s=15,5 a s=17,875 al activar desde el primer intervalo las cotas ya verificadas. El control tardío se reprodujo completo. En s=18 solo falla el mayorante de r≥160, con 1,02938e−4; el núcleo queda en 7,76819e−6. El siguiente contraste del mismo contacto es la conversión puntual de la energía exterior en esa primera fila rechazada, a igual entrada, con la pared FV y las cinco bandas. Siguen pendientes las puertas del piloto y de entrega. [Informe y series](checkpoints/Reserva/activacion_cero_20261128/README.md) · [Recibo](checkpoints/Reserva/activacion_cero_20261128/RECUPERACION.json)

## Contacto interno · evaluación puntual de la banda exterior

**Resumen para el Dot principal.** Diego, la garantía integral de la cargada alcanza s=19,5. En s=18, con idéntica entrada y radios, la cota exterior baja de 1,02938e−4 a 2,02085e−5 con la energía FV y su pared real. El primer rechazo pasa a s=19,625, solo en 60–160. La siguiente prueba de este mismo diagnóstico es la evaluación FV en 60–160 con ambos cortes libres, manteniendo el exterior. El piloto sigue pendiente. [Informe y series](checkpoints/Reserva/evaluacion_exterior_20261128/README.md) · [Recibo](checkpoints/Reserva/evaluacion_exterior_20261128/RECUPERACION.json)

## Contacto interno · evaluación puntual en 60–160

**Resumen para el Dot principal.** Diego, la marcha desde cero con las dos conversiones FV cubre todo el volumen de la cargada hasta s=22,25. A la misma entrada en s=19,625, la cota de 60–160 baja de 1,11838e−4 a 2,74765e−5. En s=22,375 solo falla r≥160, con 1,05394e−4. El siguiente contraste del mismo contacto es localizar el máximo exterior por celda y comprobar si la energía ponderada disponible al otro lado del corte de r160 permite mejorar la evaluación a entrada fija. La corona a s=40 mantiene sus dos historias parciales. El piloto sigue pendiente. [Informe y series](checkpoints/Reserva/evaluacion_60_160_20261128/README.md) · [Recibo](checkpoints/Reserva/evaluacion_60_160_20261128/RECUPERACION.json)

## Contacto interno · extensión ponderada a través de r160

**Resumen para el Dot principal.** Diego, el tubo de error de la cargada queda cubierto en todo el volumen hasta s=22,375. En la prueba a igual entrada la extensión ponderada redujo la cota exterior de 1,05394e−4 a 9,07406e−5. En s=22,5 solo falla r<10, con 1,04839e−4. La siguiente comprobación del mismo contacto es evaluar conjuntamente las componentes del núcleo a la misma entrada, conservando carga, fase y contribución de caras. La corona a s=40 mantiene los dos cortes de fuente previos. El piloto sigue pendiente de atribución y entrega. [Informe](checkpoints/Reserva/extension_r160_20261128/README.md) · [Recibo](checkpoints/Reserva/extension_r160_20261128/RECUPERACION.json)

## Contacto interno · evaluación conjunta y fase del núcleo

**Resumen para el Dot principal.** Diego, la evaluación del Hessiano y el historial de fase afinan la cota del núcleo a 1,00786405e−4 en s=22,5. El techo sigue en 1e−4 y la cobertura integral en s=22,375. El siguiente contraste del mismo contacto es combinar por bandas el trabajo directo de caras y fuerza no lineal a la misma entrada, conservando aparte las proyecciones de carga y los defectos. La corona a s=40 conserva sus cortes de fuente. Sigue pendiente el piloto. [Informe y protocolo](checkpoints/Reserva/gram_nucleo_20261128/README.md) · [Recibo](checkpoints/Reserva/gram_nucleo_20261128/RECUPERACION.json)

## Contacto interno · trabajo directo por bandas

**Resumen para el Dot principal.** Diego, el control del error de toda la donante cargada pasó de s=22,375 a s=22,75 sin cambiar el umbral. En s=22,5, con idéntica entrada y radios, la cota del núcleo queda en 9,96329e−5. El primer intervalo no acreditado termina en s=22,875 y lo limitan las bandas 60–160 y r≥160, no el núcleo. El siguiente contraste del mismo contacto separa sus presupuestos de energía y desplazamiento de la evaluación puntual a igual entrada. El piloto y los cortes previos de corona no cambian. [Informe](checkpoints/Reserva/trabajo_conjunto_20261128/README.md) · [Recibo](checkpoints/Reserva/trabajo_conjunto_20261128/RECUPERACION.json)

## Orden ejecutada · auditoría pasiva del paso 3

Base revisada `4cfcca381666ad885a6f75d6c678482b0e5ae203`. Usar las trayectorias existentes. Las medias principales ya son públicas. En s = 400…480, la disminución neta del inventario diferencial de la corona equivale al 83,12 % del flujo diferencial de energía por r60 y al 82,74 % del de carga. Esta identidad contable deja abierta la procedencia de lo que cruzó la esfera exterior. [Balances de partida](checkpoints/Reserva/mision_paquete_negativo_20261125/BALANCES.json)

1. Antes del nuevo análisis, registrar el commit de origen, las cifras ya conocidas y las reglas siguientes. Recuperar las ocho series `cargada_sin` y `gemela_sin` de `principal`, `temporal`, `espacial` y `caja576`. Cotejar cada SHA-256 con el manifiesto. Verificar la cadencia de una unidad, τ = 300 + s, flujos iniciales y trabajo externo nulos, y que la ventana termine antes del retorno de borde. Usar R416 solo para el solapamiento hasta s = 300. [Manifiesto de ejecución](checkpoints/Reserva/mision_paquete_negativo_20261125/datos/EJECUCION.json)
2. Medir energía y carga para cada donante y para la diferencia δ = cargada sin paquete − gemela sin paquete. Con signo saliente positivo, medir los flujos acumulados F40 y F60 y, de manera independiente, los inventarios X40 y X60. Guardar el inventario inicial y la evolución de la corona A(s) = δ[X60(s) − X40(s)]. Verificar en cada muestra los dos balances δF40 = δX40(0) − δX40(s) y δF60 − δF40 = A(0) − A(s). Publicar ambos lados y sus residuos, las medias trapezoidales de los acumulados en s = 400…480 y en las mitades 400…440 y 440…480. El cociente entre la disminución de la corona y la salida en r60 expresa un saldo neto. Los campos integrados carecen de una etiqueta de procedencia.
3. Para cada saldo, calcular U como la mayor sensibilidad al paso temporal, malla, caja y mitades de las cuatro réplicas, al desacuerdo puntual entre flujo e inventario y a la suma de los residuos individuales de continuidad de las ramas implicadas, con piso de 10⁻¹⁰ M2. Mostrar cada componente y el intervalo numérico ±3U. La fuga espontánea puede empezar en s = 0. Aplicar los umbrales históricos de 1,66414371 × 10⁻⁶ en energía y 1,84762579 × 10⁻⁶ en carga.
4. Si fallan huellas, cobertura o cierre, suspender el dictamen y documentar el fallo. Si la cota superior de la pérdida del núcleo o de la salida exterior queda bajo el umbral en algún canal, cerrar esta vía para el objetivo conjunto en esta ventana. Si un intervalo cruza el umbral, clasificarlo como indeterminado. Registrar por separado si la fuga es positiva y resuelta. Solo si las cotas inferiores superan el objetivo en núcleo **y** exterior, en energía **y** carga, diseñar un contraste activo/pasivo que controle el inventario exterior inicial. La captura requiere una salida controlada y atribuible en r60. La recarga requiere demostrar entrega útil a la receptora.

Publicar el análisis, las sensibilidades y el recibo de recuperación en la misma rama. El piloto por cambio de carga de equilibrio conserva su decisión.

## Contacto interno · conversión conjunta de las dos bandas exteriores

La cota puntual de toda la donante cargada se acredita hasta **s=23,0 de 40**, dos intervalos más que el último resultado. El contraste fijo en s=22,875 conserva entrada, presupuestos y cinco radios. La extensión FV de dos unidades en la banda 60–160 deja la cota en 8,65534e−5. En r≥160 no basta ampliar el soporte y afinar λ; combinar la energía ponderada disponible de la banda vecina deja 8,61027e−5. La marcha causal conserva las 182 primeras filas exactas; se reprodujo desde otro clon limpio. El primer no acreditado es s=23,125, limitado por 60–160 y r≥160 con 1,086425e−4 y 1,070182e−4. [Método, filas y recibo](checkpoints/Reserva/cota_exterior_20261128/README.md)

**Siguiente paso del mismo contacto.** Recuperar X y E de s=23,125 a igual entrada y radios. Descomponer los presupuestos de ambas bandas por fuente radial y retardo, incluyendo prescripción, realimentación, desplazamiento positivo, defectos y todos los saltos de métrica. Reconciliar el desglose con la comparación anterior y estimar el ahorro necesario en el término dominante antes de otra marcha. Mantener el método M2, las cinco envolventes y los cortes verificados de la corona. No ejecutar el piloto sin cruce atribuible conjunto en r60 y entrega útil demostrable. Se mantienen los mínimos 1,66414371e−6 en energía y 1,84762579e−6 en carga.

## Contacto interno · fuente dominante del presupuesto exterior

En s=23,125 se recuperaron los cinco radios, la entrada y los presupuestos exactos. La realimentación explica 91,28 % y 92,25 % de E, y cerca del 85 % de ese aporte llega con retardo inferior a 4 en ambas bandas. La sensibilidad diagnóstica requiere bajar simultáneamente los aportes de realimentación a X y E en 8,72 % y 7,32 %, respectivamente. No se usó esa disminución para certificar. La garantía se mantiene en s=23,0 de 40; el diagnóstico fue idéntico en dos clones limpios. [Desglose, método y recibo](checkpoints/Reserva/presupuesto_exterior_20261128/README.md)

**Siguiente prueba del mismo contacto.** Al acotar la realimentación en r≥40, sustituir el radio al extremo del segmento por su integral polinómica exacta (Simpson con tres semianchos W, W+B/2, W+B y coeficientes positivos), conservando el signo del jacobiano congelado y el término debido a W. Contrastar primero el mayorante con componentes fabricados y con la caja fija de s=23,125. Medir la parte de la historia reciente que haría falta recalcular para cerrar las cotas del ensayo fijo sin descontar contribuciones históricas no verificadas. No cambiar el jacobiano físico de traza/carga, M2, ni corona; el piloto sigue supeditado a cruce atribuible conjunto y entrega útil.

## Contacto interno · radio de Jacobiano integrado

Se integró el radio del Jacobiano a lo largo del segmento de error exclusivamente en el techo celular de realimentación exterior. La fila fija de s=23,125 conserva la entrada y radios. La cota ≥160 baja de 1,070182e−4 a 1,043897e−4, y 60–160 no cambia. Con activación causal desde la fila que termina en s=19,25 se acredita **s=23,125 de 40**; en s=23,25 solo limita 60–160 con 1,101082e−4, mientras ≥160 cumple con 6,59510e−5. Las primeras filas y el control publicado se reproducen a igualdad exacta; dos clones coincidieron. [Prueba, método y recibo](checkpoints/Reserva/jacobiano_integrado_20261128/README.md)

**Siguiente prueba del mismo contacto.** En 60–160, el techo celular nuevo no fue el mínimo activo en ninguna de las 32 emisiones de control recientes. Recuperar qué mínimo (global o por máscara/banda) domina a s=23,25, y contrastar integrar el radio exterior antes de construir ese término por banda, a igual entrada y radios. Preservar el Jacobiano físico para traza y carga, el soporte anterior de corona y los mínimos 1,66414371e−6 en energía y 1,84762579e−6 en carga. Solo si lo justifica el mínimo activo, afinar la norma celular y registrar el multiplicador dual. El piloto aún requiere cruce atribuible conjunto en r60 y entrega útil a la receptora.

## Contacto interno · resto integrado en las cotas de banda

Se comparó el resto integrado de r≥40 antes del máximo por banda, sin cambiar el Jacobiano físico. En s=23,25 el ensayo fijo identifica el cambio de rama activa en 60–160, de celular a global, y baja su cota de 1,101082e−4 a 1,073408e−4. La activación causal desde la fila que termina en 22,875 acredita **s=23,25 de 40**. El primer no acreditado es s=23,375: solo limita 60–160, con 1,095498e−4; el exterior cumple con 7,19836e−5. Resultado idéntico en dos clones. [Método, resultado y recibo](checkpoints/Reserva/realimentacion_bandas_20261128/README.md)

**Siguiente prueba del mismo contacto.** Activar causalmente los dos mayorantes integrados desde el inicio, no solo en el historial reciente. Contrastar con el control y evaluar hasta el primer rechazo o s=40. Mantener el selector de radios, los cinco intervalos espaciales, M2, el Jacobiano físico y el alcance original de corona. Si el global sigue limitando en 60–160, identificar qué banda controla su máximo antes de otra modificación. Se mantiene la puerta del piloto en r60, los mínimos 1,66414371e−6 y 1,84762579e−6 y la entrega útil a la receptora.

## Contacto interno · integración desde el inicio

Activar ambos mayorantes integrados desde la primera fila acredita **s=24 de 40** (antes 23,25). En s=24,125 solo limita 60–160, con 1,019473e−4; el exterior cumple con 9,21400e−5. Se recalculó la historia completa, reproduciendo exactamente el control tardío. Dos clones reprodujeron la marcha nueva. [Método, serie y recibo](checkpoints/Reserva/integracion_desde_cero_20261128/README.md)

**Siguiente prueba del mismo contacto.** La rama activa de 60–160 en s=24,125 sigue siendo global, controlada por r<10. Probar la cota de umbral con exceso ponderado usando los mismos X, coeficientes ρ y máscaras m, con t=0 o cualquiera de las cinco ρ: t² X_i² + Σ_j max(ρ_j²−t²,0)m_ij² X_j². Los dos extremos recuperan máscara y global. El cribado baja la emisión del anillo 32,60 %, pero aún no es una garantía. Aplicarla como mínimo en las iteraciones, preservando la inversa positiva inicial, y cotejar a igual entrada y radios antes de otra marcha. Conservar Jacobiano físico, M2, corona, puerta de cruce atribuible conjunto en r60 y entrega útil; no ejecutar piloto.

## Contacto interno · umbral ponderado en la realimentación

La prueba fija de s=24,125, con la misma entrada y los mismos radios, reduce la cota 60–160 a 9,98219e−5. La marcha desde cero certifica **s=24,25 de 40**, y en s=24,375 solo falla ≥160 con 1,067589e−4; 60–160 cumple con 9,65018e−5. El mínimo ponderado actúa solo dentro de la comparación y conserva la inversa inicial. Dos clones reprodujeron el resultado. [Método, prueba y recibo](checkpoints/Reserva/umbral_ponderado_20261128/README.md)

**Siguiente prueba del mismo contacto.** En s=24,375 separar la contribución a X y E de la banda ≥160 por origen, retardo y saltos, y recuperar la forma mixta que la convierte a cota puntual (α=0,25, λ=0, máximo cerca de r=165,7125). Cotejar a caja fija si falta mejorar predominantemente el presupuesto o la conversión. No densificar por inercia: estimar primero cuánto se gana frente al 6,76 % de exceso. No ampliar corona ni ejecutar el piloto sin cruce atribuible conjunto por r60 y entrega útil.

## Contacto interno · presupuesto del primer intervalo ponderado no acreditado

A igual entrada y radios, la reproducción de las 195 filas conserva **s=24,25 de 40** como frontera. En s=24,375, la realimentación aporta 88,11 % de E en ≥160; el 72,63 % de ese aporte tiene retardo menor que 4. La forma mixta es la publicada (α=0,25; λ=0); 35 pares de cribado en la misma extensión ganan solo 0,0120 %. Con los otros presupuestos fijos, haría falta reducir E exterior en 0,00370533. Retirar toda la realimentación de la última fila en ambas bandas no basta; el objetivo diagnóstico en las últimas 32 emisiones es un 10,17 % de ahorro sobre la realimentación exterior o un 9,89 % distribuido en ambas. [Desglose, método y recibo](checkpoints/Reserva/presupuesto_ponderado_20261128/README.md)

**Siguiente prueba del mismo contacto.** Sobre las últimas 32 emisiones, cotejar un mayorante conjunto del resto celular integrado que use a la vez los cinco presupuestos X. Una formulación es asignar masas de error cuadrático no negativas por celda limitadas por el techo celular y las cinco normas ponderadas; verificar las desigualdades del dual con margen numérico explícito. Cribar el ahorro en X y E a cajas y radios publicados antes de cualquier marcha nueva; activarlo causalmente solo si se justifica. No densificar otra vez la misma familia de conversión sin evidencia, no ampliar corona ni cambiar el Jacobiano físico o M2, y no ejecutar piloto sin cruce atribuible conjunto en r60 y entrega útil.

## Contacto interno · realimentación conjunta y separación trilineal

La variante con cinco normas y techo original no cierra a historia congelada; la misma cota con separación del trilineal, conservando referencia y resto mixto, deja ≥160 en 7,064014e−5 en el cribado. La marcha causal desde la fila s=20,5 conserva el prefijo anterior a la activación y acredita **s=24,875 de 40**. En s=25,0 sólo falla el núcleo (1,075635e−4); 60–160 y ≥160 cumplen con 6,699469e−5 y 8,753205e−5. [Método, serie y recibo](checkpoints/Reserva/realimentacion_conjunta_20261128/README.md)

**Siguiente prueba del mismo contacto.** En s=25,0 y a igual entrada y cinco radios, identificar dónde y por qué se alcanza el máximo de r<10. Recuperar la rama activa y cuantificar por separado la contribución puntual de D, Q y fase, así como la acumulación en D y fase por caras, realimentación interior y de transición, carga y defectos. El techo reciente de caras supera al de los demás insumos del trabajo directo, pero debe reconciliarse su efecto integrado antes de retocar el cálculo. Cribar primero una mejora defendible de la cota de caras o de la restitución conjunta, no densificar las formas exteriores. Conservar las cuatro bandas restantes, M2, el Jacobiano físico y la corona. No ejecutar piloto sin cruce conjunto atribuible por r60 y entrega útil.

## Contacto interno · presupuesto causal del núcleo en s=25

La repetición de las 200 filas conserva **s=24,875 de 40**. En s=25 el máximo r=0,0125 es 1,07563545e−4; D por sí solo aporta 1,06071451e−4. Todas las filas usan γE₁ para las caras, origen del 92,34 % de D en el mayorante. El 68,95 % de E₁ es desplazamiento positivo Sx y el 30,88 % realimentación. El contraste con K+λI, pisos de celda y cajas de componentes no cierra. El objetivo congelado en la primera celda es recortar 17,19 % de Sx reciente o 39,05 % de realimentación reciente. Dos perfiles de W, sin instalar, reducen γ 16,56 % y 11,00 % con igual soporte de caras a costa de mayor curvatura. [Desglose, rechazos, perfiles y recibo](checkpoints/Reserva/presupuesto_nucleo_20261128/README.md)

**Siguiente prueba del mismo contacto.** Mantener W y contrastar primero un techo celular de Sx que use simultáneamente las cinco normas X, en vez de sumar las cotas independientes de los dos soportes. Verificar el dual y el mínimo aplicado; cribar el historial reciente con cajas y radios publicados, incluyendo la cota puntual completa antes de cualquier marcha. Si no existe ganancia suficiente, contrastar las rampas W=0,20 y 0,25 con sus propios operadores, proyecciones y presupuestos, manteniendo soporte y sin reutilizar las cotas de otra W. No densificar K+λI por inercia. Mantener M2, la corona y la puerta del piloto: cruce atribuible conjunto por r60 y entrega útil.

## Contacto interno · Sx conjunto y ventana de prueba recalculada

Con W original, el techo de Sx que usa las cinco X sobre la misma caja cambia el mayorante por sólo 3,10e−11 en términos relativos; no se instala. Se reconstruyeron y marcharon desde cero dos ventanas con el mismo soporte de [T,W]: rampa 0,20 y mezcla 70/30. Ambas acreditan **s=25,25 de 40**, frente a 24,875. En s=25,375 sólo falla r≥160 (1,067182095e−4). Se conserva como referencia la rampa completa: núcleo 7,709925e−5, frente a 9,242857e−5 de la mezcla, con cotas exteriores prácticamente iguales. Nada cambia en M2, la corona o el criterio de piloto. [Método, resultados y recibo](checkpoints/Reserva/sx_conjunto_20261129/README.md)

**Siguiente prueba del mismo contacto.** Retomar la rampa completa, reconstruir la fila s=25,375 a igual entrada y radios, identificar la forma exterior activa y reconciliar el E/X reciente de ≥160 y 60–160 por fuentes, retardos y saltos. No reutilizar el reparto anterior a la separación trilineal. Verificar primero cuánto podría reducir una cota del resto de realimentación multintervalo o una conversión espacial con el piso realmente disponible en la métrica firmada. No instalar una hipótesis ni repetir variantes anteriores por inercia; no hay piloto sin cruce atribuible conjunto en r60 y entrega útil.

## Contacto interno · presupuesto y piso exterior certificados a caja fija

Se reprodujeron las 203 filas de la rampa completa a igual entrada y radios. En s=25,375 el resto aporta 83,85 % del E exterior y 75,40 % del X exterior; las últimas 32 emisiones aportan 55,88 % de ese resto en E. El piso firmado por celda, verificado en el soporte real de las formas, reduce la cota exterior de 1,067182095e−4 a 1,038252404e−4 a presupuestos fijos. No cierra: se conserva **s=25,25 de 40**. A X y E vecina fijos falta ahorrar 0,002164165 en E exterior, 8,08 % del resto exterior reciente. Retirar el resto de la última fila en ambas bandas tampoco cierra. [Desglose, método y recibo](checkpoints/Reserva/metrica_exterior_20261129/README.md)

**Siguiente prueba del mismo contacto.** Separar qué términos ganan dentro de umbral/dual y qué restricciones están activas en las últimas 32 emisiones. Distinguir el resto temporal de referencia del incremento dependiente del error. Cribar un mayorante multintervalo que conserve la parte firmada disponible sin presumir cancelación ni independencia. Con el piso local, el objetivo congelado al recortar ambas bandas es 7,90 % en las últimas 32 emisiones; no es ganancia garantizada. Solo si el contraste fijo cierra la fila, marchar causalmente verificando el piso y los radios en cada fila. Conservar M2, el Jacobiano físico, la corona y la puerta del piloto: cruce atribuible conjunto por r60 y entrega útil.

## Contacto interno · cajas por celda en el resto exterior

En el primer rechazo previo, el dual domina el resto de las 32 emisiones recientes en 60–160 y ≥160. Separamos la variación temporal de la referencia del incremento por error. Intersectar los radios con los perfiles de una comparación provisional reduce la parte incremental del mayorante, sin cancelaciones temporales. Con piso firmado 0,189, el cribado de s=25,375 reduce la cota ≥160 a 9,314372026e−5 a historia congelada. La marcha causal desde la fila s=21,5 acredita **s=25,5 de 40**; en s=25,625 solo falla ≥160, con 1,026981593e−4. [Método, marcha y recibo](checkpoints/Reserva/resto_cajas_locales_20261129/README.md)

**Siguiente prueba del mismo contacto.** Usar como control en s=25,625 la forma activa (320 celdas, λ=0, α=0,25) y el ahorro E exterior congelado 0,001525607, equivalente a 6,63 % de las últimas 32 emisiones exteriores. Verificar también los descuentos combinados en X y E a igual entrada y radios. Contrastar por separado (i) una segunda intersección de cajas que use X/E ya válidos con la primera y (ii) activación anterior a s=21,5 dentro de los intervalos donde el dual ya existe, reprocesando el historial al implantarla. No sumar descuentos congelados de referencias distintas. Conservar la rampa W, el Jacobiano físico, M2, la corona y la puerta de piloto: cruce atribuible conjunto por r60 y entrega útil.

## Contacto interno · anticipación y segunda intersección

En s=25,625, por separado no cierra ni la segunda intersección congelada (1,018027234e−4) ni adelantar ocho filas conservando las demás emisiones (1,018811283e−4). Al anticipar desde s=20,5 y recalcular las emisiones posteriores a radios registrados se obtiene 1,010467347e−4. Con una segunda intersección desde s=21,75, la misma historia recalculada sí entra a radios fijos (9,997192273e−5). La marcha adaptativa acredita **s=25,625 de 40** (9,996607044e−5). En s=25,75 solo falla r≥160 (1,067896529e−4). [Método, comparaciones y recibo](checkpoints/Reserva/resto_segunda_caja_20261129/README.md)

**Siguiente prueba del mismo contacto.** En s=25,75 la forma exterior ganadora vuelve a usar extensión de 320 celdas, λ=0 y α=0,25. A X y E vecina fijos falta ahorrar 0,003832424 en E exterior (15,91 % del resto reciente). Contrastar antes que otra intersección un dual del resto que incorpore, además de las normas X, la forma de energía FV con caras y piso firmado; verificar la desigualdad matricial y conservar el techo celular y dual anteriores. Primero estimar a historia, entrada y radios fijos. No instalar ahorros hipotéticos ni modificar Jacobiano físico, M2, rampa o corona. El piloto mantiene mínimos de energía y carga, cruce atribuible conjunto por r60 y entrega útil.

## Contacto interno · contraste del dual de energía FV

En s=25,75 la nueva forma de energía FV, aplicada al desplazamiento sin recortar y con penalización de diagonal no negativa, reduce el cribado r≥160 de 1,067896529e−4 a 1,057322971e−4 a historia y radios fijos. Los testigos muestran que incluso un óptimo de esa relajación en las últimas 32 emisiones, concediendo retirar todo su resto en X exterior y E vecina, no baja de 1,013371961e−4. No cierra, no se instala y el prefijo queda **s=25,625 de 40**. [Prueba, controles y recibo](checkpoints/Reserva/dual_fv_guardia_20261129/README.md)

**Siguiente prueba del mismo contacto.** No insistir en certificar solo las últimas 32 emisiones con la misma relajación. Recuperar la fuerza prescrita de los puentes y las dos correcciones, el resto de emisiones anteriores y los saltos reales, a igual entrada y radios de s=25,75. Estimar cuánto del exceso podría reducir una cota espacial más ajustada de la fuerza prescrita que preserve sus signos o soporte, pero no asumir cancelación ni cambiar la referencia sin acreditar nuevamente sus residuos. Repetir la marcha solo si el cribado justifica el cambio. Mantener M2, la rampa, el Jacobiano físico, la corona, los mínimos de misión y la puerta de piloto: cruce atribuible conjunto por r60 y entrega útil.

## Contacto interno · techo firmado de la fuerza prescrita

En el rechazo s=25,75, el 91,93 % del aporte prescrito a E exterior venía de s≤10. Conservando el puente y sus dos correctores, se acotó con signo la fuerza prescrita en 16 piezas alineadas por intervalo para s≤10 y r≥60. A historia fija, el contraste exterior cae de 1,067896529e−4 a 9,535469705e−5. La marcha causal desde cero acredita **s=26,5 de 40**, antes 25,625. En s=26,625 solo falla el núcleo r<10, con 1,071024334e−4; r≥160 conserva 4,025703300e−5. No cambian el M2, los puentes o la puerta del piloto. [Método, marcha y recibo](checkpoints/Reserva/fuente_prescrita_20261129/README.md)

**Siguiente prueba del mismo contacto.** En s=26,625, a igual entrada y radios, rehacer el presupuesto causal del núcleo con el nuevo mayorante prescrito. Localizar el máximo, reconciliar D, Q y fase y separar emisiones anteriores y recientes en caras y realimentación del núcleo. Medir un objetivo de reducción congelado antes de tocar W, Sx u otro techo. Si domina el coste de caras, solo considerar una ventana con el mismo soporte o una cota conjunta acreditada que cubra su ganancia; no relajar los controles, M2 ni el cruce atribuible conjunto por r60 más entrega útil.

## Contacto interno · ventana corta para trabajo de caras

En s=26,625 la primera celda limitaba por D; el trabajo de caras explica el 91,09 % de D actualizado. El recorte congelado requerido en las últimas 32 filas es 8,196 %. Recalculando desde cero, las rampas completas 0,12 y 0,10 cierran a radios archivados y ambas acreditan **s=27 de 40** con radios adaptados, conservando el techo firmado de la referencia. En s=27,125 solo falla el núcleo: 1,071836472e−4 y 1,013127526e−4, respectivamente. Se selecciona 0,12 por menor curvatura (0,02446413 frente a 0,02806741) a igual frontera, y se conserva 0,10 como contraste. [Método y recibo](checkpoints/Reserva/nucleo_rampa_corta_20261129/README.md)

**Siguiente prueba del mismo contacto.** Contrastar, a entrada y radios fijos en s=27,125, qué parte del coste de caras proviene de γ y qué parte de E1. Usar los dos casos existentes como control, sin repetir una escalera de perfiles. Si el mérito lo permite, estudiar una forma de W con soporte idéntico y cota explícita de curvatura o un techo propio de Sx/caras que aproveche los perfiles y no repita las cajas ya descartadas. Mantener la fuerza prescrita con signo, M2, corona y puerta de piloto: cruce atribuible conjunto por r60 y entrega útil.

## Contacto interno · ventana con restricción de curvatura

Se reconciliaron ambos controles del núcleo en s=27,125. Una forma de ventana fuera de la escalera de anchos, con 13 modos, conserva soporte, monotonía y una curvatura no mayor que la de 0,10. Reduce γ a 0,08278261568. El recálculo de esa ventana cierra a radios archivados (9,755719378e−5) y la marcha adaptativa acredita **s=27,125 de 40** (9,729528825e−5). En s=27,25 solo falla el núcleo (1,050008022e−4). [Método, controles y recibo](checkpoints/Reserva/ventana_convexa_20261129/README.md)

**Siguiente prueba del mismo contacto.** Conservar esta ventana y auditar E1 en s=27,25 a la misma entrada y radios; el objetivo congelado de caras sobre las últimas 32 filas es 6,154 %. Si domina Sx, probar una cota que conserve la geometría de las proyecciones de carga y fase y del residuo del núcleo, no otra escalera de ventanas ni las mismas cajas por componentes. Preservar M2, la fuerza prescrita con signo, corona y puerta de piloto: cruce conjunto atribuible por r60 y entrega útil.

## Contacto interno · proyección conjunta de Sx

En s=27,25, Sx explica 72,66 % de E1 y el trabajo de caras 87,51 % de D. La cota nueva conserva las proyecciones de carga y fase y el presupuesto compartido del residuo en el operador firmado. El recorte de emisión de las últimas 32 filas es 29,09 % a historia congelada; la cota cae a 9,690050141e−5. La marcha desde cero acredita **s=28,5 de 40**. En s=28,625 sólo falla r≥160 (1,034385115e−4); el núcleo cumple (8,478911576e−5). [Desglose, método y recibo](checkpoints/Reserva/presupuesto_sx_20261129/README.md)

**Siguiente prueba del mismo contacto.** Reproducir s=28,625 con los radios archivados y el nuevo Sx. Identificar la forma activa en r≥160 y cuánto de la cota depende de E exterior, del X exterior y de las bandas vecinas. Desglosar emisiones y saltos con los techos exteriores ya instalados; distinguir referencia y error propio en el mínimo activo de realimentación. Estimar el ahorro combinado congelado antes de proponer otra marcha. No repetir la relajación de las últimas 32 filas de s=25,75 ni ampliar corona por inercia. Mantener los controles de M2, la ventana, el techo firmado y la puerta del piloto: cruce atribuible conjunto por r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) más entrega útil.

## Contacto interno · presupuesto del primer rechazo después de proyectar Sx

La marcha de 229 filas se reproduce sin cambios. En s=28,625, la cota r≥160 es 1,034385115e−4 con el piso 0,189 y una forma de 320 celdas, λ=0 y α=0,25. El resto representa 82,22 % de E exterior; el dual domina las 32 emisiones recientes en ambas bandas. El piso local firmado deja 1,033017028e−4: no basta ni se instala. El recorte congelado conjunto en realimentación debe ser 8,20 % en 32 emisiones o 5,07 % en 96. La validación permanece en **s=28,5 de 40**. [Desglose, prueba y recibo](checkpoints/Reserva/presupuesto_exterior_28625_20261129/README.md)

**Siguiente prueba del mismo contacto.** Caracterizar el soporte efectivo del dual en r≥160 (coeficientes, multiplicadores, celdas saturadas por caja y parte temporal frente al incremento). Probar a historia y radios fijos una cota de la realimentación que conserve los bloques canónicos y los signos disponibles del incremento medio en r≥160, frente a la ganancia celular escalar actual. Optimizar primero lo repetible y medir si la ganancia llega al 8,20 % reciente o al 5,07 % en 96 emisiones, sin retirar el resto temporal ni mezclar historias de distinto control. No repetir la relajación FV anterior sin nueva hipótesis, no ampliar corona, y mantener M2, ventana y fuerza prescrita. No piloto sin cruce conjunto atribuible por r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) y entrega útil.

## Contacto interno · realimentación exterior por bloques canónicos

El dual exterior de las 32 filas recientes usa solo la norma r≥160. La cota por bloques conserva el radio temporal y aplica el trilineal al mismo error. A historia fija solo cierra en la ventana larga (96 filas, 66 con cajas de control): 9,972819274e−5. La marcha desde cero cambia el dual a partir de s=20,5 y acredita **28,625 de 40**. En s=28,75 falla únicamente r≥160 con 1,033991744e−4. [Método, datos y recibo](checkpoints/Reserva/resto_bloques_20261129/README.md)

**Siguiente prueba del mismo contacto.** Recuperar entrada, cinco radios, forma activa y máximo puntual de s=28,75 con el dual por bloques. Si E4 sigue controlando, evaluar en historia fija el uso de una sexta norma con peso localizado en torno al máximo exterior, usando un conjunto pequeño de soportes predeclarados. Conservar los cinco presupuestos existentes, acotar las caras del peso y su incremento por saltos firmados, y exigir que el mínimo combinado cierre toda la banda r≥160, no solo el máximo previo. No ampliar el dominio de la corona ni densificar la cota por bloques por inercia. Mantener M2, ventana, fuerza prescrita y puerta de piloto: cruce atribuible conjunto por r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) más entrega útil.

## Contacto interno · sexto presupuesto de energía localizado

Seis pesos y 48 formas se compararon en s=28,75. La forma elegida añade E6² a E4², con meseta [160,184] y decaimiento 0,25. Con los saltos originales y las caras discretas, la forma individual baja la cota exterior de 1,033991744e−4 a 9,027161504e−5 sobre toda la banda. La marcha causal conserva las filas de control anteriores y acredita **28,875 de 40**. En s=29 fallan núcleo (1,052998375e−4) y exterior (1,032300010e−4, máximo r=191,6375). [Método, controles y recibo](checkpoints/Reserva/energia_localizada_20261129/README.md)

**Siguiente prueba del mismo contacto.** Recuperar la entrada y los cinco radios en s=29 con el sexto presupuesto activo. Descomponer las caras del núcleo y E1 (Sx, resto, fuerza prescrita y defectos), y desglosar E4/E6 exterior con el mismo historial y saltos. Identificar el punto y forma que mandan en cada zona, y medir el ahorro conjunto necesario antes de modificar el comparador. Cerrar solo uno de los dos fallos no habilita la marcha. Mantener M2, la ventana, la fuerza prescrita, la corona y el resto de los controles. No piloto sin cruce atribuible conjunto por r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) y entrega útil.

## Contacto interno · diagnóstico conjunto en s=29

Con la sexta norma activa, se reproducen los dos fallos y sus fuentes a la misma entrada y radios. Las caras aportan 86,99 % de D del núcleo y Sx, 61,84 % de E1. En r=191,6375 manda por poco la forma original en el mínimo con la localizada. A historia fija, Sx solo requeriría 14,45 % sobre las últimas 55 emisiones para cerrar núcleo; E4 solo requiere 0,00213690 para cerrar exterior. El resto compartido exigiría 33,19 % en 32 emisiones para cerrar ambos, frente a 7,25 % para el exterior solo. Se conserva **28,875 de 40**. [Desglose, método y recibo](checkpoints/Reserva/diagnostico_doble_29_20261129/README.md)

**Siguiente prueba del mismo contacto.** En el núcleo, conservar la ventana y la fuerza prescrita con signo; cribar el Gram completo del operador Sx aplicado a las restauraciones, conservando la orientación de κ y u respecto de los modos en vez de reemplazar cada bloque por su autovalor máximo. Verificar el mayorante mediante residuo y margen del resolvente. En el exterior, cribar a igual historia una forma que cubra la transición r≈192 o una reducción acreditable de E4; no retocar solo E6 a ciegas. Reducir E4 o adaptar la forma exterior es más prometedor que intentar conseguir 33,19 % de la fuente compartida en 32 emisiones. Conservar los cinco techos originales y el peso localizado, y no marchar un cambio sin cierre en ambas zonas. Mantener M2, corona, ventana, fuerza prescrita y puerta del piloto: cruce conjunto atribuible por r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) más entrega útil.

## Contacto interno · Gram orientado y hombro exterior en s=29

A historia y radios fijos, conservar la orientación de carga y fase en Sx baja la cota núcleo de 1,052998375e−4 a 1,047951088e−4: mejora 219 emisiones, pero no alcanza el límite. El peso exterior [160,208] con decaimiento 0,25 y forma E4²+4E7² cierra toda la banda junto con las formas vigentes (9,205020389e−5). No se instala: el tramo causal sigue en **28,875 de 40**. [Cribado, certificado y recibo](checkpoints/Reserva/gram_hombro_29_20261129/README.md)

**Siguiente prueba del mismo contacto.** Reservar el mejor candidato exterior individual. En el núcleo y con W fijo, medir el recorte de caras pendiente tras el Gram. Comparar la restricción FV de la forma de energía completa y su piso firmado por celda con el piso uniforme 0,17 actual; incluir las caras de borde con las celdas vecinas cuando la forma completa las controle. Verificar un techo espectral y un testigo, ambos en el mismo soporte del operador. Si esta relajación no alcanza el objetivo, no instalarla ni repetir una escalera de ventanas. Si ambas zonas cierran a historia fija, reproducir causalmente desde cero antes de adelantar el prefijo. Mantener M2, corona, ventana, fuerza prescrita y puerta de piloto: cruce atribuible conjunto por r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) y entrega útil.

## Contacto interno · piso local y forma FV de caras en s=29

El piso por celda y la matriz completa sobre la meseta 10–40 reducen γ de 0,08278261568 a 0,08275816231 (0,02954 %); el testigo da 0,08275733472. A historia fija y con el Gram, la cota del núcleo baja a 1,047681979e−4. Todavía haría falta recortar directamente 6,02 % en las últimas 32 filas tras el Gram; no se instala la corrección FV. Se conserva **28,875 de 40** y el candidato exterior permanece en reserva. [Comparación y recibo](checkpoints/Reserva/caras_forma_fv_20261129/README.md)

**Siguiente prueba del mismo contacto.** No insistir en el mismo γ. A historia fija, asignar el resto de E1 por banda emisora y por parte temporal frente al incremento del error. Medir el objetivo y el techo hipotético al retirar solo el incremento en el núcleo y en 10–40. El mayorante por bloques acreditado para r≥60 no se aplicó a esas celdas; cribar su extensión hacia E1, manteniendo el resto temporal y el mínimo vigente, solo si el presupuesto ofrece recorrido suficiente. Conservar W, M2, tolerancias, fuerza prescrita y corona, y reservar el mejor candidato exterior ya cribado. No marcha sin cierre conjunto congelado, ni piloto sin cruce atribuible conjunto por r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) y entrega útil.

## Contacto interno · dual de realimentación E1 con bloques en s=29

A historia fija, incluir la variación temporal, el centro firmado y el incremento de error en el nuevo dual E1 recorta 64,26 % del resto propagado de las últimas 32 filas, frente al objetivo de 29,87 %. Con el Gram y la métrica FV congelados, la cota núcleo baja a 9,419390051e−5; la forma exterior reservada da 9,205020389e−5. Ambas cumplen a historia fija, sin instalación. Se conserva **28,875 de 40** hasta la comprobación causal. [Método y recibo](checkpoints/Reserva/resto_e1_bloques_20261129/README.md)

**Siguiente prueba del mismo contacto.** Aislar primero el mérito del dual directo E1 con el par celular archivado y medir el incremento real de usar bloques, sin Gram ni FV no instalados si no son necesarios. Validar el límite activo con la misma entrada y cinco radios en s=29. Si cierran ambos límites, marchar desde cero: aplicar el nuevo mínimo E1 a las X de cada iteración y propagar el E7 candidato [160,208], decaimiento 0,25, coeficiente 4 sin vecina desde el origen; no sustituir las formas anteriores. Mantener M2, tolerancias, W, fuerza prescrita, corona y puerta de piloto: cruce atribuible conjunto por r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) y entrega útil.

## Contacto interno · marcha causal con E1 por bloques y E7

Sin Gram ni forma FV adicionales, el dual directo E1 queda sobre el límite a historia fija (1,004225785e−4); el de bloques sí cruza (9,472144355e−5). Con E7, el control con radios archivados acepta s=29. Desde s=0 con el selector original se acreditan **29,125 de 40**. En s=29,25 fallan núcleo (1,052023162e−4) y exterior (1,051714872e−4). Se mantienen las formas anteriores y no se acredita transferencia. [Marcha y recibo](checkpoints/Reserva/e1_e7_causal_20261129/README.md)

**Siguiente prueba del mismo contacto.** Recuperar la primera fila rechazada s=29,25, el mismo historial, punto de entrada y cinco radios. Identificar las fuentes y retardos que dominan E1 con el nuevo mínimo por bloques y reconciliar el trabajo de caras del núcleo. En exterior identificar el máximo y la forma que domina el mínimo original/E6/E7, y estimar el recorte de E4/E7 u otros términos, sin desplazar el exceso a otra celda. No repetir variantes descartadas ni marchar un ajuste que solo cierre una zona. Mantener M2, tolerancias, W, fuerza prescrita, corona y puerta de piloto: cruce atribuible conjunto por r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) y entrega útil.

## Contacto interno · diagnóstico causal del rechazo en s=29,25

Se reprodujeron las 234 filas sin cambios. En el núcleo las caras aportan 85,87 % de D y Sx 78,62 % de E1. En el exterior la forma original gana el mínimo en r=214,6625, casi empatada con E7, y la realimentación aporta 83,41 % de E4. Retirar todas las adiciones energéticas del último intervalo deja 1,022266401e−4. E4 solo requiere 5,12 % total (0,003814242); E7 solo, 74,29 %. No hay cambio en el tramo validado: **29,125 de 40**. [Desglose y recibo](checkpoints/Reserva/diagnostico_2925_20261129/README.md)

**Siguiente prueba del mismo contacto.** Priorizar límites distintos: en el núcleo un presupuesto localizado que de verdad pueda ahorrar 8,74 % de Sx en 96 emisiones, sin repetir el mismo Gram o piso FV; en exterior una reducción demostrada de E4 a ventana larga o de la realimentación conjunta E4/E6/E7 (10,95 % de las últimas 32). Reconstruir ambas cotas a historia fija y la envolvente exterior en toda la banda. No insistir en la última fila ni en E7 solo. No marchar un cambio que cierre una sola zona. Mantener M2, tolerancias, Jacobiano, W, fuerza prescrita, corona y puerta de piloto: cruce atribuible conjunto por r60 (E≥1,66414371e−6, Q≥1,84762579e−6) y entrega útil.

## Contacto interno · dos restricciones espaciales en s=29,25

Con las 234 filas intactas, incluir E6 y E7 como techos de masa exterior baja el máximo de r≥160 a **9,012294908e−5** (32 emisiones) y deja todas las celdas exteriores bajo el límite. El dual Sx de cuatro subdominios no mejora el mínimo activo de ninguna de las 96 filas. El núcleo queda en 1,052023162e−4, no se instala el candidato exterior y se conserva **29,125 de 40**. [Contraste y recibo](checkpoints/Reserva/contraste_local_2925_20261129/README.md)

**Siguiente prueba del mismo contacto.** Reservar el candidato exterior sin necesidad de buscar otra forma. No repetir la relajación regional de Sx ni ajustar el mismo γ. Para las caras del núcleo, cribar a historia fija un presupuesto E1 más localizado en el soporte del conmutador, computando el coste de los bordes y el aporte de fuentes externas con saltos originales. Si la geometría y el historial no permiten cubrir por sí solos el objetivo de caras, detener esa prueba antes de marchar. Exigir cierre en ambas zonas antes de marchar desde cero. Mantener M2, tolerancias, Jacobiano, W, fuerza prescrita, corona y puerta del piloto: cruce atribuible conjunto por r60 (E≥1,66414371e−6, Q≥1,84762579e−6) más entrega útil.

## Contacto interno · presupuesto de caras localizado cierra s=29,25 a historia fija

El peso con meseta sobre las columnas de [T,W] y colas 0,50 / 0,50 reduce el trabajo de caras en las 32 filas recientes en 33,78 %. La cota de núcleo es 7,914694115e−5 y el exterior reservado queda en 9,012294908e−5, ambos bajo 1e−4 a entrada y radios archivados. El control regional Sx con W activa sigue sin ahorro. Se mantiene el prefijo causal **29,125 de 40**; el cribado no instala nada. [Contraste y recibo](checkpoints/Reserva/caras_energia_local_20261129/README.md)

**Siguiente prueba del mismo contacto.** Verificar ambos mínimos sobre la entrada y los radios archivados e integrarlos en una marcha causal desde cero. Usar el perfil de caras 0,50 / 0,50, y el nuevo dual exterior E6/E7 certificado; propagar las energías de esos métodos desde el origen con tasas y saltos propios y activar los nuevos mínimos en las 32 filas de la prueba (primera s=25,375). En el exterior rehacer la cota a partir de un primer pase válido por fila; en el núcleo mantener el mínimo con el límite original de caras y no cambiar el trabajo de las otras fuentes. Reproducir los controles y registrar el primer rechazo nuevo, sin declarar transferencia. Mantener M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y puerta de piloto por r60 y entrega útil.

## Contacto interno · las dos cotas desde cero acreditan s=29,5

El control de 234 filas reproduce s=29,125 de 40. La combinación de energía localizada de caras y dual exterior E6/E7 se activa en s=25,375, tras reproducir 202 filas idénticas. Con radios archivados se acredita s=29,25; el selector ordinario acredita **29,5 de 40**. En s=29,625 sólo falla r≥160: 1,000332157e−4, un exceso de 0,0332 %. El núcleo queda en 8,938178628e−5. [Marchas reproducidas, protocolo y recibo](checkpoints/Reserva/cotas_conjuntas_causal_20261129/README.md)

**Siguiente prueba del mismo contacto.** No ajustar el núcleo. A la entrada y los cinco radios de s=29,625, recuperar la forma activa y el máximo en todo r≥160 con las tres energías. Cribar el candidato LP del actual dual exterior en el único intervalo rechazado (el pase causal sólo usa propuestas LP en j=202 y j=233), con el mismo techo de masa de primer pase y certificado independiente. Si hiciera falta, cuantificar una ventana breve antes de autorizar una marcha nueva. Mantener M2, fuerza prescrita, corona y puerta de piloto (E≥1,66414371e−6, Q≥1,84762579e−6 atribuibles por r60, más entrega útil).

## Contacto interno · el dual LP acredita s=29,625

El rechazo anterior se reproduce en r=221,3875, forma E7 (cinco celdas). LP solo no cierra con 1, 4 u 8 emisiones; en 16 da 9,999734423e−5 a historia fija. Desde cero, con LP a partir de s=27,75 y 221 filas previas idénticas, se acredita **29,625 de 40**. El nuevo rechazo s=29,75 excede en [60,160) (1,017774830e−4) y r≥160 (1,065292826e−4). El núcleo aún pasa. [Contrastes, marcha y recibo](checkpoints/Reserva/dual_29625_20261129/README.md)

**Siguiente prueba del mismo contacto.** Descomponer juntas las dos bandas que fallan en s=29,75, recuperar sus formas activas y umbrales de E3/E4 y otros términos dominantes. Comparar a historia fija un segundo ajuste de masa evaluado con E6/E7 ya acotadas, sólo si sus techos pueden mejorar ambas cotas (cribado reservado; no está instalado ni probado en esta nueva fila). No repetir LP por inercia, no ajustar núcleo y no marchar si sólo cierra una banda. Mantener M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y puerta de piloto por r60 y entrega útil.

## Contacto interno · las dos bandas de s=29,75 cierran a historia fija

El control de 238 filas reproduce los máximos en r=60,0125 (forma mixta) y r=221,4875 (forma exterior original, casi empatada con E7). Actualizar las restricciones de masa usando E6/E7 después del pase original y piso firmado desde r=60 sólo cierra ambas bandas con la ventana larga: en 96 filas (75 elegibles desde s=20,5) los máximos quedan en **8,242392962e−5** y **9,524492962e−5**. Se conserva **29,625 de 40** hasta una marcha desde cero. [Reproducción, protocolo y recibo](checkpoints/Reserva/dos_bandas_2975_20261129/README.md)

**Siguiente prueba del mismo contacto.** Ensayar desde cero la variante de masa conjunta E3/E4/E6/E7 a partir de j=163 (s=20,5). Conservar intactas las primeras 163 filas y todos los mínimos anteriores; primero construir un pase válido del candidato, luego actualizar masas y sólo comprometer emisiones de filas aceptadas. Recalcular la envolvente mixta de [60,160) con E3 revisada y E4 provisional; en r≥160 recalcular las tres formas. Verificar primero radios archivados y luego selector normal. Mantener núcleo, M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y mínimos de piloto (energía y carga por r60, más entrega útil).

## Contacto interno · masa conjunta desde r=60 acredita s=29,75

Con las primeras 163 filas idénticas al control, ambos candidatos cierran s=29,75 desde s=0: el de radios fijos y el de selector ordinario. En el adaptativo, los dos máximos exteriores son 7,104937706e−5 y 7,925515025e−5. Se acredita **29,75 de 40**. En s=29,875 ya sólo rechaza el núcleo (1,011772904e−4, +1,1773 %); las dos zonas exteriores pasan. [Marcha y recibo](checkpoints/Reserva/masas_dos_bandas_causal_20261129/README.md)

**Siguiente prueba del mismo contacto.** Mantener el ajuste exterior. Reproducir la entrada y radios de s=29,875 y recuperar celda y desigualdad activas del núcleo. Separar en historia fija energía localizada de caras, trabajo directo, carga y fase, así como el posible efecto del nuevo radio de [40,60). Cuantificar el recorte acreditable antes de ensayar cambios. Mantener M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y puerta de piloto (E/Q atribuibles por r60 más entrega útil).

## Contacto interno · adelantar el mínimo localizado cierra s=29,875 a historia fija

Las 239 filas coinciden con la marcha publicada y el rechazo (1,011772904e−4) se localiza en r=0,0125, en la forma en cuadratura. Cambiar sólo el radio de [40,60) de 1e−7 a 1,5e−7 no cambia la cota nuclear; el menor no basta para su propia banda. Caras aporta 82,45 % de D. Aplicar el mínimo localizado desde s=23,875 (j=190) en lugar de s=25,375 baja la cota a **9,869528798e−5** a historia fija. Se conserva **29,75 de 40** hasta la marcha causal. [Diagnóstico y recibo](checkpoints/Reserva/nucleo_29875_20261129/README.md)

**Siguiente prueba del mismo contacto.** Ensayar desde s=0 activar sólo el mínimo `min(caras_originales, gamma * energía_local * face.P)` desde j=190, usando su energía ya propagada desde el origen. Mantener separados el umbral de caras y los umbrales actuales del motor para el piso exterior (j=202), ajuste de masa conjunto (j=163), conversión exterior y LP; no reemplazar el ON compartido de todas las funciones. Verificar las primeras 190 filas causales idénticas, usar selector normal, preservar el resto del contacto y reproducir el primer rechazo. Mantener M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y puerta de piloto por r60 más entrega útil.

## Contacto interno · adelantar el mínimo localizado acredita s=29,875

La marcha desde s=0, con igual historia en las primeras 190 filas y cambios limitados al inicio del mínimo de caras, valida **29,875 de 40**. El núcleo en s=29,875 marca 9,438406471e−5 (5,62 % de margen), con todas las bandas dentro de sus radios. En s=30 sólo falla el núcleo, con 1,007173995e−4 (exceso 0,7174 %). [Marcha y recibo](checkpoints/Reserva/caras_anticipadas_causal_20261129/README.md)

**Siguiente prueba del mismo contacto.** Reconciliar el rechazo en s=30 a iguales radios y entrada. Cribar adelanto adicional de caras (j=180, j=163 y origen como extremo), sin tocar los umbrales exteriores ni dar por válida una marcha que todavía no se ejecutó. Si el ahorro no cubre el exceso, medir Sx y el resto de la energía localizada antes de proponer otra forma. Mantener M2, W, Jacobiano, tolerancias, fuerza prescrita, corona y puerta de cruce atribuible por r60 con entrega útil.

## Contacto interno · s=30 cierra a historia fija con j=163

Se reproducen las 240 filas. En s=30 sólo falla el núcleo en r=0,0125. Adelantar el mínimo de caras de s=23,875 (j=190) a **s=20,5 (j=163)** baja la cota de 1,007173995e−4 a **9,894212112e−5** a radios e historia fijos, sin modificar las demás bandas. Desde el origen queda en 9,853099121e−5. Sigue validado **29,875 de 40**. [Cribado y recibo](checkpoints/Reserva/nucleo_s30_20261130/README.md)

**Siguiente prueba del mismo contacto.** Repetir la marcha desde s=0 con el selector normal, adelantando únicamente `candidate_face` a j=163. Mantener las 163 filas previas idénticas a la marcha publicada con j=190 y recalcular la historia posterior. Mantener j=202 para piso exterior, j=163 para masa, y los umbrales previos de LP y conversión mixta. Medir el nuevo rechazo antes de valorar otras variantes. No relajar criterios ni autorizar el piloto sin cruce E/Q atribuible por r60 y entrega útil.

## Contacto interno · caras desde j=163 acredita s=30,125

Recalculando desde s=0 con el selector normal, y con 163 filas iniciales exactamente iguales, se valida **30,125 de 40**. En s=30 el núcleo pasa holgadamente (8,805273903e−5). El primer rechazo en s=30,25 es doble: núcleo 1,003472319e−4 y r≥160 1,015993184e−4. Las otras bandas pasan. [Marcha y recibo](checkpoints/Reserva/caras_j163_causal_20261130/README.md)

**Siguiente prueba del mismo contacto.** Reproducir el doble rechazo en s=30,25 a iguales entrada y radios. Para el núcleo, cribar el margen residual si se adelanta el mínimo a j=128 o al origen. Para r≥160, identificar forma y celda activas E4/E6/E7, recuperar emisiones y medir umbrales de recorte. No marchar candidatos que sólo cierren una de las dos zonas. Mantener M2, W, Jacobiano, tolerancias, fuerza prescrita, corona y cruce atribuible por r60 más entrega útil.

## Contacto interno · s=30,25: reservado el núcleo; el tercer pase exterior no basta

Los dos máximos archivados se recuperan en las 242 filas. j=100 baja el núcleo a **9,994524307e−5** a historia fija. El exterior máximo está en r=226,3625, forma E7 casi empatada con la forma original. Un tercer pase certificado de masa en 96 emisiones sólo baja la cota de **1,015993184e−4** a **1,015236758e−4**. No se instala el cambio y sigue validado **30,125 de 40**. [Diagnóstico y recibo](checkpoints/Reserva/doble_rechazo_3025_20261130/README.md)

**Siguiente prueba del mismo contacto.** Reservar j=100. Separar el resto hacia E4 por zonas de origen y tiempo, a radios e historia fijos. Buscar una restricción espacial independiente en los soportes dominantes, o una forma localizada que gane en todo r≥160, no otra iteración idéntica. Como referencia se necesitaría ~0,001242 de reducción de E4 (4,66 % del resto de las últimas 32 emisiones o 3,11 % de 96); E6 por sí sola no basta y E7 sola requiere 46,99 % de su energía. No ejecutar una marcha que no cierre ambas zonas a historia fija. Mantener M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y puerta E/Q atribuibles por r60 más entrega útil.

## Contacto interno · una forma E8 y el núcleo reservado cierran s=30,25 a historia fija

Se reproducen las 242 filas. El testigo relajado atribuye 99,78 % del resto E4 en las últimas 32 emisiones a 215≤r<240. Una meseta E8 [206,241] con colas 0,15 y forma E4²+32·E8² da **7,174463971e−5** como máximo exterior combinado y cero celdas fuera. El núcleo j=100 da **9,994524307e−5**. Siguen acreditados **30,125 de 40** hasta una marcha desde cero. [Contraste y recibo](checkpoints/Reserva/soporte_E4_3025_20261130/README.md)

**Siguiente prueba del mismo contacto.** Marchar desde s=0 con el selector normal. Activar caras desde j=100 y la nueva forma E8 exterior desde j=221. Usar sólo el perfil [206,241], colas 0,15 y multiplicador 32. Construir la cota E8 de cada candidato con su propia historia y los presupuestos válidos de esa misma fila, conservar la envolvente anterior y sólo confirmar emisiones en filas aceptadas. Verificar las primeras 100 filas intactas, registrar el primer rechazo y repetir en clon limpio. No cambiar M2, W, tolerancias, Jacobiano, fuerza prescrita, corona ni los requisitos atribuibles E/Q por r60 y entrega útil.

## Contacto interno · E8 y caras desde j=100 acreditan s=30,5

La marcha causal reproduce 100 filas iniciales exactas y valida **30,5 de 40**. El doble rechazo anterior s=30,25 pasa en el núcleo y el exterior. El primer rechazo nuevo s=30,625 se limita a **[60,160)**: 1,036575103e−4. Núcleo 9,235785404e−5 y r≥160 8,330375368e−5 pasan. [Marcha y recibo](checkpoints/Reserva/e8_caras_causal_20261130/README.md)

**Siguiente prueba del mismo contacto.** Reproducir [60,160) en s=30,625 a iguales entrada y radios. Determinar celda, forma activa y sensibilidad separada a E3, X3 y E4 provisional, con presupuesto por fuente y ventana. No retocar el núcleo ni r≥160; conservar las cotas ya verificadas. Mantener M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y la puerta del piloto por r60 con entrega útil.

## Contacto interno · energía E3 en el rechazo s = 30,625

La auditoría reprodujo las 245 filas y aisló la primera celda de [60,160), r=60,0125. La cota combinada está controlada por la familia (80,0,0), sensible sólo a E3 en la fila publicada. A iguales entrada y radios necesita un recorte de 0,00060999905 (3,528 % de E3). Cambiar sólo E4 no incide; quitar toda la realimentación de E3 de la última subventana todavía falla, y en las últimas 32/96 subventanas haría falta 13,42/8,36 % de descuento. Siguiente prueba del mismo frente: evaluar una forma con soporte de energía concentrado cerca de r60 y combinarla celda a celda con las actuales; medir el margen sobre la historia congelada antes de instalarla. Si no cierra, contrastar descuentos **certificados** de realimentación de E3 sobre 32–96 subventanas, con saltos y energías en su orden causal. No modificar radios, núcleo ni exterior; no habilitar piloto. [Auditoría y datos](checkpoints/Reserva/banda_media_30625_20261130/README.md)

## Contacto interno · E2 y E3 validan s = 30,75

Se introdujo exclusivamente una conversión puntual conjunta E3²+E2² para [60,160) desde j=244. La cota congelada de s=30,625 pasa de 1,036575103e−4 a 7,879174673e−5 con mismas energías, entrada y radios; las 244 filas previas, sus detalles y la serie E8 quedan idénticas. La marcha normal valida **30,75 de 40**. En s=30,875 sólo falla el núcleo, con 1,054237717e−4 frente a 10⁻⁴; [60,160) y r≥160 aún pasan. Siguiente diagnóstico del mismo contacto: localizar celda, familia y componentes activos del núcleo en j=246 a iguales historia, entrada y radios. Comparar presupuestos y sensibilidad suficientes antes de instalar otra forma; mantener la nueva garantía intermedia y la exterior. No variar el modelo ni habilitar piloto. [Marcha, protocolo y datos](checkpoints/Reserva/energia_vecina_r60_20261130/README.md)

## Contacto interno · las caras dominan el rechazo del núcleo en s = 30,875

La auditoría conserva **30,75 de 40** y reproduce las 247 filas. En j=246 sólo falla el núcleo (r=0,0125), con cota 1,054237717e−4. La rama en cuadratura necesita reducir D en 2,373848699e−6 a Q y β fijos; ambos por sí solos no cierran. Las caras representan 82,17 % de D y Sx domina la convolución de caras. Eliminar únicamente la última cota de caras o adelantar a j=0 el mínimo existente no alcanza. Siguiente cálculo del mismo contacto: contrastar un recorte verificable de Sx hacia caras en las últimas 64–96 subventanas (umbral congelado 15,93/11,79 %), o un recorte directo de caras de 6,43/6,29 %. Recalcular con saltos y márgenes antes de instalar en marcha. Mantener E8, E2/E3, la referencia física y los requisitos de cruce por r60 y entrega; no habilitar piloto. [Auditoría y datos](checkpoints/Reserva/nucleo_30875_20261130/README.md)

## Contacto interno · proyección de Sx hacia caras, mejora insuficiente

El peso de caras aplicado directamente al resolvente de Sx recorta 4,29 % de su emisión ponderada en 96 subventanas; el control se reproduce sin cambios. En j=246 la cota congelada del núcleo baja a 1,034593383e−4, todavía 3,46 % por encima de 10⁻⁴. Cuatro particiones no mejoran el mayorante conjunto. No se instala el cambio y sigue validado **30,75 de 40**. Próxima prueba del mismo contacto: contrastar pesos de transporte de caras con la misma meseta del operador, tasas discretas verificadas, fuentes por peso, proyección Sx y saltos. Tomar el mínimo de certificados completos; no combinar términos escogidos de diferentes evoluciones. Usar la proyección directa como opción certificada, no aumentar radios. No habilitar piloto. [Prueba, datos y recibo](checkpoints/Reserva/sx_proyectado_30875_20261130/README.md)

## Contacto interno · candidato de transporte de caras cierra la fila congelada

Con la misma meseta de caras, el peso simétrico 0,25/0,25 tiene tasa discreta 0,153332379 (antes 0,307143547). En las últimas 32 subventanas el cribado congelado baja la cota del núcleo de 1,054237717e−4 a 9,178250960e−5. Es el único perfil que cierra solo. El control reproduce 247 filas; **30,75 de 40** sigue siendo el último tramo validado. Próximo cálculo del mismo contacto: ensayar sólo ese peso desde j=215 con el selector normal. Propagarlo desde j=0 con su peso, fuentes, saltos y guardas, y proyectar Sx desde j=151 igual que en el diagnóstico. Exigir 215 filas y detalles iniciales idénticos. Mantener E8, E2/E3, el modelo, los límites y la puerta de entrega por r60; no habilitar piloto sin evidencia física. [Cribado y datos](checkpoints/Reserva/transporte_caras_30875_20261130/README.md)

## Contacto interno · transporte de caras 0,25/0,25 valida s = 30,875

La marcha con selector normal conserva 215 filas iniciales, detalles y E8 idénticos. El control del núcleo en s=30,875 pasa con 8,859338303e−5 y el tramo validado llega a **30,875 de 40**. En s=31 sólo falla r≥160 con 1,053275527e−4, máximo de la envolvente en r=253,5625. Siguiente cálculo del mismo contacto: recuperar las formas activas en esa celda y separar E4, E6, E7, E8 y las contribuciones de realimentación con misma historia, entrada y radios. Evaluar un recorte o nueva forma verificable; no rehacer el control nuclear ni el intermedio. Mantener el modelo y la puerta física de cruce por r60 con entrega útil; no habilitar piloto. [Marcha, datos y recibo](checkpoints/Reserva/caras_025_causal_20261130/README.md)

## Contacto interno · E8 domina el máximo exterior de s = 31, pero no basta sola

Se reprodujeron las 248 filas. En s=31 el máximo exterior está en r=253,5625 y lo determina E8; hay 113 celdas que exceden 10⁻⁴. A iguales entrada y radios, anular sólo E8 aún deja 1,006107962e−4. Recortar sólo E4 exige 19,33 % de su energía. Un descuento uniforme de la realimentación de las cuatro energías requeriría 6,53/5,73 % en las últimas 32/96 subventanas, sin que el diagnóstico certifique ese descuento. Tramo validado: **30,875 de 40**. Próximo cálculo del mismo contacto: certificar una restricción espacial conjunta en E4/E8 o una combinación de formas que cubra ambos extremos críticos (r160 y r254) y comprobar toda la banda con la historia congelada. No variar el modelo ni los radios; no habilitar piloto. [Auditoría y datos](checkpoints/Reserva/exterior_31_20261130/README.md)

## Contacto interno · la meseta hasta r250 cierra el bloque lejano, no el collar

Se reproducen los dos bloques del rechazo exterior s=31: 4 celdas en r160,0125–160,0875 y 109 en r251,8875–254,5875. La forma localizada de meseta [206,250], caída 0,15 y coeficiente 16 cubre todo el bloque lejano a iguales entrada y radios. El máximo residual es 1,006107962e−4 en r160,0125. Los collares simples E4/E3 no mejoran esas cuatro celdas. Mantener validado **30,875 de 40** sin instalar nada. Siguiente prueba del mismo contacto: comprobar una forma FV conjunta de E4, E3 y E6 con presupuestos ya certificados, positiva y con margen, o un límite más fuerte específicamente para esas cuatro celdas. Combinar con la nueva meseta y medir toda la banda antes de otra marcha. Conservar límites, modelo y puerta de entrega por r60. [Cribado y datos](checkpoints/Reserva/formas_exterior_31_20261130/README.md)

## Contacto interno · E6 pura y meseta extendida cierran s = 31 a historia fija

La forma FV del peso E6, sin mezclar E4 o E3 y sin cambiar el collar, cubre las cuatro celdas cerca de r160. Combinada celda a celda con las formas previas y la meseta extendida [206,250], queda **cero celdas fuera**. El máximo exterior es 7,471738698e−5 (9,714873845e−5 incluyendo la entrada); las cinco bandas pasan en la fila archivada. Todavía está validado **30,875 de 40**. Siguiente cálculo del mismo contacto: integrar ambas formas con el selector normal desde j=247 y preservar las 247 filas iniciales. La nueva meseta debe acumular su propia energía desde el origen y sólo confirmar filas aceptadas. Cotejar s=31 y el primer rechazo, repetir en clon limpio y mantener la puerta de cruce atribuible y entrega útil por r60. [Cribado y datos](checkpoints/Reserva/fv_collar_31_20261130/README.md)

## Contacto interno · E6 pura y meseta extendida validan s = 31,0

Se conservan 247 filas iniciales exactas. Con el selector normal y la nueva energía propagada desde cero, s=31 pasa en todas las bandas; el exterior efectivo queda en 9,714873845e-05. El tramo validado es **31,0 de 40**. Primer rechazo en s=31,125: núcleo 1,011350582e-04 frente a 1,000000000e-04. Próxima comprobación del mismo contacto: mantener las garantías intermedia y exterior. Reproducir el rechazo del núcleo a la misma entrada y radios y separar D, Q y β; identificar qué fuente domina y cuánto recorte verificable necesita antes de otra marcha. No habilitar piloto sin cruce atribuible por r60 y entrega útil. [Marcha, datos y recibo](checkpoints/Reserva/exterior_31_causal_20261130/README.md)

## Contacto interno · el rechazo en s = 31,125 necesita un recorte acumulado

Se reproducen las 249 filas; sigue validado **31 de 40**. Sólo falla el núcleo, 1,011350582e-04 contra 1,000000000e-04, y [60,160) conserva un margen de 3,895706485e-07. Adelantar el perfil actual o eliminar todas las emisiones de las últimas dos subventanas no basta. En 32 subventanas, la sensibilidad congelada exige 7,09 % del resto, 5,85 % de Sx o 3,21 % de ambos conjuntamente. Próximo cálculo del mismo frente: contrastar certificados de resto de 8–32 subventanas y la variante conjunta en 32, con mismo modelo, cotas y puerta de entrega. [Auditoría, datos y recibo](checkpoints/Reserva/nucleo_31125_20261130/README.md)

## Contacto interno · el recorte certificado cierra s = 31,125 a historia fija

Se reproducen 249 filas sin alterar la marcha. En 32 emisiones el dual verificado del resto recorta 92,855 % y los cortes de Sx 0,000 % de sus respectivos presupuestos ponderados. La cota nuclear conjunta es 8,656569554e-05; pasa sólo a historia fija. El tramo validado sigue **31 de 40**. Siguiente comprobación: integrar sólo el dual verificado del resto en el transporte de caras desde j=241 (ventana mínima de ocho con margen observado); preservar las 241 filas previas exactas. Dejar Sx intacto, recomputar las cotas desde el origen con el selector normal y comprobar el nuevo primer rechazo. [Cribado y datos](checkpoints/Reserva/dual_31125_20261130/README.md)

## Contacto interno · dual certificado de caras valida hasta s = 31,125

La marcha desde cero conserva 241 filas iniciales y sus registros sin cambio. Tramo validado **31,125 de 40**. Primer rechazo en s=31,25: núcleo 1,018716148e-04 frente a 1,000000000e-04; banda [60,160) 1,058034105e-04 frente a 1,000000000e-04. Siguiente comprobación: reproducir el rechazo de núcleo y banda [60,160) a iguales entrada y radios, determinar la celda y el mayorante que lo controlan y medir un recorte certificable antes de instalar otro cambio. No habilitar piloto sin la puerta de r60 más entrega útil. [Marcha y recibo](checkpoints/Reserva/fb_causal_31125_20261130/README.md)

## Contacto interno · s = 31,25 cierra a historia fija en núcleo y banda media

El dual de caras adelantado a j=237 da 9,876711644e-05 en el núcleo. El mínimo puntual con E3²+8·E2² en collar de 80 celdas da 9,938539099e-05 en [60,160). Las cinco bandas pasan con la entrada y los radios archivados; sigue validado **31,125 de 40**. Siguiente verificación: marcha completa con el dual desde j=237 y la forma media añadida desde j=249. Preservar las 237 filas previas, las demás garantías y la puerta de entrega por r60. [Cribado, datos y recibo](checkpoints/Reserva/doble_3125_20261130/README.md)

## Contacto interno · marcha conjunta hasta s = 31,25

La combinación causal con FB desde j237 y E3²+8·E2² desde j249 conserva 237 filas anteriores. Tramo acreditado **31,25 de 40**. Primer rechazo en s=31,375: núcleo: 1,040464738e-04 frente a 1,000000000e-04; banda [60,160): 1,056485441e-04 frente a 1,000000000e-04. Siguiente verificación: reproducir el rechazo en núcleo y banda [60,160) con igual entrada y radios. Identificar las formas y celdas activas y cribar un cambio que cierre todas las bandas que fallan, preservando las que pasan. Mantener la puerta de cruce por r60 más entrega útil. [Marcha, datos y recibo](checkpoints/Reserva/doble_causal_3125_20261130/README.md)

## Contacto interno · s = 31,375 cierra a historia fija en núcleo y banda media

El dual de caras adelantado a j=229 da 9,882420029e-05 en el núcleo. El mínimo puntual con E3²+256·E2² en collar de 80 celdas da 9,618456828e-05 en [60,160). Las cinco bandas pasan con la entrada y los radios archivados; sigue validado **31,25 de 40**. Siguiente verificación: marcha completa con el dual desde j=229 y la forma media añadida desde j=250. Preservar las 229 filas previas, las demás garantías y la puerta de entrega por r60. [Cribado, datos y recibo](checkpoints/Reserva/doble_31375_20261130/README.md)

## Contacto interno · marcha conjunta hasta s = 31,375

La combinación causal con FB desde j229 y E3²+256·E2² desde j250 conserva 229 filas anteriores. Tramo acreditado **31,375 de 40**. Primer rechazo en s=31,5: núcleo: 1,035080224e-04 frente a 1,000000000e-04; banda [60,160): 1,023351663e-04 frente a 1,000000000e-04. Siguiente verificación: reproducir el rechazo en núcleo y banda [60,160) con igual entrada y radios. Identificar las formas y celdas activas y cribar un cambio que cierre todas las bandas que fallan, preservando las que pasan. Mantener la puerta de cruce por r60 más entrega útil. [Marcha, datos y recibo](checkpoints/Reserva/doble_causal_31375_20261130/README.md)

## Contacto interno · s = 31,5 pasa a historia fija

Las cinco bandas pasan con el dual desde **j = 209** y E3² + **1024·E2²** en el collar de 80 celdas. Núcleo 9,965302280e-05, [60,160) 9,880920410e-05. El margen se calcula con el máximo de la entrada anterior y el punto nuevo.  El tramo acreditado sigue **31,375 de 40**. Siguiente verificación: marchar desde cero, con el selector normal, usando sólo el dual desde j=209 y la forma media añadida desde j=251. Preservar las 209 filas anteriores y las demás garantías. Mantener la puerta de entrega por r60. [Cribado y recibo](checkpoints/Reserva/doble_315_20261130/README.md)

## Contacto interno · marcha conjunta hasta s = 31,5

La combinación causal con FB desde j209 y E3²+1024·E2² desde j251 conserva 209 filas anteriores. Tramo acreditado **31,5 de 40**. Primer rechazo en s=31,625: núcleo: 1,040289225e-04 frente a 1,000000000e-04; banda [60,160): 1,052278080e-04 frente a 1,000000000e-04; exterior r≥160: 1,016230790e-04 frente a 1,000000000e-04. Siguiente verificación: reproducir el rechazo en núcleo y banda [60,160) y exterior r≥160 con igual entrada y radios. Identificar las formas y celdas activas y cribar un cambio que cierre todas las bandas que fallan, preservando las que pasan. Mantener la puerta de cruce por r60 más entrega útil. [Marcha, datos y recibo](checkpoints/Reserva/doble_causal_315_20261130/README.md)

## Contacto interno · cribado conjunto de s = 31,625

Se reproducen las 253 filas y sigue acreditado **31,5 de 40**. Mejores cotas a entrada y radios fijos: núcleo 1.039092965e-04, banda [60,160) 9.594426312e-05, exterior 7.794171983e-05. No cierran las tres a historia fija; no se instala el ajuste. Siguiente comprobación del mismo contacto: Conservar los candidatos que pasan sólo como diagnóstico. Para el núcleo, contrastar la matriz de Gram conjunta de Sx, con bloques mixtos en vez de su cota triangular, y su efecto sobre las últimas 96 emisiones. Si el núcleo cierra, contrastar de nuevo los controles espaciales mínimos (collar 80 con 16384 y E7 pura), sin instalarlos de manera aislada. Mantener la puerta de cruce por r60 más entrega útil. [Cribado y recibo](checkpoints/Reserva/triple_31625_20261201/README.md).

## Contacto interno · Gram firmado de Sx en s = 31,625

Se reproduce la historia congelada completa. El mejor escenario verificado reduce la contribución Sx ponderada en 1.94169 % y la cota puntual del núcleo queda en 1.029958399e-04. El núcleo sigue fuera de cota. No se instala este método ni las formas espaciales. Sigue acreditado **31,5 de 40**. Siguiente comprobación del mismo contacto: Comprobar un mayorante acoplado para la aportación de Sx a D que use el solapamiento del modo dominante con el funcional de caras. No sustituirlo por más recortes de ventanas del mismo certificado. Mantener la puerta del piloto. Mantener la puerta de r60 más entrega útil. [Cribado, datos y recibo](checkpoints/Reserva/sx_gram_31625_20261201/README.md).

## Contacto interno · caja y Gram de Sx en s = 31,625

Se reproduce el control anterior. La caja o el híbrido mejoran el Gram en 0 de 96 emisiones. La mejor cota nuclear puntual es 1.029958399e-04 y la de Gram solo 1.029958399e-04. El núcleo no pasa. No se instala el cambio. Sigue acreditado **31,5 de 40**. Siguiente comprobación del mismo contacto: No prolongar las ventanas de este certificado. Separar y cuantificar en la trayectoria congelada los términos que llegan al presupuesto nuclear D, en particular el acoplamiento del trabajo de caras con la parte de transición y el residuo. Contrastar un mayorante conjunto con esa geometría antes de otra marcha. [Cribado y recibo](checkpoints/Reserva/sx_caja_31625_20261201/README.md).

## Contacto interno · transporte asimétrico a s = 31,625

Se reproduce el control. Mejor cota congelada del núcleo 9.952182722e-05 con perfil 0.25/0.305; control anterior 1.029958399e-04. Hay cierre de las cinco bandas sólo a historia fija. Sigue acreditado **31,5 de 40**. Siguiente comprobación: Reproducir desde cero con selector normal, con perfil 0,25/0,305 disponible para la cota de caras desde j=215. Allí da más margen que desde j=221 y mejora las 38 filas donde entra en juego. Propagar su energía desde j=0 con los mismos certificados por fuente de este cribado (incluidos el dual temprano FB desde j=185 cuando baja el mayorante y el Gram de Sx desde j=157). Conservar la cota original como alternativa. Probar las dos conversiones espaciales mínimas en j=252, verificar las 215 filas iniciales intactas y recuperar el nuevo primer rechazo en otro clon. [Cribado y recibo](checkpoints/Reserva/caras_asimetricas_31625_20261201/README.md).

## Contacto interno · marcha causal del perfil asimétrico

Se conservan 215 filas y sus detalles. Tramo acreditado **31.625 de 40**. El objetivo 31,625 se acredita. Rechazo s = 31.75: núcleo: 1.032722998e-04 frente a 1.000000000e-04; [60,160): 1.050879034e-04 frente a 1.000000000e-04. Siguiente comprobación: Reconstruir el rechazo en s=31.75 a iguales tolerancias, radio e historia. Aislar las bandas que fallan (núcleo: 1.032722998e-04 frente a 1.000000000e-04; [60,160): 1.050879034e-04 frente a 1.000000000e-04) y comprobar el mayorante dominante antes de cambiar nada más. [Marcha, datos y recibo](checkpoints/Reserva/caras_causal_31625_20261201/README.md).

## Contacto interno · cribado conjunto en s = 31,75

Se reproduce la marcha de 254 filas. Mejor cota congelada del núcleo 1.032722998e-04; de [60,160), 1.010528251e-04. Las dos bandas no pasan simultáneamente. No se instala ningún cambio. Sigue acreditado **31,625 de 40**. Siguiente verificación: Para el núcleo, certificar cuánto FB puede caer en el soporte real de Sx y comprobar el límite conjunto por producto interno, sin sumar normas como si todo FB coincidiera con Sx. Para la banda media, ensayar el mínimo por celda de las formas verificadas y una nueva forma localizada sólo si queda una región fuera. No instalar ningún ajuste parcial. [Cribado y recibo](checkpoints/Reserva/doble_3175_20261201/README.md).

## Contacto interno · solapamiento FB–Sx y mínimo medio en s = 31,75

Se reproduce el control. Núcleo 1.020941169e-04 y banda media 1.010502227e-04; 58 celdas medias fuera. Las cinco bandas no pasan simultáneamente. No se instala ningún cambio. Sigue acreditado **31,625 de 40**. Siguiente comprobación: Medir el solapamiento del transporte y del funcional de caras, con una restricción diferente de las ya ensayadas. Si queda una zona media fuera, contrastar nuevas formas con pesos localizados alrededor de las celdas residuales. Conservar todas las puertas físicas. [Cribado y recibo](checkpoints/Reserva/solapamiento_3175_20261201/README.md).

## Contacto interno · energía localizada en la banda media de s = 31,75

Se reproducen las 254 filas. La nueva envolvente media da 1.010502227e-04 y quedan 58 celdas fuera. El núcleo conserva 1.020941169e-04. No se instala ningún cambio; sigue acreditado **31,625 de 40**. Siguiente comprobación: No ampliar otra vez la cuadrícula de pesos a ciegas. Separar en el mismo contacto el solapamiento FB–Sx por subregiones y cuantificar el techo del ahorro antes de una marcha; en la banda media, identificar qué fuentes agotan el presupuesto localizado antes de introducir otra forma. [Cribado y recibo](checkpoints/Reserva/energia_local_3175_20261201/README.md).

## Contacto interno · realimentación FB con peso local en s = 31,75

Se reproduce el control. Cota media 7.965916659e-05; 0 celdas fuera. Núcleo 1.020941169e-04. No se instala ningún cambio. Sigue acreditado **31,625 de 40**. Siguiente comprobación: La banda media ya pasa a historia fija. Contrastar el producto cruzado nuclear FB–Sx por subregiones con topes certificados de ambos, sin instalar cambios hasta cierre conjunto. [Cribado y recibo](checkpoints/Reserva/dual_local_3175_20261201/README.md).

## Contacto interno · solapamiento por regiones en s = 31,75

Se reproduce el control. Núcleo 1.020130617e-04 con 91 filas mejoradas; la banda media conserva 7.965916659e-05. No se instala ningún cambio y sigue acreditado **31,625 de 40**. Siguiente comprobación: No repetir cortes radiales sin ventaja medida. Comparar el requisito residual de Sx con un límite directo de la contribución de caras que combine el Gram global con el presupuesto del componente FB. Usar el margen congelado de la banda media como control; no instalar nada por separado. [Cribado y recibo](checkpoints/Reserva/fb_sx_regiones_3175_20261201/README.md).

## Contacto interno · testigo directo de Sx en s = 31,75

Se reproduce el control de 254 filas. Los testigos directos representan entre 99.960806% y 99.993913% de la cota Sx archivada. La sustitución hipotética da núcleo 1.020065556e-04. La mejora regional de la ronda previa queda sólo como diagnóstico porque se usó el presupuesto final, no el preliminar de Sx. Se conserva como certificado congelado el núcleo 1.020941169e-4 del solapamiento por soporte. No se instala ningún cambio; sigue acreditado **31,625 de 40**. Siguiente comprobación: Aclarar y comprobar una cota autoconsistente para todo el subintervalo, usando el presupuesto de entrada de Sx y las desigualdades dinámicas de D/Q/β. No sustituirlo directamente por el presupuesto posterior sin una prueba de recinto. El Gram actual apenas deja margen de optimización numérica. [Cribado y recibo](checkpoints/Reserva/sx_testigo_3175_20261201/README.md).

## Contacto interno · recinto de Sx para el paso completo en s = 31,75

Control de 254 filas reproducido. Núcleo 9.782776893e-05; banda media 7.965916659e-05. Cierre conjunto congelado: sí. Tramo causal **31,625 de 40**, sin instalar nada. Siguiente comprobación: Validar por marcha causal desde cero con la forma media y un recinto sin ciclos de Sx. La menor ventana que cerró en este barrido estático fue 64. No trasladar presupuestos de otra fila ni un resultado futuro; reutilizar únicamente el presupuesto ya obtenido con el control anterior en el subintervalo que se está procesando. Preferir primero Sx solo, si basta, para no añadir el dual de solapamiento; mantenerlo como alternativa con margen mayor. Conservar el selector y la historia que no se toca. [Cribado y recibo](checkpoints/Reserva/recinto_3175_20261201/README.md).

## Contacto interno · marcha causal con recinto de Sx

Tramo acreditado **31.750 de 40**; 253 filas previas intactas. Primer rechazo s=31.875, bandas núcleo, exterior ≥160. Siguiente comprobación: Auditar primero el rechazo en s=31.875 usando el mismo puente y presupuesto previo. Aislar las bandas que quedan fuera (núcleo, exterior ≥160), sin reinstalar nada sobre las que ya pasan. [Marcha y recibo](checkpoints/Reserva/recinto_causal_3175_20261201/README.md).

## Contacto interno · auditoría de s = 31,875 a historia fija

Se reproducen sin cambios las 255 filas del control. El núcleo queda en 1.011652625e-04 aun anulando sólo la cara del paso actual. La envolvente exterior de 114 formas da 9.057637299e-05 y deja 0 celdas fuera. Sigue acreditado **31,75 de 40**. No repetir un ajuste que actúe únicamente en la subventana 254. Cuantificar, con los recintos de Sx ya válidos y el soporte certificado de FB, el recorte del transporte de caras sobre historia aceptada anterior a 254. Propagar una alternativa paralela D/Q/β sin retroalimentar el selector. Conservar la nueva envolvente exterior sólo como candidata: no instalarla hasta cierre conjunto. Mantener la puerta de cruce por r60 más entrega útil. [Auditoría, datos y recibo](checkpoints/Reserva/auditoria_31875_20261201/README.md)

## Contacto interno · transporte conjunto FB–Sx a s = 31,875

Núcleo de 1.043222493e-04 a 1.028726389e-04; exterior 9.057637299e-05. El núcleo no cierra: al menos una banda sigue fuera incluso con las 96 emisiones. Sigue acreditado **31,75 de 40**, sin cambios causales instalados. Siguiente comprobación: Antes de otra marcha, medir la ganancia residual de adelantar el transporte de caras a j=190 y j=163, primero a historia fija y usando sólo recintos certificados. Si ese ahorro es insuficiente, desglosar la contribución acumulada de transición y carga en D en lugar de repetir esta misma cuadrícula de ventanas. Mantener E6² + 64 E31² como candidato exterior, sin instalarlo por separado. No habilitar piloto sin cruce atribuible por r60 y entrega útil. [Cribado, datos y recibo](checkpoints/Reserva/transporte_31875_20261201/README.md)

## Contacto interno · adelanto verificado a s = 31,875

El candidato empieza a reducir caras en j=196. Se verifica equivalencia entre j=163 y j=190 a historia fija. Núcleo de 1.028726389e-04 a 1.009261059e-04; exterior 9.057637299e-05. La banda exterior sigue pasando a historia fija; el núcleo aún excede el límite. Se conservan 255 filas de control, se acredita **31,75 de 40** y se registra el trabajo de transición y carga por fila. Siguiente comprobación: No repetir inicios de la misma cara. Medir la sensibilidad de la holgura a los términos acumulados de transición y carga del núcleo, con ramas verificadas y perturbaciones unilaterales a historia fija. Buscar una cota independiente sólo para un término que alcance el ahorro requerido; conservar E6² + 64 E31² sin instalarla por separado. [Resultado y recibo](checkpoints/Reserva/adelanto_31875_20261201/README.md)

## Contacto interno · sensibilidad del núcleo a s = 31,875

Transición: primer recorte ensayado que pasa 10 % / 0 % (cota 9.997193988e-05); el anterior 5 % / 0 % no pasa. Proyección de carga: ni el mayor recorte ensayado baja del límite (cota 1.008770021e-04). Ambas: primer recorte ensayado que pasa 10 % / 10 % (cota 9.996712947e-05); el anterior 5 % / 5 % no pasa. Son recortes hipotéticos: sigue acreditado **31,75 de 40** y no se instala ningún cambio. Siguiente comprobación: Dar prioridad a la norma de transición: contrastar, con la misma caja de componentes y el mismo presupuesto cuadrático por banda, un mayorante diagonal celda a celda de UᵀU antes de la optimización. La diagonal con pesos positivos se puede verificar por suma de cuadrados; intersectar con el dual vigente y medir el ahorro real por subintervalo. No instalar un porcentaje hipotético. Conservar candidato exterior E6² + 64 E31² y la puerta física de entrega. [Resultado y recibo](checkpoints/Reserva/sensibilidad_31875_20261201/README.md)

## Contacto interno · cota diagonal de transición a s = 31,875

Cota del núcleo de 1.009261059e-04 a 1.002888145e-04 con historia fija. La banda exterior conserva 9.057637299e-05. El núcleo todavía supera el límite por 2.888144936e-07. Se conservan las 255 filas del control y el tramo **31,75 de 40**. Siguiente comprobación: No ampliar la cuadrícula de diagonales. Contrastar un dual que conserve el bloque 3×3 de cada celda: mantener el mismo presupuesto, descomponer la caja por componentes y obtener un techo del residuo cuadrático por bloque, con verificación independiente. Conservar el candidato exterior y descartar el cambio si no alcanza la holgura necesaria. No habilitar piloto sin cruce atribuible por r60 y entrega útil. [Resultado y recibo](checkpoints/Reserva/diagonal_31875_20261201/README.md)

## Contacto interno · residuo acoplado a s = 31,875

Cota del núcleo de 1.002888145e-04 a 1.002853400e-04 con historia fija. La banda exterior conserva 9.057637299e-05. El núcleo todavía supera el límite por 2.853400022e-07. Se conservan las 255 filas de control y el tramo **31,75 de 40**. Próxima comprobación: No ampliar el banco de diagonales ni la cuadrícula de cortes. Medir cuánto deja de ahorrar el uso de valores absolutos en la envolvente del Jacobiano de transición: verificar un contraste firmado con un recinto intervalar de la misma subventana, sin cancelar términos que sólo coincidan en una trayectoria central. Conservar la forma exterior y la puerta física. Sin piloto hasta demostrar cruce atribuible por r60 y entrega útil. [Resultado y recibo](checkpoints/Reserva/bloque_31875_20261201/README.md)

## Contacto interno · Jacobiano firmado a s = 31,875

Cota del núcleo de 1.002853400e-04 a 1.002853236e-04; exterior 9.057637299e-05. El término firmado gana en 8 de 65 subintervalos frente al mínimo no firmado en la misma entrada. El núcleo todavía excede el límite por 2.853236231e-07. Se conservan las 255 filas de control y el tramo **31,75 de 40**. Próxima comprobación: Cerrar la secuencia de refinamientos locales de esta cota de transición: no se justifica repetir la misma familia para pasar el umbral. Conservar el último tramo acreditado, el candidato exterior y el resultado negativo. Avisar antes de abrir una tarea distinta; la próxima tarea es cribar el contacto con el mediador χ preparado antes del solapamiento, en lugar de iniciar con su desajuste libre. Antes de una evolución, comprobar en archivos qué falta del contraste, presupuestar el trabajo de preparación y preregistrar controles cargada/gemela, fases opuestas y referencia sin preparación; conservar los mismos umbrales y r60. [Resultado y recibo](checkpoints/Reserva/signo_31875_20261201/README.md)

## Contacto interno · arranque del mediador preparado

Se separó el inventario de preparación del flujo: el mayor cambio inicial individual retira 2,13047e−6 M2 y queda casi todo fuera de r60; la carga inicial, el flujo inicial de Q y su primera derivada son invariantes al cambiar sólo χ y χ̇. La entrega sigue indeterminada. No se integró el contacto y no se modifica el tramo anterior (31,75 de 40). Siguiente verificación: ejecutar la [respuesta tangente breve prerregistrada](checkpoints/Reserva/preparacion_chi_20261201/PROTOCOLO.md) y contrastar s≤4 con los chorros de arranque a dos pasos, sin confundir convergencia de la referencia congelada con una cota para M2. [Resultados y recibo](checkpoints/Reserva/preparacion_chi_20261201/README.md)

## Contacto interno · pantalla tangente de χ preparado

Se ejecutó la respuesta tangente recíproca de coeficientes congelados hasta s=4, con ambas esferas e inventario disjunto. Máximos absolutos del contraste integrado: 2.594979e-14 en E y 2.395357e-19 en Q. No acreditan transferencia; sigue indeterminada la entrega porque no hay error de flujo de una referencia variable. Siguiente comprobación: Registrar y acotar la variación de los coeficientes y las fuentes de residuo de la referencia conjunta, separando el defecto de base del de linealización. Si no se puede acotar su efecto sobre las superficies y la receptora, conservar este resultado de pantalla y no ampliar la ventana ni abrir piloto por convergencia numérica. [Resultados y recibo](checkpoints/Reserva/tangente_chi_preparado_20261201/README.md)

## Contacto interno · balance discreto de χ preparado

Se distingue la fuente debida a la referencia congelada, la diferencia esfera–caras y el residuo de integración a s≤4. Máximos absolutos de fuente en los contrastes (E, Q): 9.1320653e-06 / 1.0113054e-05; diferencia esfera–caras: 2.4202761e-14 / 2.0419714e-19. Estos términos no son entrega atribuible. Sigue sin autorizarse un piloto. Siguiente comprobación: referencia variable local corta, basada en velocidad y aceleración iniciales y con presupuesto de residuo para ambas superficies antes de extender nada. [Balance, casos y recibo](checkpoints/Reserva/balance_chi_congelado_20261201/README.md).

## Contacto interno · referencia χ variable de arranque

Se cancelan los coeficientes iniciales constante y lineal del residuo de base y tangente. En la ventana s≤0,04 el contraste de flujo máximo E / Q es 6.182518e-15 / 5.786244e-17 y la proyección firmada de fuentes 1.533872e-06 / 5.726511e-07; no son medidas acreditadas de entrega. Falta propagar ambos residuos a un presupuesto de error verificable en las superficies antes de alargar la ventana; no hay piloto. [Resultados y recibo](checkpoints/Reserva/referencia_variable_chi_20261201/README.md).

## Contacto interno · propagación a la traza de χ

En s≤0,04 se separan los errores de base y tangente y se obtiene el mayorante conjunto E / Q de 3.568341e-08 / 2.291971e-09 en donante r60 y 5.364146e-10 / 1.182726e-11 en receptora r40, para la traza numérica semidiscreta y no para M2 completo. Falta el error de preparación finita y de traza espacial; no se extiende la ventana ni se habilita piloto. [Mayorante, control y recibo](checkpoints/Reserva/propagacion_local_chi_20261202/README.md).

## Contacto interno · resto de preparación finita de χ

Se separa el resto dinámico de la contribución cuadrática al flujo. En s≤0,04 el techo conjunto de la traza numérica en donante r60 es 3.568750e-08 / 2.292011e-09 para E / Q; no se interpreta como entrega. La comparación a 256/512/1024 nodos no acredita error espacial de malla. Siguiente comprobación: traza espacial independiente más malla adicional antes de encadenar tramos. Sin piloto. [Resultados y recibo](checkpoints/Reserva/preparacion_finita_chi_20261202/README.md).

## Contacto interno · sensibilidad espacial de χ preparado

En la referencia s≤0,04, contraste del cambio de malla 0,5→0,25, con máximo E / Q en donante 2.652612e-16 / 3.567251e-19 y en receptora 5.536856e-19 / 4.227979e-20. Se separa cambio de interpolante y cuadratura; no hay cota al continuo. Siguiente comprobación: un solo reinicio corto de referencia, propagando error de posición/velocidad y contrastando con una marcha reducida independiente, antes de decidir si se justifica encadenar. Sin piloto. [Sensibilidad y recibo](checkpoints/Reserva/sensibilidad_espacial_chi_20261202/README.md).

## Contacto interno · un reinicio local de referencia

Misma lectura y paneles, errores heredados hasta s=0,04. Donante r60, cotas E / Q de tramo único 5.2048338e-09 / 6.2043552e-10 y con empalme 1.6758261e-09 / 1.9510772e-10; receptor, 8.0658456e-13 / 4.5481868e-14 y 1.9462348e-13 / 1.3609931e-14. El control RK4 coincide dentro de ambas cotas. No se amplía la ventana ni se acredita preparación finita o descarga. Antes de encadenar de nuevo, determinar si la ganancia de margen y el costo permiten acercarse a una ventana relevante; no repetir por inercia. [Comparación y recibo](checkpoints/Reserva/reinicio_local_chi_20261202/README.md).

## Contacto interno · masas con signo en el empalme de χ

Mismo empalme y horizonte s=0,04. En el segundo tramo, donante E / Q: 1.1821255e-09 / 1.3939252e-10 con el estimador anterior y 6.6797187e-10 / 1.1352338e-10 con masas signadas, sin borrar errores heredados. No se amplía la ventana. Siguiente decisión: examinar estabilidad del operador de vacío espacial signado antes de encadenar; no extender el método por inercia, no piloto. [Cotas y recibo](checkpoints/Reserva/oscilador_signado_chi_20261202/README.md).

## Contacto interno · límite y cierre del refinamiento por empalmes de χ

La ventana de evaluación para una descarga del contacto es 0≤s≤40; no confundirla con la pantalla s≤4 ni con el alcance demostrado de s≤0,04. El operador de vacío con signo conserva energía, pero la cota global del acoplamiento restante alcanza 791,73 por unidad s y no hay transporte localizado acreditado hasta r60/r40. Alcanzar s=40 exigiría 2.000 tramos de 0,02 sin un presupuesto defendible de error y coste. **Se cierra este refinamiento en s=0,04, no se encadenan más tramos.** No equivale a descartar el contacto físicamente. Mantener el piloto en espera hasta predicción atribuible conjunta en r60 por encima de error y trabajo, con los mismos mínimos y entrega útil a la receptora. El próximo frente, si se justifica, debe cambiar una hipótesis o el método de propagación, y anunciarse antes de ejecutarlo. [Límite, prueba y recibo](checkpoints/Reserva/limite_estabilidad_chi_20261202/README.md).

## Contacto interno · última atribución por origen, detenido en s=0,04

La prueba única del revisor conserva error heredado y acoplamiento en los cuatro casos. Origen de mayor cota E / Q en donante r60: resto / resto; en receptora r40: resto / resto. La cota conjunta incluye cruces y coincide con la directa sin máscaras a 2.1483e-16 relativo. Estas cotas no identifican el error real. No existe envolvente verificable para s>0,04; se detiene aquí, sin extender, reiniciar ni lanzar piloto. [Prueba única, datos y recibo](checkpoints/Reserva/origenes_error_chi_20261202/README.md).

## Contacto interno · prueba única RK4 + Hermite, detenida

Acreditado hasta s=0.400; último bloque calculado s=0.400, motivo: máximo autorizado. Prefijo 0–0,04 contra el archivo: aprobado. Se conservan el flujo firmado, la envolvente temporal con errores heredados, todos los grados del residuo, costes y recibo reproducible. Se reservan 25 % y 25 % para preparación finita y espacio. No se ejecuta otro bloque ni se reactiva la programación. Piloto en espera. [Prueba, datos y recibo](checkpoints/Reserva/rk4_hermite_chi_20261202/README.md).

## Contacto interno · residuo cuadrático signado (prueba puntual cerrada)

Control exacto del primer bloque 9.19967292e-11; candidato 8.11253954e-12, descenso 91.182 %. Los cuatro casos llegan hasta s=0,4; peor cargada 1.22454433e-04, objetivo cumplido, mismos flujos firmados y controles en ambas superficies. No se extiende la trayectoria. La automatización y el piloto siguen en pausa. [Método, datos y recibo](checkpoints/Reserva/residuo_cuadratico_signado_20261202/README.md).

## Paso 3 · retorno radial de la onda de carga (detenido antes de integrar)

El contacto con χ preparado queda cerrado en s=0,4. Para la prueba radial distinta, las cajas R512/R576 confirman el origen de la onda dominante a τ=300; su copia invierte la corriente inicial y conserva carga positiva. Variar solo la rampa interior altera los inventarios de entrada en 8,11×10⁻⁷ E y 6,18×10⁻⁷ Q en vacío; el archivo no acredita una cota de su efecto en el contraste de descarga. La puerta previa no pasa: cero evoluciones, dictamen físico indeterminado. Conservar los umbrales y la pausa de automatización y piloto. No captura ni recarga. [Protocolo, resultado y reproducción](checkpoints/Reserva/retorno_radial_20261202/README.md).

## Paso 3 · traza histórica de carga y espera recuperada, retorno en pausa

R512, h=0,025: 720.000 pasos de carga y espera en total, con registro de los seis campos y velocidades de las dos celdas de r60 al paso nativo. Flujos reconstruidos frente al archivo con diferencias máximas de 5,943×10⁻¹⁴ E y 1,757×10⁻¹⁴ Q; cuatro cortes cotejados, τ=300 coincide byte a byte con ambas referencias R512 y las dos trazas replican desde copia limpia. No se obtiene cota del recorte sobre el retorno posterior: faltan las dos respuestas no lineales y sus términos cruzados en la cara r60. No se reabre el retorno; piloto y automatización siguen en pausa. [Protocolo, lectura de la traza y recibo](checkpoints/Reserva/traza_historica_r60_20261202/README.md).

## Paso 3 · diagnóstico de sensibilidad entre tres rampas interiores (cerrado)

El par 62→61 pasó los márgenes con sus controles, por lo que se añadió 64. Los tres pares pasaron. El mayor límite superior absoluto en r60 fue el de 61→64: 2,440889×10⁻⁸ E y 2,434987×10⁻⁸ Q, frente a 4,16036×10⁻⁸ E y 4,61906×10⁻⁸ Q. Se usaron los flujos de campos completos desde s=0, se conservaron ambos cambios por donante y se cotejaron inventarios, paso, malla, caja y mitades tardías. Las 24 ramas, las series, los estados finales y el resultado coincidieron desde copia limpia. Aprobado únicamente para la sensibilidad entre estos tres recortes. No se interpreta una descarga ni se abre una fase adicional. Retorno nominal, piloto, captura, recarga y automatización siguen en pausa. [Resultado, método y recibo](checkpoints/Reserva/sensibilidad_recorte_radial_20261203/README.md).

## Paso 3 · revisión archivada del retorno radial (terminada)

Se verificó el ZIP local sin modificarlo ni publicarlo. Los balances individuales con onda se leyeron a Δs=0,25; la comparación con los controles históricos sin onda usó tiempos enteros comunes, Δs=1, sin interpolación. En 260≤s≤300, tras restar el fondo sin onda, el contraste nominal en r60 cambia de signo entre mitades y el balance de r40 y la corona no respalda un origen nuclear. El pequeño cierre tardío no es una cota de propagación ni un negativo certificado. El aprobado anterior sigue limitado a la sensibilidad de los tres recortes. Cero corridas nuevas. [Informe](checkpoints/Reserva/revision_archivada_retorno_20261205/README.md) · [Script](checkpoints/Reserva/revision_archivada_retorno_20261205/auditar.py) · [Huellas](checkpoints/Reserva/revision_archivada_retorno_20261205/HUELLAS_SHA256.md).
