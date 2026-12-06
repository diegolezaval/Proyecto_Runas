# Reserva · estudio del resto posterior a τ=900

**Dictamen: indeterminado.** La continuación lineal desde la retoma de τ600 explica prácticamente toda la lectura guardada hasta τ900, pero no certifica el resto del primer momento en el problema sin pared. No se abrió la comprobación sobre donantes.

## Control independiente de τ600 a τ900

[Protocolo congelado](PROTOCOLO.md) · [Desigualdad y método](METODO.md) · [Contrastes](CONTRASTE.json) · [Umbrales, fuentes y pared](UMBRALES.json).

A partir de las retomas en τ600 se continuó sólo el sistema lineal FV–Verlet, en R1024 y en serie. Se mantuvo todo el historial causal desde cada lanzamiento; no se inicializó un lector nuevo en τ600. La parte no explicada por esa continuación se midió restando las lecturas del archivo íntegro y de la continuación libre. Se conservaron los dos productos cruzados de energía y carga y la respuesta de χ. La verificación con otro contorno separa sensibilidad numérica del efecto físico.

| Control reservado | Contraste firmado observado (E / Q / M) | Envolvente retrospectiva conjunta (E / Q / M) |
|---|---:|---:|
| 600–700 | 2.7861e-13 / 2.7024e-13 / 1.6314e-10 | 2.8158e-13 / 4.4342e-11 / 1.6487e-10 |
| 700–800 | 1.3682e-13 / 1.3289e-13 / 9.2238e-11 | 1.4522e-13 / 2.4382e-11 / 9.8030e-11 |
| 800–900 | 3.3085e-14 / 3.1908e-14 / 2.5926e-11 | 3.5245e-14 / 5.1156e-12 / 2.7623e-11 |

Aquí M está centrado en 63,20915581. La envolvente de Cauchy–Schwarz cubre la norma L¹ observada en los **seis** contrastes pulso–intervalo. Para obtener esa cobertura se usan las normas del residuo **medido** en los bloques guardados. Las constantes del método no se ajustaron con los bloques, pero esa envolvente no es una cota prospectiva que salga de τ600 o de τ900 por sí sola. El residuo incluye fuentes interiores y exteriores y términos de empalme; su signo no permite asignarlo sólo a la fuerza exterior. En la adelantada, la interferencia firmada libre–residuo de energía quedó por debajo de 5,04×10⁻²¹ por bloque, por debajo de la sensibilidad del contraste entre contornos; no se toma como señal resuelta o como límite de interferencia futura.

La sustitución de datos posteriores a τ600 conserva el prefijo fuera del último paso de centrado hasta los errores numéricos mostrados en el JSON (≤8,22×10⁻¹⁵ en velocidades). La mayor diferencia entre contornos en el momento firmado por bloque fue 2,30×10⁻¹⁴, no una cota física.

## Presupuesto hasta τ900 y términos aún abiertos

Se usó una energía diferente en cada denominador:

| Pulso | E acumulada | Q acumulada | Centroide |
|---|---:|---:|---:|
| Original | 0.3380170245700836 | 0.1055575144446634 | 63.2091558097216 |
| Adelantada | 0.3380170249205876 | 0.1055575155102932 | 63.2091557540254 |

A τ900, adelantada − original: 3.5050e-10 / 1.0656e-09 / -5.5696e-08 (E/Q/centroide). Frente a las tolerancias 2×10⁻⁸, 2×10⁻⁸ y 2×10⁻⁵, después de reservar el error del prefijo quedan aproximadamente **1.6311e-08 / 1.4584e-08 / 1.4935e-05**. El margen restante de centroide equivale a ~5,04×10⁻⁶ de primer momento si se asigna íntegro al momento, antes de reservar otros términos. Para combinar restos no medidos se aplicará el cociente con el denominador de cada pulso, no un centroide calculado a partir del flujo diferencial.

- **Libre/umbral:** calculé las proyecciones regulares de los datos iniciales y su cota cerca del umbral (para κ≤1/1024). En la rama temporal positiva de Φ a τ900, los módulos al umbral de los momentos de estado son ~1,71×10⁻⁶ (original) y ~1,90×10⁻⁵ (adelantada), en la normalización regular FV. No son coeficientes orientados en la cara: la dispersión, la memoria causal y las fuentes pueden modificarlos. Falta certificar la parte que sobrevive a la división por la raíz del borde y su resto, incluidos otros bordes y la interferencia. Por eso no se ha demostrado la sumabilidad, ni se ha demostrado divergencia.
- **Fuerza no lineal exterior:** de τ600 a τ900, la norma radial L² instantánea de Sχ exterior pasó de ~9,44×10⁻⁴ a ~5,62×10⁻⁴ en ambos pulsos. La de SΦ a τ900 fue 9,40×10⁻¹² y 1,04×10⁻¹¹. Son datos de retoma, no envolventes temporales. Falta la proyección retarded a la cara de las fuerzas exteriores con una cota de su resto ponderado.
- **Pared:** en la adelantada a τ900 aún hay 7,65×10⁻¹³ de energía cuadrática en las celdas desde r1000, con 7,59×10⁻¹³ en la original. No se puede declarar un exterior vacío a partir de ello ni interpretar esa energía como el eco que cruzará r60. A igual estado interior en τ900, la causalidad exacta del stencil sólo excluye que un cambio posterior de condición en R1024 llegue a las dos sondas antes de τ938,559. No certifica la diferencia histórica entre estados ni el resto infinito. Hace falta una continuación radiativa comprobada con error de truncación (o una cota explícita del error de pared y su primer momento).

**Qué podría resolverlo.** Una proyección causal fase-resuelta en cada borde, con normalización y resto verificables, más una envolvente de Duhamel exterior y una condición radiativa que controle el error de pared. Si el certificado exige otra adquisición, debe producir fuerzas nativas exteriores proyectables y trazas de transmisión/reflexión de un exterior radiativo; un nuevo corte más lejano, por sí solo, no aporta una cota sumable. No se lanzó otra evolución M2.

**Parada.** No se abrió la cota sobre cargada/gemela de τ240 a τ540. Sigue pendiente propagar la traza fase-resuelta por los dos controles de cada donante, conservando el estado perturbado en τ300 y acotando el resto no lineal. Retención, predicción de descarga, receptora y piloto no se abren. La automatización recurrente sigue en pausa.

[Recibo de reproducción](RECIBO.json). Datos crudos y trazas de la continuación lineal se conservan localmente.
