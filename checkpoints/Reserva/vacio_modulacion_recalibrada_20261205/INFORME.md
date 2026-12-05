# Paso 3 · par base en vacío R576, hasta τ=800

**Indeterminado: el par base no acredita igualdad de presupuesto.** No se presentó el residuo de separación ni el refinamiento de postprocesado como certificación física del error. No se lanzó otra evolución. [Protocolo](PROTOCOLO.md) · [Resultado](RESULTADO.json.gz) · [Recibo](RECIBO.json).

## Entrada en r=60

Los pulsos fueron el original y el recalibrado congelado. Malla h=0,025, paso nativo 0,001, 1,6 millones de pasos en serie. El mismo flujo FV reconstruido de los seis canales en las dos celdas contiguas se aplica a la componente entrante, a la saliente y a su término cruzado. Signo positivo hacia dentro. «Retorno» identifica la componente saliente compatible con el regreso desde el centro, no demuestra que cada contribución saliente proceda del centro. El espectro subumbral y el residuo del ajuste se conservan como no asignados, no se transforman en entrada por recorte de signo.

| Medida hasta τ800 | Original | Recalibrado |
|---|---:|---:|
| Energía entrante | 0.3380170236 | 0.3380167666 |
| Carga entrante | 0.1055575141 | 0.1055575138 |
| Centroide energético | 63.20915582 | 63.20928934 |
| Retorno firmado E / Q | -0.3380170236 / -0.1055575141 | -0.3380163955 / -0.1055571503 |
| Interferencia E / Q | 2.201323363e-17 / 2.616880179e-18 | 2.42253429e-09 / 2.314220963e-09 |
| Neto no asignado E / Q | -9.551421627e-12 / -3.002506135e-12 | -3.628459983e-08 / -3.530131809e-08 |

La primera entrada, antes del retorno central, puede contrastarse directamente sobre el flujo firmado (τ105 original E/Q = 0.3380170246 / 0.1055575144). La estimación direccional emplea sondas en ambas caras de r60, abre solo bandas propagantes y usa la dispersión temporal de Verlet y recurrencia espacial FV. Se comparan aperturas, taper de 32/96 unidades, corte espectral, recurrencia plana y tres cierres causales tempranos. Las diferencias de E, Q y centroide, en ese orden, son **-2.570413545e-07 / -2.945735322e-10 / 0.0001335275629**. El margen diagnóstico conservador es **2.745279393e-06 / 2.540311961e-06 / 0.001825811151**. Incluye dispersión entre separaciones y un cargo por flujo y momento no reconstruidos en la cara. No es una validación de la asignación del flujo no lineal ni del error común de malla y paso.

| Entrada restante hasta τ800 | Original E / Q | Recalibrado E / Q |
|---|---:|---:|
| Después de τ105 | 3.136380045e-14 / 5.218048216e-14 | 1.638956796e-05 / 1.502898386e-05 |
| Después de τ240 | 0 / 0 | 7.187775946e-07 / 6.986800001e-07 |
| Después de τ300 | 0 / 0 | 1.788918626e-07 / 1.754555725e-07 |
| τ600…800 | 0 / 0 | 1.267029315e-09 / 1.259145496e-09 |

El tramo 600…800 cambia el centroide en 0 (original) y 2.30771964e-06 (recalibrado). Después de 800 no hay traza: el resultado no ofrece una cota para energía o carga entrante residual ni para su **primer momento**, más sensible a componentes lentas. La velocidad de grupo máxima de las bandas de vacío sitúa el primer retorno de pared típico más allá de 800 para el soporte inicial; esto no demuestra ausencia matemática de precursores numéricos.

## Coste y reproducción

Adquisición medida: **5.56 min**. El postprocesamiento desde copia limpia reprodujo los resultados byte a byte en 75.10 s, sin repetir evolución. Las trazas nativas y estados de corte quedan locales; están identificados por sus huellas en el recibo. La segunda variación, los refinamientos, las donantes, la receptora, el piloto y la automatización quedan en pausa.


[Resumen de entrada tardía y dispersión por ventana](RESUMEN.json). Los ceros impresos para el original son al redondeo del acumulado, no cotas exactas.

## Control que podría resolverlo (no ejecutado)

El estimador puntual de energía se desplaza −2,5704e−7 y el de llegada +1,3353e−4; cambiar sondas, cortes y ventanas apenas los mueve. El residuo no asignado no permite transformar esa estabilidad en una cota. Para resolver primero la ambigüedad dominante, medir el mismo par congelado en R576 hasta τ800 con una frontera interior transparente de dispersión discreta cerca de r50 que retire el retorno central, conservando y verificando la traza nativa en r60. Validar por separado que la reflexión artificial y la parte de la interacción entrada–retorno que se elimina quedan acotadas; cotejar el prefijo causal con estas trazas. Una frontera que no acredite ese comportamiento no resuelve el problema.

Para zanjar un desacuerdo del tamaño observado, bastaría un límite certificado por debajo de aproximadamente 2,37e−7 en energía o 1,14e−4 en centroide (diferencia puntual menos tolerancia). Para aprobar igualdad, en cambio, ninguna diferencia absoluta más incertidumbre podría superar las tolerancias registradas, incluida la carga. Coste orientativo del par de control a resolución base: unos 6–7 min de integración, calibración de frontera aparte. Si la incertidumbre de malla/paso quedara como limitante, el par con h y dt a la mitad costaría unos 22–23 min según el coste base. Si la cola no cerrase en τ800, haría falta una ventana mayor sin reflexión de pared o acotar por separado los modos lentos y su momento; no se supone que un único tramo pequeño certifique todo el futuro. Nada de esto está autorizado ni se ejecutó.
