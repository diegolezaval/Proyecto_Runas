# Contacto interno · la energía vecina permite validar hasta s = 30,75

La conversión conjunta utiliza la energía ponderada ya disponible de [40,60) además de E3, sin cambiar el modelo, el propagador ni los radios. En el punto congelado s = 30,625, la cota de la banda intermedia baja de **1,036575103 × 10⁻⁴** a **7,879174673 × 10⁻⁵** (−23,99 %). Sólo extender las caras de E3 no bastaba. Las primeras **244 filas**, sus detalles y la serie E8 no cambian. Dos clones limpios producen el mismo resultado byte por byte.

| s | Núcleo | [60,160) | r≥160 | Resultado |
| --- | ---: | ---: | ---: | --- |
| 30,5 | 8,652706729e−5 | 9,794267840e−5 | 7,818684027e−5 | Pasa |
| 30,625 | 9,235785404e−5 | 7,879174673e−5 | 8,330375368e−5 | Pasa |
| 30,75 | 9,864453264e−5 | 8,346610704e−5 | 8,944503059e−5 | Pasa |
| 30,875 | 1,054237717e−4 | 8,847842989e−5 | 9,714873850e−5 | Sólo falla el núcleo |

El prefijo validado pasa de **30,5 a 30,75 de 40**. El siguiente rechazo, en s = 30,875, está sólo en el núcleo, por **5,42 %**. La nueva conversión mantiene margen en la banda intermedia sin retocar la exterior. El siguiente cálculo del mismo frente debe reproducir y separar los términos de la cota del núcleo en j=246, a iguales historia, entrada y radios, antes de repetir recortes de caras o cambiar su soporte.

No se mide transferencia útil ni se habilita piloto. No cambian las condiciones físicas de cruce por r60 y entrega útil.

[Protocolo y reproducción](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
