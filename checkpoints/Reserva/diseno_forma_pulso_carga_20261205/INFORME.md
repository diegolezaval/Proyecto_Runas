# Paso 3 · cambiar la forma del pulso de carga sin cambiar la lectura

[Prerregistro](PRERREGISTRO.md) · [Resultados estructurados](RESULTADO.json) · [Recibo de reproducción](RECIBO.json) · [Señal lenta y controles anteriores](../exploracion_descarga_radial_20261205/INFORME.md)

## Diseño y controles

Dos direcciones: un cambio par (peso hacia las alas del pulso) y uno impar (asimetría de la envolvente), multiplicando la envolvente original de Φ por 1+b₁x²+b₂x³, x=(r−R_c)/24. El jacobiano FV del control en vacío permite compensar los tres observables incidentes con log-amplitud, log-frecuencia y centro radial, sin usarlos para optimizar la descarga. Se mide el presupuesto firmado de entrada por r60 hasta τ105, antes de retorno del centro en vacío, y la llegada por el centroide de energía de esa entrada. La base lineal compensa E, Q y centroide simultáneamente; no mantiene por construcción el espectro completo ni la fase del paquete en todos los tiempos. Para la perturbación independiente se vuelve a medir cada observable a amplitud finita, no se presupone que la compensación tangente siga siendo exacta.

Se propagaron la base nominal y las dos direcciones de sensibilidad, con los seis campos/velocidades M2 acoplados, desde la carga inicial, pasando por τ240 y la espera hasta τ300. Se bifurca la misma preparación en la lectura lenta de χ encendida y su control apagado. La gemela histórica conserva sus propias dos ramas a h y dt iguales. El trabajo efectivo se resta de cada salida de energía sin transferir Q desde χ. La comparación usa la misma ventana s=200…240 de acumulados con signo, a los radios 40 y 60; el núcleo y la corona se contrastan por separado. Los crudos no se publican.

La referencia medida en vacío fue E=0,338017024570, Q=0,105557514445 y centroide τ=63,2091558102. Ambas columnas del jacobiano compensado anulan las tres primeras variaciones con residuo algebraico inferior a 2×10⁻¹⁸ en la matriz medida. Después de la espera, la derivada del saldo del núcleo respecto a b₁ (a b₂ fijo) es aproximadamente +7,251×10⁻⁶ E y +8,065×10⁻⁶ Q por unidad de b₁. La de b₂ es mucho menor a τ300. Cambiar la retención no permite inferir cuánto de ese saldo puede extraerse con la lectura fijada.

## Reproducción del 0,010 y efecto diferencial

El estado R512 de τ300 coincidió exactamente en los seis arreglos. También coincidieron exactamente, en las 241 observaciones de cada rama nominal, inventarios, flujos y trabajo de la lectura y de su control previo R512. El exceso nuclear retuvo el 96,90 % de E y el 97,41 % de Q tras la espera, descontando el fondo de la gemela.

| Ventaja sobre la gemela en la lectura lenta | Valor nominal | Derivada por b₁ | Derivada por b₂ | Superior afín individual en el rectángulo |
|---|---:|---:|---:|---:|
| E, r40 | +1,977×10⁻⁹ | −9,213×10⁻¹¹ | +3,969×10⁻¹¹ | 1,990×10⁻⁹ |
| Q, r40 | +1,684×10⁻⁹ | −8,759×10⁻¹¹ | +4,440×10⁻¹¹ | 1,697×10⁻⁹ |
| E, r60 | +3,506×10⁻⁸ | −8,270×10⁻¹⁰ | −8,206×10⁻¹¹ | 3,515×10⁻⁸ |
| Q, r60 | +3,438×10⁻⁸ | −8,159×10⁻¹⁰ | −7,529×10⁻¹¹ | 3,447×10⁻⁸ |

Cada superior es el nominal más 0,10 veces la suma de los módulos de las dos pendientes; permite optimizar cada componente por separado, no es un objetivo conjunto alcanzable por una sola forma, y no es una cota de M2 no lineal. Antes de restar el margen 3U ya queda en ≈0,120 % / 0,092 % de los mínimos en r40 y ≈2,11 % / 1,87 % en r60. La salida propia nominal de la cargada sí supera ambos mínimos en esta malla, pero la gemela responde casi igual. Se mantuvieron 1,66414371×10⁻⁶ E y 1,84762579×10⁻⁶ Q como mínimos de la ventaja **y** la salida propia, sin reescalar por retención.

## Verificación independiente y balance de origen

Se ejecutó el diagnóstico fijado (b₁,b₂)=(+0,02,−0,02), no un candidato elegido después de ver el resultado. Tras compensar en vacío, las diferencias frente al original fueron −2,17×10⁻¹³ E, −5,86×10⁻¹⁴ Q y −7,25×10⁻¹³ en el centroide. A τ300 se retuvo el 96,912 % y el 97,413 % del exceso de E y Q; los cambios absolutos τ280→300 fueron 0,475 % y 0,417 % del exceso en τ240. La tercera medición en vacío reprodujo exactamente el presupuesto y la llegada: en τ104,5…105 sólo quedaban −2,78×10⁻¹⁴ E y −1,24×10⁻¹⁴ Q de flujo firmado (signo entrante). La repetición de la espera diagnóstica desde el mismo τ240 a paso 0,001, con gemela a paso igual, también pasa los criterios originales (≥90 % y <5 % tardío). Al reproducir la referencia, la máxima diferencia con los flujos históricos cotejados durante carga/espera fue 3,81×10⁻¹⁴.

El diagnóstico deja **más** en el núcleo a τ300: aproximadamente +1,45×10⁻⁷ E y +1,61×10⁻⁷ Q respecto al 0,010 nominal. No mejora lo recuperado: la ventaja en r60 **baja** −1,49×10⁻¹¹ E y −1,48×10⁻¹¹ Q. Los residuos de la predicción tangente de ese cambio frente al diagnóstico son 1,37×10⁻¹⁴ E y 1,28×10⁻¹⁴ Q en r60, e inferiores a 2×10⁻¹⁵ en r40. Es una prueba local de una dirección, no una cota del resto en todo el rectángulo ni del error de propagación.

| Diagnóstico con presupuesto compensado | Energía | Carga |
|---|---:|---:|
| Salida propia cargada en r60, lectura menos apagada | +4,93348×10⁻⁶ | +5,47872×10⁻⁶ |
| Ventaja en r60, restada también la gemela | +3,50486×10⁻⁸ | +3,43688×10⁻⁸ |
| Ventaja en r40, verificada también por pérdida de inventario | +1,97411×10⁻⁹ | +1,68130×10⁻⁹ |
| Cambio de inventario diferencial de la corona | −3,30744×10⁻⁸ | −3,26876×10⁻⁸ |

El balance de la corona cierra a ≤2,35×10⁻¹². Más del **94 %** del diferencial en r60 se contabiliza por el vaciado diferencial de la corona, no por un diferencial que cruce r40. Ya antes de leer, el [inventario de retención publicado](../paso3_20261118/RETENCION.json) de la corona nominal respecto a la gemela era 5,435×10⁻⁶ E y 5,201×10⁻⁶ Q; es inventario, no un flujo atribuido. El trabajo firmado del diagnóstico fue 2,20226×10⁻⁶ E en la cargada, y el de la gemela fue 2,20244×10⁻⁶; ambos se restaron por separado. Los trabajos positivos por paso fueron ≈2,2478×10⁻⁶ cada uno. En r60, U observado para D fue 8,21×10⁻⁹ E y 8,04×10⁻⁹ Q, dominado por la separación entre mitades; no se hizo una certificación del error de malla o caja de la descarga diagnóstica. El contraste r40 sigue sin superar 3U observado en ambos canales. No se usa un cierre pequeño como cota del error físico.

**Cierre.** La familia probada modifica ligeramente la cantidad almacenada, pero no habilita una descarga selectiva del núcleo con esta lectura. No se eligió ni se ejecutó un candidato a amplitud finita de misión. Siguen sin acotarse formas más alejadas, una dependencia espacial o no lineal fuera de la familia, y su posible acoplamiento a otra lectura. Receptora, piloto, captura, recarga y automatización quedan en pausa.

## Reproducción

Se conserva el código y el resultado de sólo lectura. La relectura reprodujo el resultado byte a byte (0,50 s) desde una copia Git limpia sin repetir las evoluciones. El primer intento de adquisición no pudo registrar su replay de carga por un error de nombres en el lector de referencias; se conservó y reutilizó el jacobiano de vacío y se repitió sólo la trayectoria nominal no guardada. La incidencia y el tiempo se incluyeron en el límite de 30 min; el total contabilizado, incluido el control final de entrada, fue ≈1370 s (22 min 50 s).

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python medir.py RAIZ_REPO DATOS_FAMILIA_TEMPORAL ADQUISICION_NUEVA
OPENBLAS_NUM_THREADS=1 python analizar.py ADQUISICION LECTURA_NUEVA RAIZ_REPO
```
