# Contacto interno · un transporte de caras más lento cierra s = 30,875 con historia congelada

El perfil simétrico de exponente **0,25** conserva la meseta [11,9875;38,0125] y reduce la tasa discreta de transporte de **0,307143547 a 0,153332379**. Es el único de los ocho perfiles que cierra por sí solo la fila congelada de s = 30,875. Con ese perfil aplicado a la cota de caras de las últimas 32 subventanas, el núcleo baja de **1,054237717 × 10⁻⁴** a **9,178250960 × 10⁻⁵**: queda **8,22 % por debajo** del límite, sin cambiar entrada ni radios. El resultado se reprodujo byte por byte desde dos clones limpios.

| Cota de caras comparada | Límite del núcleo en la fila congelada |
| --- | ---: |
| Publicada | 1,054237717e−4 |
| Proyección de Sx previa, 96 pasos | 1,034593383e−4 |
| Perfil 0,25/0,25, 32 pasos | 9,178250960e−5 |
| Perfil 0,25/0,25, hasta 147 pasos | 9,144167235e−5 |
| Mínimo entre certificados completos, 96 pasos | 9,130743809e−5 |

El perfil de 0,25 reduce la amplificación acumulada y gana margen aun contabilizando la realimentación y Sx con su propio peso. En las últimas 32 subventanas todos los mínimos nuevos corresponden a ese único perfil. La siguiente prueba debe introducirlo sólo a partir de **j=215** (s = 27) y volver a ejecutar el selector normal. Transportar su historia desde j=0, proyectar Sx desde j=151 como en esta prueba y exigir que las primeras 215 filas y sus detalles queden idénticos. No sustituir la repetición causal por las cifras de esta tabla.

**El tramo validado permanece en 30,75 de 40.** No se instaló el perfil ni se habilitó piloto. Se conservaron los 247 pasos de la auditoría, E8, E2/E3, la referencia física, los límites y la puerta de entrega por r60.

[Protocolo y reproducción](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
