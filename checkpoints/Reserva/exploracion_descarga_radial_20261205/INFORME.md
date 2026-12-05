# Exploración radial de una señal común para la descarga

[Prerregistro](PRERREGISTRO.md) · [Resultado numérico](RESULTADO.json) · [Recibo](RECIBO.json) · [Control de fuente χ publicado](../mision_extraccion_radial_20261124/README.md)

## Qué se comparó

La cargada 0,010 y la gemela histórica arrancaron de sus estados archivados de τ300 en R512, con h=0,025 y dt=0,001. Se cotejaron los seis inventarios iniciales con las ramas sin onda R512 de la misión del paquete negativo a los mismos parámetros; el control histórico de disparo χ de R384 se recalculó desde cuatro series verificadas, no se usó para ajustar la familia. Su salida propia a r60, una vez restado el trabajo, es −6,48886×10⁻⁶ E y −7,20508×10⁻⁶ Q para la cargada, y −6,48933×10⁻⁶ E y −7,20578×10⁻⁶ Q para la gemela. Ventaja histórica +4,7043×10⁻¹⁰ E y +7,0489×10⁻¹⁰ Q.

Se aplicó la misma fuente real de χ a ambas donantes: envolvente sen², radio de soporte 6 y dos direcciones temporales fijas (portadora 2,3 durante 8, y 0,4 durante 32). La banda superior del fondo estacionario alrededor de 1,3 es cinemáticamente abierta para la segunda; la dirección exploratoria no presupone cuánto radiará ni qué parte provendrá del núcleo. Se midieron los dos signos de cuatro direcciones a radio 0,25 en el espacio de coeficientes. Cada serie conserva 241 observaciones de inventario y flujo, y sondas sincronizadas de campos y velocidades en las celdas contiguas a r40 y r60. Los flujos acumulan al paso nativo desde s=0 y se comparan en la misma media trapezoidal s=200…240 y sus mitades.

En cada donante se calcula Y como flujo con fuente menos su propia rama sin fuente, y en energía se descuenta su W efectivo. La fuente neutra no aporta Q directamente. Se registró el trabajo firmado, la suma positiva por paso y la suma positiva por celda como control distinto. No se usa el presupuesto de la gemela para corregir a la cargada. La diferencia de los dos Y es D. Para esa diferencia, D40−D60 debe coincidir con el cambio diferencial de inventario de la corona, descontando el trabajo sólo una vez.

## Respuestas pequeñas y selección

Las pendientes centrales en r60 (por unidad de coeficiente, E/Q) de la dirección lenta son +6,561×10⁻⁸ / +6,376×10⁻⁸ en la cargada y −4,454×10⁻⁹ / −4,945×10⁻⁹ en la gemela. La respuesta cuadrática propia de esa dirección es prácticamente común: coeficientes ≈+1,9603×10⁻⁵ E y +2,1787×10⁻⁵ Q en cada una. En la dirección histórica los coeficientes cuadrados son negativos en ambas: ≈−6,4890×10⁻⁶ E y −7,2058×10⁻⁶ Q. El máximo error al dejar fuera los dos signos de una dirección en el diferencial de r60 fue 3,44×10⁻¹⁶ E / 3,22×10⁻¹⁶ Q en estos datos; mide consistencia interna del ajuste, no precisión de la evolución ni error uniforme del modelo.

En los 31.417 puntos prefijados del disco de coeficientes, el máximo del criterio conjunto eligió **x=(0, 0,5)**. Equivale a Jχ=0,0017956098138038493 cos⁴(πr/12) sen²(πs/32) sen(0,4s) para r<6 y 0<s<32; fuera, cero. No se reajustó ni se probó otra mezcla a amplitud finita. Se pronosticaba a r60 una salida atribuible de 4,93344×10⁻⁶ E y 5,47868×10⁻⁶ Q para la cargada, pero una ventaja de sólo 3,50635×10⁻⁸ E y 3,43836×10⁻⁸ Q. El criterio quedó en 1,86 % del mínimo conjunto por su canal limitante. Es un máximo de la cuadrícula y del modelo local, no una cota matemática para otras amplitudes, fases o fuentes.

## Único contraste a amplitud finita

Ventana común s=200…240, tiempos enteros; todas las magnitudes son M2. El trabajo directo de χ no transporta Q.

| Observable, con control propio y trabajo descontados | Energía | Carga |
|---|---:|---:|
| Salida cargada r60 | +4,93349427×10⁻⁶ | +5,47873764×10⁻⁶ |
| Salida gemela r60 | +4,89843076×10⁻⁶ | +5,44435401×10⁻⁶ |
| Ventaja r60 | +3,50635114×10⁻⁸ | +3,43836292×10⁻⁸ |
| Ventaja r40 | +1,97674685×10⁻⁹ | +1,68394559×10⁻⁹ |
| Cambio diferencial de inventario en la corona | −3,30867181×10⁻⁸ | −3,26997622×10⁻⁸ |
| Trabajo firmado (cargada / gemela) | +2,20225598×10⁻⁶ / +2,20244312×10⁻⁶ | 0 |
| Trabajo positivo por paso (cargada / gemela) | 2,24779684×10⁻⁶ / 2,24786797×10⁻⁶ | 0 |

El desacuerdo medido frente a la predicción en salida propia r60 fue 5,22×10⁻¹¹ E y 5,94×10⁻¹¹ Q; para la ventaja fue inferior a 8×10⁻¹⁷ en ambos canales en esta discretización. La salida propia va acompañada de pérdida de núcleo en **ambas** donantes: Y40 es +4,91084×10⁻⁶ E / +5,45605×10⁻⁶ Q en la cargada y +4,90886×10⁻⁶ E / +5,45436×10⁻⁶ Q en la gemela. No ocurre lo mismo con la ventaja: el 94,4 % de E y el 95,1 % de Q del diferencial exterior se contabilizan por la caída diferencial de inventario en la corona. El residuo de ese balance diferencial es ≤2,63×10⁻¹². En r40 la ventaja no supera 3U observado ni en E ni en Q.

Para el D exterior, U observado es 8,21×10⁻⁹ E y 8,04×10⁻⁹ Q, dominado por la separación entre mitades. Aun sumando 3U observado, D alcanza 5,97×10⁻⁸ E / 5,85×10⁻⁸ Q, sólo alrededor del 3,6 % / 3,2 % de los mínimos. No se confunde este intervalo de sensibilidad a malla y paso fijos con una cota verificada de propagación. Faltan los controles independientes de paso, malla, caja y señal más allá de la ventana, y no se conoce lo que lograría una familia distinta. El cribado preregistrado no habilitó el control temporal adicional ni el piloto.

**Cierre.** La fuente lenta cambia el signo de la extracción propia respecto del disparo antiguo, pero lo hace de manera similar en las dos donantes. Esta familia y este presupuesto no producen una candidata para ventaja nuclear en ambos canales. No se reabren r≈18, el par 0,010/0,005, captura ni recarga. El piloto y la automatización siguen en pausa.

## Reproducción y coste

Se ejecutaron 18 ramas en serie: 16 diagnósticas más el único contraste finito de dos ramas, 4.320.000 pasos en total. Adquisición: 770,56 s (12 min 51 s, incluida escritura de series y sondas). Los dos JSON se reprodujeron byte a byte desde una copia limpia de la raíz de insumos; relectura 0,38 s, sin repetir evolución. El recibo incluye SHA-256 de estados, controles archivados, código, series y sondas. Las trazas crudas quedan en local.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python medir.py RAIZ_REPO DATOS_NUEVOS diagnostico
bash fases.sh RAIZ_REPO DATOS_NUEVOS
OPENBLAS_NUM_THREADS=1 python analizar.py RAIZ_REPO DATOS_NUEVOS LECTURA_NUEVA
```
