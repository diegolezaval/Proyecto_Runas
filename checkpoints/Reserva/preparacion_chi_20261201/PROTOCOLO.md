# Prerregistro para la comparación temporal de χ preparado

Se fija este protocolo **antes de ejecutar la comparación temporal**. La identificación inicial de esta carpeta sólo calcula datos en s=0. Usa el alcance del [contacto original](../contacto_interno_20261126/PROTOCOLO.md); no cambia M2, Θ, signos de flujo ni mínimos. Esta es una vía distinta del ajuste de radios en la marcha anterior. La referencia preparada es una hipótesis de montaje, no la afirmación de que el actuador ya existe.

## Dos preparaciones y controles

Para cada combinación archivada de donante cargada/gemela de τ300, separaciones 80/100/120 y fases ±π/2, conservar exactamente Φ y Φ̇. Comparar (i) superposición sin ajuste y (ii) χ+ w con χ̇+ ẇ de la respuesta elíptica, resuelta sobre el solapamiento a s=0. Incluir fase 0 como diagnóstico de simetría, y donante y receptora aisladas con el mismo dominio; el ajuste de contacto debe anularse en aislamiento. No seleccionar una sola geometría después de mirar el resultado. Las dos preparaciones temporales y al menos dos resoluciones espaciales y temporales contrastan discretización; la extensión de caja se coteja por separado. Las fotos, sondas puntuales o estados aislados no equivalen a una solución conjunta.

## Primer contraste barato, no piloto

Antes de una evolución M2 conjunta, comparar una respuesta tangente de horizonte corto. Usar v=δΦ y b=δχ con datum (v,v̇,b,ḃ)=(0,0,w,ẇ). Las mismas laplacianas discretas actúan sobre v y b; la matriz recíproca se deriva de M2:

    DFΦ(v,b) = −K v − 4λ Re(Φ* v) Φ − (g+hχ) Φ b,
    K = m² + 2λ|Φ|² + gχ + hχ²/2,
    DFχ(v,b) = −(M²+h|Φ|²)b − 2(g+hχ) Re(Φ* v).

La primera prueba puede congelar coeficientes para contrastar el arranque (s≤4), contra derivadas instantáneas e integración independiente a dos pasos. Para cualquier inferencia temporal física, acotar la variación del operador y de la fuente y el residuo en la solución de referencia, incluidos los intervalos entre muestras y la diferencia de linealización. Si sólo se puede medir convergencia de la aproximación congelada, informar el resultado como pantalla cinemática, no como cota de M2. No extrapolar de s≤4 a s≤40. No se habilita una ejecución costosa por mejorar una norma interior.

## Libro de energía, carga y decisiones

Registrar los cuatro contrastes primarios y los aislados. Primero diferencia preparado menos sin preparar; luego semidiferencia entre fases opuestas; luego cargada menos gemela. Conservar también cada valor individual sin cancelaciones. Registrar los cambios de inventario de E y Q, el flujo saliente por r60 de la donante y el flujo neto entrante en una región de la receptora por separado; ninguno sustituye a otro. Comprobar emisión o acumulación en el exterior, cierre flujo–inventario y trabajo por fuente residual. Mantener una lectura en r40 para cotejar la corona, sin sustituir r60.

Al inicio registrar ΔE total y el inventario exterior inicial con signos. Para un montaje reversible cerrado, el trabajo neto externo hacia el campo es ΔE, pero un ΔE<0 únicamente implica retirada del campo: indicar quién recibe esa energía y no contársela a la receptora. El gasto real puede incluir pérdidas y aportes adicionales. Para atribuir energía a Reserva, contabilizar trabajo positivo del actuador, extracción y destino de la energía retirada por caso antes de formar contrastes. El inventario exterior inicial se resta como condición inicial en el balance, no como segundo coste de la misma preparación. La carga inicial no cambia al mover sólo χ; no extrapolar esa identidad a tiempos positivos. Cualquier actuador que afecte a Φ requiere una contabilidad de carga independiente.

El cálculo de arranque no decide viabilidad. Un resultado temporal sólo puede avanzar a una prueba más costosa si controla su error de superficie, la continuidad y la contabilidad del actuador, y puede sostener la entrega atribuible dentro de la ventana de misión. Como margen de cribado para la respuesta tangente, exigir error verificable por canal ≤10 % de su mínimo de misión; superar la convergencia temporal de la discretización, sin control de residuo, no lo satisface. Para habilitar piloto se conservan los mínimos **E > 1,66414371e−6 y Q > 1,84762579e−6**, descontados error y trabajo, atravesando r60 con entrega útil y atribuible a la receptora. Si el error no se puede acotar o no se puede asignar el coste, clasificar como **indeterminado**, no como fracaso físico ni autorización.
