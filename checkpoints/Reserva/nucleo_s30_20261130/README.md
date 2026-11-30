# Contacto interno · activar antes el mínimo de caras cierra s=30 a historia fija

El tramo validado sigue en **29,875 de 40**. Reproduje las 240 filas y sus detalles hasta s=30, incluido el rechazo del núcleo en r=0,0125: **1,007173995e−4** contra el límite de 1e−4. Las otras cuatro bandas pasan con los radios del selector.

Si se adelanta el mismo mínimo de caras sin reaprovechar ahorros para otras cotas, la cuadratura del núcleo queda así a historia fija:

| Primera fila con mínimo localizado | Cota en s=30 | Resultado |
| --- | ---: | --- |
| s=23,875 (vigente) | 1,007173995e−4 | No cierra |
| s=23,25 | 1,001236817e−4 | No cierra |
| s=23,0 | 9,993443204e−5 | Cierra con margen estrecho |
| s=22,625 | 9,969206986e−5 | Cierra |
| **s=20,5** | **9,894212112e−5** | **Cierra con 1,06 % de margen** |
| s=0,125 (extremo) | 9,853099121e−5 | Cierra |

Desde s=20,5 (j=163) se obtiene cerca del **81 %** del ahorro que permitiría activar desde el origen, conservando las primeras 163 filas. Es el candidato para la siguiente marcha. No se tocan ni se reutilizan como mejoras las demás bandas: en este cribado conservan sus cotas y radios archivados. El resultado no acredita s=30 hasta recalcular desde s=0 con el selector normal.

Como contraste, en las últimas 32 emisiones haría falta reducir **4,52 % de Sx** o **6,95 % del resto** para cerrar por sí solo, manteniendo lo demás fijo. Retirar cualquiera de las dos fuentes en una sola emisión no basta. No se han demostrado esos ahorros ni es necesario ensayarlos antes de la variante temporal.

Dos clones limpios reproducen los datos byte por byte. No se mide transferencia útil ni se habilita el piloto. Se mantienen M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y los requisitos de cruce atribuible por r60 con entrega útil.

[Protocolo](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
