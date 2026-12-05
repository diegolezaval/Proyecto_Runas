# Paso 3 · validación previa de frontera interior en r=50

**Indeterminado. La prueba se detuvo antes de repetir el par en R576.** La parte lineal de la frontera candidata no revela un problema de reflexión en la banda lenta resuelta. No se obtiene, en cambio, una cota del cambio físico al retirar el retorno central ni de la cola no lineal después de τ800 que permita decidir un canal. No se integró M2 en esta etapa.

[Resultado estructurado](RESULTADO.json) · [Código](validar.py) · [Recibo](RECIBO.json) · [Par base utilizado](../vacio_modulacion_recalibrada_20261205/INFORME.md)

## Frontera lineal, banda lenta y prefijo

Se conservan los dos pulsos congelados y h=0,025, dt=0,001. El modelo candidato continúa u=rΦ hacia un semieje discreto uniforme en r=50, con la raíz de radiación de la dispersión de Verlet; en cada frecuencia se compara esa impedancia con la recurrencia radial FV exterior. Se usaron tres puntos de anclaje (r=70, 90 y 110) y las dos polaridades temporales del paquete. No se confunde esta validación del empalme lineal con una validación temporal de una frontera implementada para Φ y χ acoplados.

- En la banda lenta (0,2≤k≤0,65), que incluye el centro espectral lento (k≈0,42), la máxima amplitud de reflexión con los tres anclajes es **1,60×10⁻⁸**. En el cálculo integrado de la energía del pulso recalibrado, la reflexión lineal estimada es **2,71×10⁻¹²** al cargar como totalmente reflejada la energía espectral aproximada del primer intervalo no resuelto y del exterior de la banda. El presupuesto espectral de reflexión más interferencia es **7,53×10⁻⁹ E** para ese pulso, **7,52×10⁻⁹ E** para el original. Son diagnósticos del modelo espectral, no cotas certificadas en [0,800] de la frontera no lineal completa.
- Frente al prefijo M2 anterior al retorno, a τ105 la energía del modelo lineal difiere **+1,242×10⁻⁸** por pulso y el centroide **+5,18×10⁻⁷**. En la diferencia recalibrado−original las discrepancias bajan a **−7,76×10⁻¹³ E** y **+1,95×10⁻¹¹** de centroide. El resultado guarda además τ90 y 120 y el cotejo de cuadratura. Este prefijo no valida lo que cambia cuando el retorno y la entrada lenta se solapan.
- La entrada total del modelo discreto libre da **ΔE=−2,5672893×10⁻⁷**. Corrobora el valor puntual previo **−2,5704135×10⁻⁷**, sin convertir el acuerdo en una cota del error total M2.

## Retirar el retorno no equivale a quitar solo una reflexión artificial

En el par M2 archivado, el término cruzado entrante–saliente acumulado del recalibrado alcanza **−5,424×10⁻⁶ E / −7,453×10⁻⁶ Q** a τ180 y es **+2,423×10⁻⁹ E / +2,314×10⁻⁹ Q** a τ800. El original tiene cruce final al orden del redondeo. Esto cuantifica la interferencia en la cara que desaparecería en la superposición lineal, y muestra su cancelación en la ventana. **No cuantifica la modificación de la propia onda entrante al cambiar las fuentes no lineales**, incluida la respuesta de χ. Las trazas de ambos pulsos incluyen el retorno y no observan el contrafactual. El margen diagnóstico previo en E, **2,745×10⁻⁶**, no se puede sustituir por el cruce final. La cota causal del efecto de retirar el retorno queda sin establecer.

## Cola y decisión

En el sustituto lineal plano quedan después de τ800 aproximadamente **5,02×10⁻¹⁰ E y 4,79×10⁻¹⁰ Q** de la entrada recalibrada, calculadas frente a su integral espectral total. En el mismo modelo reconstruido a r60, el incremento firmado entre τ800 y 1200 es **4,33×10⁻¹⁰ E** con primer momento **3,97×10⁻⁷ E·τ**. Son controles lineales, no una cota de la cola M2 ni de su primer momento total. No se usa el centroide como discriminador en esta etapa.

Con las diferencias del par base sería necesario certificar un error total inferior a 2,37×10⁻⁷ E o 1,14×10⁻⁴ en centroide para resolver un desacuerdo. No se ha cumplido esa puerta. No se afirma igualdad, no se cierra por desacuerdo y no se ejecuta el par condicionado. Refinamientos de malla, segunda variación, donantes, receptora, piloto y automatización siguen en pausa.

Relectura desde copia Git limpia byte a byte. El cálculo espectral no ejecuta una evolución M2 y conserva las huellas de los resultados previos que usa.
