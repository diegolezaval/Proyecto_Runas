# Reserva, paso 3 · balance de diseño del par 0,010/0,005

**Revisión cerrada sin nuevas corridas.** El par comparte un mecanismo de depósito medido, pero el archivo no acredita su retención diferencial a la hora de leerlo ni una ventaja de descarga comprobable en energía y carga. No es un protocolo de ejecución. El diagnóstico de r≈18 queda cerrado en τ=497; piloto, captura, recarga y automatización siguen en pausa.

## Depósito y espera

Ambas donantes partirían de la misma preparación radial M2 de ω=0,9. Se les aplicaría el mismo tipo de depósito de Φ: paquete esférico entrante de carga positiva, mismo soporte 96<r<144, envolvente, portadora ν=3,2 y fase, con amplitudes 0,010 en la cargada y 0,005 en su comparadora. El gemelo sin pulso de los ensayos históricos no sustituye a esa comparadora. Los saldos siguientes se toman de la lectura fina de [las tres amplitudes](../paso2_20261117/amplitud_menor/RESULTADO.json); al tomar la diferencia de dos saldos de núcleo se cancela el control histórico común.

| Magnitud M2 | Amplitud 0,010 | Amplitud 0,005 | Diferencia alta−baja |
|---|---:|---:|---:|
| E inicial del paquete | 0,3380174700 | 0,0845043660 | 0,2535131040 |
| Q inicial del paquete | 0,1055575135 | 0,0263893784 | 0,0791681352 |
| Aumento E dentro de r40 en τ240 | 1,71730587×10⁻⁴ | 4,01011057×10⁻⁵ | 1,31629481×10⁻⁴ |
| Aumento Q dentro de r40 en τ240 | 1,89682319×10⁻⁴ | 4,44505749×10⁻⁵ | 1,45231744×10⁻⁴ |

La [retención publicada](../paso3_20261118/RETENCION.json) mide sólo 0,010 frente al gemelo histórico: a τ300 conserva 96,9043 % de su exceso de E y 97,4063 % de Q respecto a τ240 dentro de r40. El residuo E−0,9Q de ese exceso ronda 1,28×10⁻⁷ en τ300: no es una cota general de extracción. No se ha medido en archivo la retención alta−baja de este par a τ300. El 1,26 % en E y 1,27 % en Q que representan los mínimos de misión respecto al diferencial en τ240 son una escala para el diseño, no una estimación de lo recuperable después de la espera.

La preparación de base común desde campos nulos empleó actuadores ideales con trabajo en Φ de +2613,006175 y en χ de −87,373173, y energía final 2525,633310 M2. Las cifras de paquete de la tabla son insumos de depósito, no energía ni carga útiles recuperadas. Tampoco implican un rendimiento físico del actuador. [Preparación y trabajo archivados](../paso2_20261117/INFORME.md).

## Lectura y alcance del contraste

El antecedente más directo es [el paquete A negativo en Φ](../mision_paquete_negativo_20261125/README.md): frecuencia física incidente centrada en −1,4 y conversión a una banda saliente de carga positiva en torno a +3,2. La entrada en vacío tiene E≈0,0134937421 y Q≈−0,0096027781. En el ensayo histórico se usó la misma lectura en ambas donantes, pero no el par emparejado de este diseño. Los extremos superiores D+3U históricos en r60 fueron 2,49221×10⁻⁷ E y 2,46356×10⁻⁸ Q: 14,98 % y 1,33 % de los mínimos de misión, respectivamente. No son cotas para el par 0,010/0,005.

El [cálculo publicado de sensibilidad de equilibrio](../sensibilidad_carga_20261126/README.md) no determina el signo a escala del depósito. Si se reescala sólo su secante favorable por la diferencia de carga del par en τ240 respecto del exceso histórico en τ300, salen ≈9,0×10⁻¹³ E y ≈1,0×10⁻¹² Q. Es una comparación ilustrativa con perfiles estacionarios lejanos, no una cota, una derivada local validada ni una predicción para el par real. No se prescribe otra corrida ni se asigna un coste de ensayo a una lectura que no pasó este filtro de diseño.

## Condición para reabrir el paso 3

1. Disponer de los dos estados preparados con el mismo tipo de depósito, verificar sus saldos de núcleo y corona tras la misma espera y fijar una sola lectura para ambos, con sus controles propios sin lectura.
2. En **una misma ventana justificada** de r60, definir Y como flujo neto firmado con lectura menos el propio control sin lectura, corregido por aportes auxiliares no incluidos ya en ese flujo. Para A la entrada ya cruza la esfera y se cuenta una sola vez. Para una fuente interna medir y descontar por donante el trabajo efectivo y, si la fuente transporta carga, su aporte de Q; un actuador neutro en χ no añade Q directamente. Definir D=Y_cargada−Y_comparadora.
3. Con los mínimos de misión **sin reescalar**, exigir conjuntamente, tanto para Y_cargada como para D, **límite inferior con margen 3U > 1,66414371×10⁻⁶ en E y > 1,84762579×10⁻⁶ en Q**, usando una incertidumbre verificable para cada contraste y canal. Atribuir el saldo al núcleo por concordancia del flujo en r40 con su pérdida de inventario y el cambio 40≤r<60; el vaciado de la corona no basta. Antes de una nueva prueba se exige una predicción diferencial comprobable para ambos canales, no sólo almacenamiento, una banda abierta o una señal propia de la cargada.

Sin esa preparación y esa lectura, el paso 3 queda pendiente. No se habilita piloto, captura ni recarga.

Fuentes consultadas en `02655defb2282a08267152dbd7caa22453e4e141`. Este balance sólo compara resultados, inventarios y cálculos publicados; no integra M2 ni reabre r≈18.
