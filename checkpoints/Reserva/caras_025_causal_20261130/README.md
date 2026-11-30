# Contacto interno · el nuevo transporte de caras valida hasta s = 30,875

El perfil 0,25/0,25 cierra el rechazo del núcleo en la marcha completa con el selector normal. La cota nuclear en s = 30,875 queda en **8,859338303 × 10⁻⁵**, **11,41 % por debajo** de 10⁻⁴. El tramo validado pasa de **30,75 a 30,875 de 40**. Dos clones limpios reproducen los datos byte por byte.

| s | Núcleo | [60,160) | r≥160 | Resultado |
| --- | ---: | ---: | ---: | --- |
| 30,625 | 7,789526694e−5 | 7,879156502e−5 | 8,330375367e−5 | Pasa |
| 30,75 | 8,302764028e−5 | 8,346588198e−5 | 8,944503054e−5 | Pasa |
| 30,875 | 8,859338303e−5 | 8,847815187e−5 | 9,714873845e−5 | Pasa |
| 31 | 9,461977095e−5 | 9,384825141e−5 | 1,053275527e−4 | Sólo falla el exterior |

Las primeras **215 filas**, sus detalles y el registro E8 son idénticos al control. La diferencia acumulada detectada en las emisiones confirmadas del nuevo peso antes de activarlo es cero. El candidato se transporta desde j=0 pero sólo puede reducir la cota de caras desde j=215; Sx se proyecta desde j=151. Se conserva el mínimo con los certificados anteriores y no se confirma la emisión de la fila rechazada.

El nuevo rechazo de s = 31 está sólo en **r≥160**, por 5,33 %. La envolvente exterior llega a su máximo en **r = 253,5625**; la cota anterior a aplicar E8 es 1,425196408 × 10⁻⁴. La próxima prueba del mismo contacto debe identificar en esa celda las formas activas y cuantificar una reducción certificable con iguales entrada, radios y criterios, antes de instalar otro ajuste. No se mide transferencia útil ni se habilita piloto.

[Protocolo y reproducción](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
