# Contacto interno · s = 31,25 pasa en las cinco bandas a historia fija

Se reproducen exactamente las **250 filas** de la marcha, de las que 249 se aceptaron. El nuevo rechazo es doble: núcleo 1,018716148e-04 y [60,160) 1,058034105e-04, frente a 10⁻⁴. No se modifica la marcha publicada y sigue validado **31,125 de 40**.

| Banda que falla | Cota anterior | Cota con el ajuste | Ajuste |
| --- | ---: | ---: | --- |
| Núcleo (r = 0,0125) | 1,018716148e-04 | **9,876711644e-05** | Adelantar el dual del resto de caras de j = 241 a j = 237 |
| Intermedia [60,160) | 1,058034105e-04 | **9,938539099e-05** | Añadir al mínimo puntual E3² + 8·E2², con collar de 80 celdas |

Para el núcleo se usan los recortes de resto ya certificados para j < 241, donde las filas no han cambiado. Se mantuvieron sus emisiones posteriores, Sx, la carga Q y los demás presupuestos archivados. Se recalculó la contribución de caras a D y β en el orden de los saltos. Para la banda intermedia se reconstruye la envolvente anterior, incluido su máximo en r = 65,8625. Se mantienen las energías y volúmenes de la fila: el ajuste añade una forma no negativa, verifica la factorización FV y el margen, y toma el mínimo por celda antes de medir el máximo. Los resultados no indican un cambio de W ni del modelo físico.

La combinación deja las cinco bandas dentro de sus radios a la entrada archivada. El margen efectivo de las dos bandas ajustadas es 1,232883556e-06 y 3,895712102e-07; ninguna de las otras tres cambia en esta prueba. No se da por aceptado el paso en una marcha completa.

**Siguiente comprobación del mismo contacto:** marchar desde cero con el selector normal, adelantar el dual sólo a j = 237 y añadir la nueva forma media desde j = 249, conservando las 237 filas iniciales exactas. Recalcular cada candidato con las cotas que el selector elija, no heredar radios de la prueba congelada. No tocar las otras garantías ni habilitar piloto sin cruce atribuible por r60 y entrega útil.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python cribar.py
cat resultado.json.gz.parte* | gzip -dc | cmp - resultado.json
```

Dos clones limpios reprodujeron byte por byte la marcha original y este cribado. [Recibo](RECUPERACION.json).
