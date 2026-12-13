# Reserva · qué aporta la historia real de vacío hasta 900

13 de diciembre de 2026 · Paso 3 de 6 · [Base científica](https://github.com/diegolezaval/Proyecto_Runas/tree/f0070751a6a2c3433bbdd1c7037df669797aafa4) · [Verificación para Dot](VERIFICAR.md) · [Recibo](RECIBO.json)

**La igualdad en vacío sigue indeterminada.** Se recuperaron los dos estados de 900 y la historia entre 600 y 900. Las 16 huellas concuerdan con el registro anterior. Con la nueva historia, el contraste estimado de centroides pasa de +1,49622×10⁻⁵ a **+6,69048×10⁻⁷**. El cambio principal viene de la interferencia en χ. La decisión exige que los tres contrastes, más sus incertidumbres completas, respeten los límites prerregistrados.

La pregunta física es si los dos pulsos ya traen una entrada diferente sin la Reserva. Una diferencia sin acotar podría confundirse después con una descarga. Por eso se sigue en vacío, sin abrir donantes.

## Qué se recuperó

Un solo trabajador reprodujo en serie los dos tramos de vacío abierto de 600 a 900. Cada tramo contiene 300 000 pasos. Se partió de las ocho partes de 600. Se conservaron las posiciones y velocidades sincronizadas de 700, 800 y 900 en el entorno de cálculo. [REPLICA.json](evidencia/REPLICA.json) coteja q y v en cuatro cortes por pulso con [las huellas archivadas](../separacion_ligado_real/correccion_fuerza/FUERZAS.json). Ningún paso del integrador excedió 900.

La lectura [anterior](../PAR_INFORME.md) acababa en 899,999. La identidad centrada de Verlet permite usar la velocidad sincronizada en 900 para cerrar el último trapecio sin evolucionar otra vez. Su efecto estimado en la diferencia de momento fue +2,300×10⁻¹⁶ E·τ y en la diferencia de centroides +6,80×10⁻¹⁶. La mayor desviación de la relectura frente al momento archivado a 899,999 fue inferior a 9×10⁻¹⁶ E·τ en las dos preparaciones y ambos radios numéricos. Son controles de reconstrucción. [Prefijo y unión](evidencia/PREFIJO.json)

## La cuenta que cambia

Se compara siempre la adelantada menos la original. La cola empieza en 900 en todos los escenarios. X representa la continuación libre desde 600 e Y la continuación libre desde la retoma de 900, con sus respectivas historias causales. El incremento F = Y − X conserva el efecto del tramo recuperado, incluidas las convenciones de frontera. Las dos cuentas principales excluyen la ventana alta B. En la tabla se usa la regla del trapecio sobre flujos y momento de las muestras, como en el lector.

| Aporte al contraste del primer momento de la cola | Malla fina, E·τ |
|---|---:|
| X consigo mismo | +5,076329521×10⁻⁶ |
| F consigo mismo | +5,903859158×10⁻⁶ |
| X con F | −4,856708733×10⁻⁶ |
| F con X | −5,878505795×10⁻⁶ |
| **Y consigo mismo, suma de las cuatro filas** | **+2,449741509×10⁻⁷** |

Las dos interferencias suman −1,073521453×10⁻⁵ E·τ. El cambio neto es −4,831355370×10⁻⁶ E·τ. En Y, χ aporta +2,449258033×10⁻⁷ y Φ +4,834761892×10⁻¹¹ E·τ. La descomposición es del modelo numérico. Separar solamente el valor y la pendiente de la fuerza en 600 dejaba fuera una parte material. Con la regla interpolada anterior, la cuenta con la historia recuperada da +2,445659415×10⁻⁷ frente a +9,788473960×10⁻⁷ E·τ con aquellos dos términos. Se **sustituye** aquella prueba en la estimación principal.

| Lectura acumulada, cada centroide con su energía | ΔE | ΔQ | Δcentroide |
|---|---:|---:|---:|
| Hasta 900 | +3,48723×10⁻¹⁰ | +1,06501×10⁻⁹ | −5,56948×10⁻⁸ |
| Hasta 900 y cola X | +3,46973×10⁻¹⁰ | +1,06503×10⁻⁹ | +1,49622×10⁻⁵ |
| **Hasta 900 y cola Y** | **+3,46572×10⁻¹⁰** | **+1,06503×10⁻⁹** | **+6,69048×10⁻⁷** |
| Tolerancias con incertidumbre incluida | 2×10⁻⁸ | 2×10⁻⁸ | 2×10⁻⁵ |

En el último escenario, si las energías fuesen exactas, un error conjunto de momentos inferior a 6,53419×10⁻⁶ E·τ bastaría para el criterio del centroide. El cálculo usa la menor energía individual. La [referencia compartida tras B](../balance_B_corregido_20261212/evidencia/BALANCE.json) permanece en 6,53662266×10⁻⁶ E·τ. No se distribuye ni se transforma ese número en una autorización de gasto. [Balance completo](evidencia/BALANCE.json)

## Qué aguanta las comprobaciones

* [Primera malla](evidencia/CUENTA_1.json) y [malla fina](evidencia/CUENTA_2.json) con 278 859 y 431 275 nodos. El contraste de M de Y cambia 7,14×10⁻¹⁵ E·τ. La diferencia de dos colas trasladadas 128 pasos frente a los trapecios directos difiere en menos de 6×10⁻¹⁸ E·τ en ese contraste.
* [Control de transposición](evidencia/TRANSPUESTA.json). Derivar la velocidad en vez del residuo mueve el contraste en unos 4,77×10⁻¹² E·τ, más que el cambio entre mallas. La variación de centroide es 1,42×10⁻¹¹. Incluir B y suavizar las dos puntas del espectro cambia el centroide en 2,10×10⁻¹⁶. Son sensibilidades, insuficientes para acreditar un radio físico.
* El [lector histórico](../../calibracion_ciega_lector_20261207/calibracion.py) toma trapecios de los productos ya formados. La [cola previa](../continuo_global_20261213/METODO.md) interpolaba los campos antes de multiplicar. El contraste de centroide cambia +2,50×10⁻⁸ al usar la regla del lector en X y +1,21×10⁻⁹ en Y. Se conservan ambos valores.
* En [la muestra de unión](evidencia/CONTRASTE.json), la mayor diferencia de flujo entre el continuo con B y el prefijo a 900 es inferior a 2,31×10⁻¹⁹ en las dos mallas y ambos canales. El prefijo conserva componentes que el continuo separa. Esta comparación puntual no acota su interferencia posterior.

## Intervalos de χ y borde persistente

Los intervalos siguientes son condicionales a los estados y proyecciones discretos, la raíz y los márgenes del Green abierto. Su [deducción](UMBRAL.md) es independiente del acuerdo entre las dos mallas.

| Partida aislada desde 900 | Intervalo de ΔM en E·τ, redondeado hacia fuera |
|---|---:|
| Cruce de −2d con la velocidad del perfil, y ≤ 1,28×10⁻¹⁹ | [4,07752×10⁻⁷, 4,08481×10⁻⁷] |
| Mismo cruce ampliado hasta y ≤ 3,2768×10⁻¹⁷ | [4,94709×10⁻⁷, 4,97598×10⁻⁷] |
| Autoaporte del perfil con los bordes de su primitiva | [−4,99529×10⁻¹³, −4,97460×10⁻¹³] |

La segunda fila contiene la primera. La restricción en distancia angular y afecta sólo a d. El otro factor recorre las dos hojas completas del perfil. La comprobación por cuadratura de la segunda fila da +4,96154×10⁻⁷ E·τ. Las cifras ya están representadas en la forma global. El resto del continuo puede compensarlas. [Saltos](evidencia/SALTO.json) · [Intervalos](evidencia/UMBRAL.json) · [Primitiva](evidencia/PRIMITIVA.json)

El [polo inferior del lector](evidencia/POLO.json) de χ persiste tras la retoma de 900. El coeficiente de su borde oscilatorio en el contraste, multiplicado por el tiempo centrado, tiene módulo entre 2,7478×10⁻³⁷ y 2,7503×10⁻³⁷ E. Aunque es diminuto, el factor temporal crece. En el cruce con la franja ampliada de d, la regularización de Abel da [−3,96400×10⁻⁷, −3,96170×10⁻⁷] E·τ. **Este último intervalo sólo vale para esa regularización.** No se carga en la línea 3, tampoco se utiliza para cancelar el cruce del continuo. Falta acreditar el tratamiento conjunto con los cortes físicos.

## Por qué la estabilidad de la fuerza importa más que otra subdivisión

La [prueba algebraica de fuerza](FUERZA.md) usa sólo q y v en 900. Se construye una referencia de soporte finito con el valor y la pendiente de la fuerza en ese instante. El efecto en el contraste de M de la cola, en la malla fina, es +7,35491×10⁻⁷ E·τ. Con ambos cruces, la suma de prueba da +9,80465×10⁻⁷ E·τ y el contraste acumulado de centroides sería +2,84493×10⁻⁶. Son valores de sensibilidad. No sustituyen la fuerza real posterior a 900. [Cálculo](evidencia/SENSIBILIDAD.json)

Con la regla interpolada usada en el informe anterior, la referencia de 600 y la nueva de 900 dan +9,788473960×10⁻⁷ y +9,788306960×10⁻⁷ E·τ. La diferencia es de 1,67×10⁻¹¹ E·τ. Para comprobar si el acuerdo se perdía en las retomas intermedias se calculó también el término principal del cruce de masa de χ en la franja ampliada. Se mantuvieron el reloj de la portadora, el inicio de la cola en 900 y los pulsos sin ajustes.

| Retoma | Término de masa en continuación libre, E·τ | Con valor y pendiente en la retoma, E·τ |
|---|---:|---:|
| 600 | +2,856342×10⁻⁶ | +6,770479145×10⁻⁷ |
| 700 | +2,555451×10⁻⁶ | +6,770479151×10⁻⁷ |
| 800 | +1,036998×10⁻⁶ | +6,770479153×10⁻⁷ |
| 900 | +4,961537×10⁻⁷ | +6,770479153×10⁻⁷ |

La amplitud entre los cuatro valores numéricos pasa de 2,36019×10⁻⁶ a 8,29×10⁻¹⁶ E·τ. Esa última cifra es la dispersión de cuatro evaluaciones con el mismo procedimiento. **No representa la precisión alcanzada.** Incluso el cambio entre la fórmula del centro estático y la cuadratura directa de esta partida libre en 900 es mayor. Los cuatro cortes permiten elegir qué resto estudiar sin atribuir una tendencia al tiempo infinito. [Cuatro cortes](evidencia/CORTES.json)

## Decisión y continuidad

Se cerró la recuperación de la historia física y se midió su efecto en la cuenta numérica. Para decidir todavía hace falta encerrar la fuerza posterior una vez separada la referencia, sus cruces, el resto del continuo y su error numérico, la contribución inducida en B, los modos y el error físico del lector. El primer cálculo previsto es acotar el residuo de fuerza en la diferencia de las dos caras conservando la fase, en vez de refinar aisladamente otra ventana de Φ.

**Cargo nuevo de la línea 3 igual a cero.** M2 permanece en pausa tras la reproducción autorizada. Donantes, piloto y automatización continúan en pausa. No se publicó material crudo.

[Método](METODO.md) · [Deducciones de χ](UMBRAL.md) · [Reproducción](REPRODUCCION.md) · [Relevo](RELEVO.md)
