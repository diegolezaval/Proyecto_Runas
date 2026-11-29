# Contacto interno · diagnóstico de s=29,875

El tramo validado sigue en **29,75 de 40**. Al reproducir desde cero las 239 filas de la marcha se confirma que el rechazo de s=29,875 está en el centro, r=0,0125: la forma en cuadratura da **1,011772904e−4** contra **1e−4**. No fallan las otras bandas con los radios finales.

La subida del radio de [40,60) de 1e−7 a 1,5e−7 **no cambia** la cota del núcleo ni D, Q, fase o energía localizada en esos dos intentos de la misma fila. Se mantuvieron iguales la entrada y los otros cuatro radios. El radio menor no alcanza a cubrir la propia cota de esa banda (1,086724070e−7), así que no se sustituye por él.

## Qué domina el rechazo

- El trabajo de las caras de la ventana aporta **82,45 %** del presupuesto acumulado D. A la última fila llega con techo **1,736705277e−5**, frente a **2,478118334e−5** antes del mínimo localizado.
- El desplazamiento Sx aporta **68,21 %** de la energía localizada de caras y la realimentación restante **31,22 %**. Los defectos numéricos no explican la diferencia.
- Reducir Sx en una sola emisión, aun por completo, no basta. Reducirlo uniformemente un **7,10 % en las últimas 32 emisiones** o un **3,37 % en 64** cerraría a historia fija. Son umbrales diagnósticos, no ahorros demostrados.

## El candidato que sí cierra a historia fija

Usar antes el mismo mínimo de caras, ya alimentado con emisiones propagadas desde s=0, cuesta menos que buscar otro peso o ajustar γ. No se cambia nada fuera del núcleo.

| Primera fila con mínimo localizado | Núcleo en s=29,875 a historia fija | Resultado |
| --- | ---: | --- |
| s=25,375 (vigente) | 1,011772904e−4 | No cierra |
| s=24,875 | 1,001357887e−4 | No cierra |
| s=24,5 | 9,950706398e−5 | Cierra |
| **s=23,875** | **9,869528798e−5** | **Cierra con más margen** |

La opción s=23,875 adelanta el mínimo 12 filas y deja 1,30 % de margen en el núcleo. Las demás cotas de esa fila se mantienen bajo sus radios en el cribado. Es un cálculo conservador sobre la misma historia, **no una validación causal de s=29,875**. El próximo ensayo debe conservar el ajuste exterior y activar el mismo mínimo desde j=190, sin reutilizar ahorros congelados. Verificar las primeras 190 filas intactas, recalcular los radios con el selector normal y registrar el nuevo primer rechazo. No repetir Gram/FV ni el dual regional sin evidencia de un cambio de cuello de botella.

No se midió transferencia ni se habilitó un piloto. Se mantienen M2, Jacobiano, W, tolerancias, fuerza prescrita, corona y puerta de cruce simultáneo por r60 con entrega útil.

[Protocolo](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
