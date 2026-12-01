# χ preparado: respuesta tangente congelada hasta s = 4

**Resultado.** Se ejecutó la prueba corta prerregistrada de la diferencia preparado menos sin preparar. Los flujos firmados del modelo congelado no se acercan a los umbrales de misión. La prueba no resuelve la entrega física: no incorpora la variación del operador ni un techo para el residuo de la referencia. No se inició un piloto y no cambia el tramo acreditado de **31,75 de 40** del contacto original.

## Flujo integrado del modelo congelado

Los números siguientes son el contraste de la malla de 0,5 y paso 0,0025: preparado menos sin preparar, semidiferencia de fases ±π/2 y cargada menos gemela. Los dos signos son salientes; un valor negativo en la receptora significa entrada en su esfera, no una prueba de entrega neta de la donante.

| Separación | E donante r60 | Q donante r60 | E receptora r40 | Q receptora r40 |
| ---: | ---: | ---: | ---: | ---: |
| 80 | -2.594978857e-14 | -3.685187422e-20 | 3.176910416e-21 | 2.458531195e-22 |
| 100 | 3.284627396e-24 | -4.575141490e-24 | 2.684577771e-23 | 2.023822091e-23 |
| 120 | 4.497835349e-28 | -6.239308796e-28 | -1.315143107e-19 | 2.395356856e-19 |

El máximo absoluto entre ambas esferas equivale a 1.559348e-08 del mínimo de E y 1.296451e-13 del mínimo de Q. Al cambiar el paso de 0,005 a 0,0025, las diferencias máximas en los flujos integrados son 2.173220e-17 (E) y 8.274466e-21 (Q). Al cambiar sólo la malla de 1,0 a 0,5, son 2.812430e-15 y 3.763263e-19. Son comparaciones de discretización, no cotas completas. Se usó el estado dt0005 para esta pantalla; no se repitió aquí la caja amplia ni la preparación dt001.

## Controles de signo, arranque y contabilidad

- Se integra la perturbación de Φ en dos componentes con el factor √2 y χ en una, de modo que el Hessiano es recíproco con los pesos de volumen finito. Se contrasta su identidad bilineal en cada caso. El integrador de Verlet se cotejó con una exponencial matricial independiente en una malla pequeña acoplada: errores 7.736745e-03 y 1.933579e-03 al dividir el paso por dos. La respuesta se anula para ambos controles aislados. Se incluyen controles de fase 0 en la separación 80.
- Los flujos tangentes se calculan directamente, antes de contrastar fases y donantes. Q y su primera derivada no cambian en el arranque. Se guarda la segunda derivada discreta y la fórmula continua con k₁=−(g+hχ)w; el término −h w² jQ de orden cuadrático se informa aparte, al igual que −ẇ∂ₙw de E. En d=80 las diferencias relativas máximas por caso son 1.116960e-01 entre las dos lecturas tangentes de Q″, 7.883334e-04 entre la lectura continua con corrección cuadrática y la cifra archivada, y 1.105242e-02 en E inicial con su corrección cuadrática. Estas diferencias incluyen interpolar el producto en vez de multiplicar después de interpolar; no se ajustó la trayectoria para forzar coincidencia.
- Las esferas se contabilizan en cuatro regiones disjuntas: sólo donante, intersección, sólo receptora y exterior. A d=80, la lente geométrica abarca 27 750,7351 unidades de volumen (10,3516 % de la receptora); a d=100 se tocan y a d=120 no se cruzan. El archivo registra las cuatro partes del inventario inicial y final; el volumen de intersección no es una fracción de energía o de carga. El flujo de superficie se mide por separado, y se conserva el residuo flujo–inventario sin forzar su cierre: los máximos absolutos del contraste fino son 1.501478e-05 (E) y 1.668022e-05 (Q). La referencia no evoluciona con el modelo congelado, por lo que estos residuos no son sólo error de cuadratura. En esta pantalla ambos superan sus respectivos mínimos de misión; los flujos pequeños no certifican una entrega pequeña. No se añadió ni se abonó el coste de preparar χ a la receptora.

**Siguiente comprobación.** Registrar y acotar la variación de los coeficientes y las fuentes de residuo de la referencia conjunta, separando el defecto de base del de linealización. Si no se puede acotar su efecto sobre las superficies y la receptora, conservar este resultado de pantalla y no ampliar la ventana ni abrir piloto por convergencia numérica. Se mantienen M2, Θ, r60, el saldo independiente de la receptora y los mínimos de misión.

## Recuperación

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/tangente_chi_preparado_20261201/probar.py
sha256sum checkpoints/Reserva/tangente_chi_preparado_20261201/resultado.json
gzip -dc checkpoints/Reserva/tangente_chi_preparado_20261201/resultado.json.gz | sha256sum
```

Dos clones limpios producen el mismo SHA-256: `caaa0a4c89ba49f3355951038ea0dbc596c8e6a805c9d109c7b18662536c6e48`. [Recibo](RECUPERACION.json).
