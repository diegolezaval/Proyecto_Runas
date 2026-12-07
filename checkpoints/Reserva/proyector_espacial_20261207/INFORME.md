# Reserva · calibración ciega del proyector espacial FV

**Aprueba el auxiliar; el vacío físico sigue indeterminado.** El proyector separa los estados ligados que echaban a perder la calibración anterior. R1024 no registró el historial de fuerza proyectada que permitiría aplicarlo a los pulsos reales. No se extendieron ni releyeron esas trayectorias y no se abrieron las donantes.

## Normalización y control ciego

Se inicializaron los dos modos con los solapamientos FV de los **campos y velocidades totales** y se propagaron con la fuerza proyectada al paso nativo, incluida la rampa y las dos prolongaciones. La norma cuadrada del modo próximo al umbral en las 240 celdas es **4,68232445×10⁻¹⁰** del total; la del otro modo, 3,44431803×10⁻³. Los solapamientos de las respuestas forzadas obtenidos por la suma espacial incluidas las dos colas coinciden con la identidad FV de Green a un error relativo máximo de 3,66×10⁻¹⁰ en la fabricación. El productor usó fases nuevas. El lector no abrió el oráculo; restó el estado ligado de las dos celdas y aplicó el lector histórico sin sustraerle polos. [Método](METODO.md) · [Normas](MODOS.json) · [Control de fabricación](FABRICACION.json).

En el positivo, la fuerza exterior incluye una carga fuera del collar; el oráculo contabiliza tanto su entrada en Φ y χ como el cruce con la entrada directa. En τ240 la contribución propia de la fuerza fue +8,1840×10⁻⁹ E, +7,20531×10⁻⁹ Q y +7,44203×10⁻⁷ E·τ de momento. Se probaron las dos definiciones: Green exterior completo y parte continua tras sacar la componente ligada de la respuesta forzada. Ninguna se usó para ajustar el lector.

| Control y corte | Error firmado E | Error firmado Q | Error firmado de primer momento |
|---|---:|---:|---:|
| Nulo, τ231 | +1,02401×10⁻¹⁶ | +3,21134×10⁻¹⁷ | +7,25055×10⁻¹⁵ |
| Nulo, τ240 | +1,02401×10⁻¹⁶ | +3,21134×10⁻¹⁷ | +7,25055×10⁻¹⁵ |
| Positivo, τ231 | −1,52609×10⁻¹⁵ | −1,49808×10⁻¹⁵ | −2,52296×10⁻¹³ |
| Positivo, τ240 | −1,44587×10⁻¹⁵ | −1,41738×10⁻¹⁵ | −2,38159×10⁻¹³ |

La tabla usa el Green exterior completo; con la parte continua los sesgos absolutos del positivo son aún menores. Los cuatro casos quedan dentro de 3,275×10⁻⁹ E, 4,30×10⁻⁹ Q y 1,69×10⁻⁶ E·τ. Los cuatro flujos propios y seis cruces del balance cierran hasta 2,31×10⁻¹⁶ por muestra. Añadir datos a τ240 o perturbar fuerza y cara después del corte de τ231 no alteró los estados modales del prefijo bit a bit. La lectura de cara cambió menos de 5,86×10⁻¹⁸ en campo y el momento integrado menos de 4,82×10⁻¹⁹. Los cortes reservan la muestra de la velocidad centrada. [Contrastes completos](RESULTADO.json).

## Inventario físico R1024 y condición de continuación

El programa de adquisición registró **16 sondas nativas** de campos y velocidades y retomas completas q,v en cortes, no las fuerzas espaciales por paso. El [recibo de las trazas](../ceros_lector_causal_20261206/RECIBO.json) da las huellas del par y las dos retomas τ900. Las trayectorias nativas de ese recibo no aparecieron en el espacio de trabajo disponible para este control; los archivos más antiguos no son un sustituto. Incluso con los cuatro archivos exactos, sus sondas y estados no dan las seis proyecciones reales de fuerza efectiva por paso. La fuerza efectiva incluye el desajuste entre operador físico y auxiliar, además de la no linealidad y los términos en los extremos. No basta la proyección del mismo campo en las dos celdas ni sólo la fuerza del collar.

**Sí basta acumularlas mientras se reproducen bloques** para una representación de caja fijada, con el estado modal inicial y la historia causal previa. El formato mínimo serie para el par completo tiene 104.832.000 bytes en float64; no hace falta guardar una fuerza en cada celda. **Eso no basta para certificar la lectura sin pared.** Como diagnóstico de geometría, el tramo de las prolongaciones del auxiliar que solapa R1024 contiene sólo 7,99×10⁻⁸ de la norma cuadrada del modo somero y 36,81 % de la del otro. Esa fracción no es una cota del campo omitido ni de su proyección: el problema físico no tiene esas mismas prolongaciones en el origen y la pared. [Inventario y cálculo de solapamiento](INVENTARIO.json).

La siguiente decisión necesita una representación de los extremos que permita acotar, con fase, el forzamiento no lineal proyectado, el desajuste de operador y el cambio de pared; después, la cola de la parte propagante y su primer momento por pulso. No se dispone de esa cota para las trayectorias físicas. No se lanzó otra evolución M2 para obtener una proyección de caja que por sí sola no resolvería el problema. La comprobación de donantes τ240…540, incluida la perturbación heredada en τ300, queda tras esa puerta. Retención, descarga y piloto no abiertos. [Recibo](RECIBO.json).
