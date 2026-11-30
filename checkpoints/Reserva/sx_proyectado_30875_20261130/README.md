# Contacto interno · la proyección de Sx mejora la cota, pero no cierra s = 30,875

La proyección directa de Sx en el peso de caras, con el mismo resolvente y control de los residuos, reduce la contribución ponderada de Sx un **4,29 %** en las últimas 96 subventanas. La cota congelada del núcleo mejora de **1,054237717 × 10⁻⁴** a **1,034593383 × 10⁻⁴**, todavía **3,46 %** por encima del límite. Los 247 pasos del control se reproducen exactamente en dos clones. No se instala el cambio y el tramo validado sigue en **30,75 de 40**.

| Pasos finales donde se reemplaza la cota de Sx | Recorte de Sx ponderado en la última fila | Cota del núcleo con historia congelada |
| --- | ---: | ---: |
| 16 | 4,34 % | 1,051680112e−4 |
| 32 | 4,32 % | 1,047389206e−4 |
| 64 | 4,30 % | 1,039656201e−4 |
| 96 | 4,29 % | 1,034593383e−4 |

En la fila de rechazo, la emisión local de Sx pasa de 2,191608490e−5 a 2,095586617e−5. Repartir su soporte en cuatro cortes alternativos no mejora el mayorante del resolvente completo. El descuento sobre las 96 subventanas reduce D en 8,459199115e−7, insuficiente. El umbral del ensayo anterior para quitar una fracción uniforme de Sx en esa ventana era 11,79 %; las dos cifras no son intercambiables, porque el recorte aquí varía por fila.

La siguiente prueba del mismo contacto cambiará cómo se acota el transporte de caras, no repetirá sólo la partición de Sx. Debe comparar pesos que conserven el soporte de caras, con su propia tasa discreta, fuente, realimentación, Sx y saltos, y exigir que la cota congelada cierre antes de instalar nada. No retocar la referencia, E8, E2/E3, radios o umbrales físicos. No se mide entrega ni se habilita piloto.

[Protocolo](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
