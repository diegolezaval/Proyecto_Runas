# Dos bandas coherentes · cribado archivado y cierre

**Dictamen: no identificable para las donantes reales de τ=300; se detiene sin integrar.** El [prerregistro](PRERREGISTRO.md) quedó publicado antes del cálculo de cribado (`5896ab0b03f2e2e7855052092d5ff964292c5922`). El máximo del fondo estacionario es una referencia de conversión común, no una predicción de extracción selectiva. No se abre retorno, piloto, captura, recarga ni automatización.

## Qué dicen los datos en r=60

La [misión negativa archivada](../mision_paquete_negativo_20261125/RESULTADO.json) compara la cargada y la gemela reales, con sus respectivos controles sin onda. Para A sola a E incidente=0,0134937421, media en s=400…480:

| Magnitud | Respuesta cargada Y ± 3U | Respuesta gemela Y ± 3U | Ventaja D ± 3U | Tope positivo D+3U | Mínimo |
|---|---:|---:|---:|---:|---:|
| E | 1,667243×10⁻⁵ ± 5,14528×10⁻⁷ | 1,668042×10⁻⁵ ± 5,14547×10⁻⁷ | −7,98731×10⁻⁹ ± 2,57208×10⁻⁷ | 2,49221×10⁻⁷ | 1,66414371×10⁻⁶ |
| Q | 1,853667×10⁻⁵ ± 1,94591×10⁻⁷ | 1,854295×10⁻⁵ ± 1,96595×10⁻⁷ | −6,27410×10⁻⁹ ± 3,09097×10⁻⁸ | 2,46356×10⁻⁸ | 1,84762579×10⁻⁶ |

A sola extrae del fondo de ambas, pero no separa cargada y gemela y su cota positiva queda por debajo de los dos mínimos. La energía medida en la banda positiva entrante de ese archivo es ≈3,71×10⁻¹⁵, frente a ≈2,96×10⁻⁵ saliente: no mide la respuesta a una B incidente. El [ensayo con actuador en χ](../mision_extraccion_radial_20261124/README.md) emplea otra perturbación, y el [retorno archivado](../revision_archivada_retorno_20261205/README.md) tampoco es un control con B emparejada ni acota el término coherente. Ninguno reemplaza la segunda respuesta compleja de estas preparaciones.

## Referencia algebraica, no un resultado de las donantes

Para Ω=2,3, se tomó P=0,001221169088351656 en h=0,00625 de [BANDA.json](../paso2_20261117/BANDA.json). Con a=|ν_A|=1,4, b=ν_B=3,2, d=b−a, la matriz de ganancia por energía incidente tiene diagonales dP/a y −dP/b y módulo fuera de diagonal d√[P(1−P)/(ab)]. Su autovalor mayor es el máximo sobre reparto y fase en el [modelo estacionario de dos canales abiertos](../../../tratado/29_acceso_lineal_a_reserva.md). En ese modelo ΔQ=ΔE/ω. Aplicando el techo incidente completo:

| Entrada monocromática, fondo común | ΔE | ΔQ |
|---|---:|---:|
| A sola, normalizada a techo E | +2,11862×10⁻⁵ | +2,35402×10⁻⁵ |
| B sola, normalizada a techo E | −9,26895×10⁻⁶ | −1,02988×10⁻⁵ |
| Mezcla ideal con fase óptima del fondo | +4,07012×10⁻⁴ | +4,52235×10⁻⁴ |

El reparto de energía del máximo ideal es ≈51,9 % en A y 48,1 % en B. El valor A de la tabla es una normalización monocromática por E, no una onda certificada bajo el techo simultáneo de Q; el comparador finito admisible es A histórico arriba. La mezcla ideal sí cabe en ambos techos a sus frecuencias centrales (carga entrante absoluta ≈0,00703). A partir de P no se obtiene la fase absoluta del máximo ni la persistencia de esa fase en el ancho de banda. El máximo no es una cota superior ni inferior del resultado radial real. Repetir el cálculo con h=0,0125 y con el valor de la comprobación continua en Ω=2,3 da un máximo cambio observado de 4,95×10⁻⁸ E y 5,50×10⁻⁸ Q en ese fondo solamente. **No hay U defendible para Y_cargada o D de la mezcla**, ni evidencia del origen nuclear de una salida diferencial. En particular, la sensibilidad del fondo estacionario no se resta como si fuera incertidumbre de las dos donantes.

Para ver por qué falta información, aun en un cribado cuadrático con entradas a y b la ventaja contiene 2Re(a* b K_D), además de las dos respuestas a banda sola. El archivo de A no determina K_D. Ni siquiera tener dos respuestas de intensidad por separado resolvería la fase compleja, los términos de fondo o el resto no lineal. Hace falta una respuesta compleja a B con fase y soporte emparejados en cada donante y una cota del resto, o una medición mixta que acote directamente ese término con sus controles. No se presume D=0 ni se descarta toda mezcla físicamente.

## Coste: medido en el antecedente, no en este ensayo

El [recibo radial serial](../sensibilidad_recorte_radial_20261203/RECUPERACION.json) midió 1.682,38 s (28 min 02 s) para 24 ramas y 12,6 millones de pasos. Con sus promedios por configuración (89,81 s principal por rama de 600.000 pasos, 44,82 s con paso doble por rama de 300.000, 101,71 s caja amplia y 44,06 s malla gruesa), extrapolar sólo la parte de evolución a s=480 da:

- Cribado principal: 6 ramas nuevas (B sola y mezcla, cada una en dos donantes y vacío), **5,76 millones de pasos, ≈14 min 22 s** con un trabajador, condicionado a reutilizar A y sin onda con iguales insumos y parámetros.
- Comprobación completa mínima: 29 ramas nuevas, **24,96 millones de pasos, ≈50 min 44 s**. Se reutilizan A y sin onda en principal, paso doble y caja amplia; en la malla gruesa a paso común se añadirían los 3 casos A y los 2 controles sin onda que no coinciden en paso con el archivo. No incluye calibración/procesado de las trazas completas, réplicas limpias, ni una extensión de caja/cola, ni comparadores de sinergia a amplitudes parciales.
- Para este ensayo no existen tiempos de integración o verificación medidos: se hicieron **cero evoluciones**. Los tiempos anteriores no son una promesa de rendimiento.

**Decisión:** no seleccionar ni integrar una señal con un máximo común como sustituto de una ventaja atribuible. Se conserva el negativo de A sola y la mezcla queda indeterminada por falta de respuesta diferencial. No modificar los mínimos ni el estado de pausa.
