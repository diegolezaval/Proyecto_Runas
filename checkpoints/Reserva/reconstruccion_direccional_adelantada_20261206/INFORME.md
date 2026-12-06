# Entrada durante el retorno · reconstrucción en vacío

**Dictamen: indeterminado.** El cálculo independiente apoya una entrada pequeña, pero no convierte los términos forzados y de interferencia en una cota física de lo que entra durante el retorno. No se abrió la etapa de donantes.

Se reprodujeron en serie la referencia de τ=0 a 240 y la preparación adelantada de τ=−384 a 240, sin cambiar amplitudes, fase, tiempos ni la malla R576. La reconstrucción integra a cada paso las fuerzas no lineales de Φ y χ y el ajuste del operador prolongado. Conserva el retorno central y separa el cruce de los campos, en vez de recortar el flujo neto por signo. Los inventarios guardados en los cortes comunes coincidieron exactamente con los publicados. La mayor discrepancia absoluta integrada entre reconstrucción **completa** y flujo físico durante τ125…240 fue **4,20×10⁻¹⁴ E / 1,01×10⁻¹⁴ Q**. Eso valida el balance algebraico, no el sentido de la fuente dividida.

## r60 durante τ125…240

Signo positivo hacia dentro. Se muestra el corte de fuentes r60; los cortes independientes r58 y r62 están en los resultados.

| Contribución, integral firmada | Referencia E / Q | Adelantada E / Q |
|---|---:|---:|
| Asignada a entrada por fuentes exteriores | −3,61×10⁻¹⁴ / −6,49×10⁻¹⁵ | +4,2291×10⁻⁹ / +3,8065×10⁻⁹ |
| Complemento, dominado por el retorno | −0,3380170 / −0,1055575 | −0,3380004 / −0,1055422 |
| Cruce explícito | −2,43×10⁻¹⁴ / +3,11×10⁻¹⁴ | −3,2954×10⁻¹⁰ / −3,3459×10⁻¹⁰ |

La asignación diferencial a entrada cambia al mover el corte como máximo **5,03×10⁻¹² E / 4,65×10⁻¹² Q** en integral absoluta; el mayor cambio de su primer momento es **7,73×10⁻¹⁰ E·τ**. La suma hasta τ240 da una diferencia central de **+3,0641×10⁻¹⁰ E / +1,0228×10⁻⁹ Q** y **−8,7051×10⁻⁸** en centroide. Al truncar en τ105, las diferencias de energía y carga centrales serían −3,9752×10⁻⁸ y −3,5160×10⁻⁸; ese corte no incluye la cola de la entrada, por lo que no decide el presupuesto.

**Qué queda sin asignar.** En el tramo principal la integral absoluta del cruce diferencial es **3,742×10⁻⁶ E / 4,396×10⁻⁶ Q** y la de su primer momento **7,066×10⁻⁴ E·τ**. Se midió el cruce: no se lo atribuye a la entrada ni se usa su pequeña integral firmada como cota de la dirección. Su escala absoluta es unas 286 y 256 veces los márgenes adicionales de 1,31×10⁻⁸ E y 1,72×10⁻⁸ Q; no es un error físico medido. No se obtuvo un límite independiente sobre cuánto de esa respuesta forzada/interferente podría confundirse con radiación entrante. Los tres cortes comparten esa posibilidad. El presupuesto completo sigue sin certificar: tampoco se midió la cola posterior a τ600 ni se acotó su primer momento frente a la tolerancia de **2×10⁻⁵** en centroide. Separadamente, esta corrida no da una cota del efecto de entrada residual en la lectura de la donante hasta τ540.

## Alternativa y parada

La medición que podría decidirlo es un puerto direccional en un collar de dos caras, calibrado para las bandas lenta y rápida, con fuerza y reflexión acotadas. Dos relecturas con la misma entrada, una que reproduzca el retorno medido del centro y otra que lo suprima, aislarían la **nueva entrada que genera el retorno**. Habría que cotejar la rama con retorno con el vacío intacto, medir la cola y su momento y comprobar el transporte de la envolvente a la lectura de la donante por separado. No equivale a repetir el ajuste ni a borrar el retorno y dar por anulada su interacción. [Método, controles y diseño de la medición](METODO_VALIDACION.md).

Me detuve en τ240. No hubo otro frente, donantes, espera de retención, prueba finita, captura, recarga ni piloto. La automatización recurrente no se reactivó.

[Prerregistro](PROTOCOLO.md) · [Resumen](RESUMEN.json) · [Detalles por rama (JSON comprimido)](RESULTADO.json.gz) · [Normas de las fuentes por bloque (CSV comprimidos)](FUENTES_BLOQUES.tar.gz) · [Recibo](RECIBO.json).
