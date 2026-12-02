# Límite de estabilidad del refinamiento de χ preparado

**Decisión: cerrar el refinamiento por empalmes en s=0,04. No encadenar más tramos ni lanzar el piloto.** Se conserva lo acreditado para base y tangente semidiscretas en la traza fija. No se declara que el contacto sea físicamente imposible.

## Ventana y puerta de decisión

La primera ventana dinámica de referencia para medir una posible descarga de este contacto es **0 ≤ s ≤ 40**, conforme al [protocolo de contacto](../contacto_interno_20261126/PROTOCOLO.md) y al historial de la marcha causal. Es la primera ventana de evaluación, no una predicción de cuándo ocurriría la descarga. El mismo protocolo registra 80 y 240 como escalas adicionales de contraste cinemático. El arranque s≤4 es sólo una pantalla, y s≤0,04 es la única ventana acreditada para este refinamiento. No se usan esas pantallas para extrapolar.

Para una predicción conjunta se exigen en donante r60 E > 1,66414371e−6 y Q > 1,84762579e−6, descontados los errores y el trabajo auxiliar atribuible, además de entrega útil neta a la receptora con controles pasivos. Como cribado, el [prerregistro del mediador](../preparacion_chi_20261201/PROTOCOLO.md) exige error verificable por canal ≤10 % del mínimo: 1,66414371e−7 y 1,84762579e−7. Es un presupuesto, no una puerta nueva.

## Prueba realizada sin encadenar

Se conserva el signo de masas **y** laplaciano en el operador de vacío K = −L + diag(m²,m²,M²). En el producto FV ponderado por volumen, −L es simétrico y no negativo, por lo que la energía cuadrática del vacío se conserva. Una caja de 24 celdas reproduce esa identidad hasta el redondeo y coteja la solución espectral con una exponencial matricial independiente. Los tiempos 4 y 40 de ese control son del vacío manufacturado: no se evoluciona el contacto a esos tiempos.

Sobre las dos referencias cúbicas ya publicadas se mide la reacción restante D = H − diag(m²,m²,M²). Para error e y velocidad v, sea W² = ||K^(1/2)e||² + ||v||². Usando que K ≥ diag(m²,m²,M²), y por Cauchy–Schwarz, W′ ≤ c W + ||f||, donde c = ½||D K^(-1/2)|| y f es el forzante. Se mayoran D y c en el tubo existente, con norma local de Frobenius y redondeo ordinario. Para no confundir una cota superior amplia con el tamaño del operador, se ensayan también vectores gaussianos ponderados por volumen: un cociente ||D y|| / (2||K^(1/2)y||) da un testigo inferior de la tasa instantánea para esta norma. No es una medida de crecimiento real.

Resultados en los cuatro casos d=80, malla 0,5, hasta s=0,04:

- El vacío con signo no aporta crecimiento a esta norma. La cota superior global de tasa del acoplamiento restante alcanza **791,73** por unidad s; el testigo inferior instantáneo supera **637,65** en todos los casos y empalmes. Aplicar directamente la tasa uniforme superior en un tramo de 0,02 da un factor de hasta **7,53×10⁶**. La pérdida de utilidad está en el acoplamiento global y la estimación, no demuestra una inestabilidad física.
- Las tasas de diagnóstico en las capas de r60 y r40 son mucho menores, hasta 5,581 y 1,417. No son cotas de transporte desde los núcleos. No se dispone de un recinto localizado que controle ese transporte en la ventana de misión.
- El resultado anterior con masas con signo queda como control local: en r60, E 8,0593e−10 y Q 1,2684e−10 de error temporal base+tangente hasta 0,04. Aún no incorpora el error espacial al continuo ni propaga el resto finito tras el empalme. No es una predicción de salida de Reserva.

## Coste y cierre

Llegar a 40 con la longitud probada de 0,02 requeriría **2.000 tramos dependientes**, 1.000 veces el horizonte verificado. La prueba anterior de cuatro casos y dos tramos, con sus comprobaciones, tardó del orden de minutos; repetir trabajo comparable con un solo trabajador sería del orden de decenas de horas por réplica. Es una estimación de orden de magnitud del método actual, no un presupuesto de una marcha optimizada. Más cómputo no resuelve la falta de control del error acumulado.

No hay una ruta defendible desde este refinamiento hasta s=40. Se detienen los empalmes, sin tocar M2 ni alterar los umbrales. Sólo tendría sentido retomar con una hipótesis o método sustancialmente distinto y un presupuesto de propagación localizado, espacial y de preparación finita; no se abre otro frente aquí. El piloto queda en espera.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/limite_estabilidad_chi_20261202/verificar.py
```

Dos clones limpios reprodujeron los datos. El SHA-256 se guarda en el recibo.
