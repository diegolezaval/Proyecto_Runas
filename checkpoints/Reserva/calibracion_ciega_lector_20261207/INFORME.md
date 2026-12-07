# Reserva · calibración ciega de la sustracción de polos

**El lector candidato no pasa.** Restar los residuos del núcleo causal reproduce el efecto conocido sobre el par puramente propagante, pero no separa un estado ligado de la entrada real en el control ciego. No se releyeron trayectorias físicas ni se abrieron las donantes. [Protocolo](PROTOCOLO.md) · [Método](METODO.md).

## 1. Par propagante de presupuesto conocido

Se usaron las portadoras 3,199972644 y 3,200282688 con semianchura 0,38, y en la segunda la lenta centrada en 1,0842675, semianchura 0,06, energía 1,6761298943×10⁻⁵ y centroide 22. Todos los perfiles espectrales son cos⁴ con valor cero en sus extremos. Se igualaron E=0,33801702457011273, Q=0,10555751444458243 y centroide=63,209155810178025 del prerregistro a ≤1,7×10⁻¹⁵ E, 1,20×10⁻¹¹ Q y 1,8×10⁻¹⁴ de centroide. El centroide se calculó en cada pulso con su energía.

| Pulso | Sesgo firmado E | Sesgo firmado Q | Sesgo de momento | Sesgo de centroide |
|---|---:|---:|---:|---:|
| Portadora sola | +2,28×10⁻¹⁵ | −5,83×10⁻¹⁶ | −9,94615×10⁻⁶ | −2,94250×10⁻⁵ |
| Portadora y lenta | +1,19×10⁻¹⁴ | −1,42×10⁻¹⁵ | −9,95423×10⁻⁶ | −2,94489×10⁻⁵ |

**Sesgo diferencial de centroide: −2,38976×10⁻⁸**, que reproduce −2,39×10⁻⁸. La envolvente redondeada de 2,40×10⁻⁸ vale para este par manufacturado (este reloj, bandas y fases); no es una cota del lector con retorno. El cambio individual de centroide ronda 2,94×10⁻⁵ incluso sin excitación ligada. [Números del par puro](PUROS.json).

## 2. Prueba ciega con retorno de 0,338 E y fases reservadas

Se procesa la historia visible desde τ=−524,288 y se puntúa τ=0…240. A tiene entrada propagante nula; B añade una entrada directa y la radiación de Φ y χ que llega hacia dentro desde una fuerza exterior. La contribución propia de esa fuerza es +8,184×10⁻⁹ E y +7,225×10⁻⁹ Q. Con el cruce coherente directo–forzado, el oráculo completo B da 1,27720×10⁻⁸ E, 1,15540×10⁻⁸ Q y 1,19539×10⁻⁶ de primer momento centrado. En ambos casos se reservó la descomposición para puntuar.

| Caso | Sesgo candidato E | Sesgo candidato Q | Sesgo candidato del primer momento |
|---|---:|---:|---:|
| A: entrada nula | +7,92820×10⁻⁷ | −1,80939×10⁻⁹ | +4,21102×10⁻⁵ |
| B: entrada conocida con fuerza exterior | +7,96865×10⁻⁷ | +2,47832×10⁻⁹ | +4,29032×10⁻⁵ |
| Contraste de sesgos B–A | +4,04541×10⁻⁹ | +4,28771×10⁻⁹ | +7,93077×10⁻⁷ |

El caso B da centroide 117,676275 en vez de 156,803793: sesgo −39,1275 unidades. Un caso de entrada nula no tiene centroide verdadero; restar ese caso no da una validación del centroide de B. Las diferencias B–A son del control emparejado y no una cota para otros campos/fases. No se defiende una cota del sesgo diferencial aplicable a las trazas físicas. El candidato y el lector histórico fallan el control nulo por energía y momento; la diferencia entre sus errores no salva el resultado.

El balance de los términos propios y todos los cruces del oráculo cierra hasta 3,47×10⁻¹⁶ de flujo por muestra. Cortar en τ231 o perturbar después de τ231 conserva el prefijo resoluble: cambio ≤2,33×10⁻¹⁶ en amplitud, y ≤2,83×10⁻¹⁷ E, 3,82×10⁻¹⁸ Q y 1,69×10⁻¹⁵ de momento integrado en el prefijo. Es un control numérico de causalidad, no un criterio de verdad del observable. [Prueba ciega](CIEGO.json).

La atribución posterior ejecutada tras puntuar identifica el fallo: al pasar **sólo** el estado ligado por el candidato salen +7,92821×10⁻⁷ E y +4,21102×10⁻⁵ de momento, frente a −1,11×10⁻¹² E para el retorno aislado. La sustracción de los residuos del núcleo no quita del dato un modo ligado ya excitado. [Atribución del caso nulo](AISLAR.json).

## Puerta y siguiente medición

No se habilita el releído a τ900: igualar el par propagante o conservar el corte causal no resuelve la clasificación de los estados ligados con fuerza. Un siguiente candidato debe proyectar el **estado espacial ligado y la excitación conocida**, no sólo restar residuos del filtro, y conservar la radiación entrante de la fuerza exterior. El control positivo debe empezar con historia total y sin entregar las fases conocidas al lector; el control nulo debe seguir devolviendo cero aunque la proyección cambie el flujo total en la cara. Cerca del umbral de masa una ventana temporal no discrimina por frecuencia: hace falta la forma espacial o una condición radiativa contrastada. Sólo un control así que pase justificaría volver a las trazas; también quedarían por acotar el resto propagante, la fuerza exterior y la pared.

Cero pasos nuevos M2. Sin control de donantes de τ240…540, sin retención ni descarga. Piloto y automatización en pausa. [Recibo](RECIBO.json).
