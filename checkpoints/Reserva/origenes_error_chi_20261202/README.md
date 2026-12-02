# Origen espacial del presupuesto de error de χ

Se ejecutó sólo la [prueba fijada antes del cálculo](PROTOCOLO.md). Se conservan los cuatro casos a separación 80, la malla 0,5, el empalme s=0,02 y el límite s=0,04. Las máscaras de núcleo donante, núcleo receptor (r≤12 de su propio centro) y resto particionan los residuos directos; no recortan la propagación por la malla ni la fuerza inducida al acoplar el error de base con la tangente.

Se usa el estimador de osciladores signados, por componentes, en ambos tramos. Para el acoplamiento inducido se usa la suma de cotas componentes del error de base en lugar de pasar primero a norma euclídea: esa suma domina dicha norma y hace aditiva la contribución al mayorante. No es una supresión del acoplamiento. Se conserva la cola positiva del cierre de cada panel. Todas las variantes usan esta misma regla, incluida la comparación directa sin máscaras.

En s=0,02 se transportan por separado los cuatro estados de error de cada origen, base y tangente, posición y velocidad. El empalme tiene su propio término contable para el salto numérico de posición/velocidad. La aceleración puede saltar sin impulso, porque se conservan posición y velocidad; su efecto queda en el residuo recalculado del segundo tramo y no se cuenta dos veces. Se archivan tanto el primer tramo como la separación de los términos heredados y los nuevos del segundo.

Para cada origen se acota la parte lineal de la traza más su producto autocuadrático. Se calculan asimismo todos los productos cuadráticos **ordenados** entre orígenes distintos, sin cancelaciones de fase. Por ejemplo, el flujo de energía incluye los cruces entre errores de velocidad tangente y de gradiente de base, y entre errores de velocidad de base y gradiente tangente. Se comparan la suma de todos estos términos y la cota directa sin máscaras, sobre la misma traza fija de 512 nodos. Los cuatro casos se conservan individualmente; para el contraste se suman sus errores con los pesos absolutos.

## Resultados hasta s = 0,04

Las parejas son **energía / carga**. Cada fila de origen incluye el término lineal y autocuadrático.

| Origen o control | Donante r60 | Receptora r40 |
|---|---:|---:|
| Núcleo donante | 8.8108493e-46 / 2.7027443e-50 | 8.0065108e-47 / 2.7457824e-54 |
| Núcleo receptor | 2.8108621e-39 / 3.1604100e-39 | 2.9906183e-40 / 2.5864926e-40 |
| Resto | 1.6261521e-13 / 3.2201727e-15 | 1.6392681e-16 / 2.2412403e-19 |
| Empalme | 0.0000000e+00 / 0.0000000e+00 | 0.0000000e+00 / 0.0000000e+00 |
| Términos cruzados | 1.2108446e-43 / 2.4475677e-46 | 5.4051376e-42 / 9.0212671e-47 |
| Conjunta | 1.6261521e-13 / 3.2201727e-15 | 1.6392681e-16 / 2.2412403e-19 |
| Sin máscaras | 1.6261521e-13 / 3.2201727e-15 | 1.6392681e-16 / 2.2412403e-19 |

La diferencia relativa máxima entre cota conjunta y control directo es 2.1483e-16. Los cruces están incluidos y alcanzan hasta 3.2973e-26 de la cota conjunta. Celdas por región: [902, 902, 284916]. El mayor salto de posición/velocidad de empalme fue 0.0000e+00; el mayor salto de aceleración fue 5.6891e-03.

**Dominio en el presupuesto calculado.** Donante r60: resto en E y resto en Q. Receptora r40: resto en E y resto en Q. Cocientes entre la mayor y la segunda cota: 5.7852430e+25 / 1.0189098e+24 en donante y 5.4813684e+23 / 8.6651718e+20 en receptora. La clasificación compara cotas de error, no atribuye el error real ni la transferencia física a esos orígenes. Los datos completos permiten revisar el origen heredado y el nuevo en cada caso. La comparación independiente con RK4 ya archivada para la misma referencia queda dentro de las nuevas cotas (fracción máxima 3.242521e-03); no certifica el continuo.

**Cierre.** No se dispone de envolvente verificable de fuentes y acoplamiento para s>0,04. Se detiene la prueba aquí y no se encadenan tramos adicionales. Este es un mayorante semidiscreto de base y tangente, evaluado sin redondeo dirigido, no una cota espacial al continuo ni del resto de preparación finita por tramos. El piloto sigue en espera de una predicción conjunta atribuible en r60 que supere el error, con entrega útil a la receptora y los mínimos de misión intactos.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/origenes_error_chi_20261202/medir.py
```

Dos clones limpios, uno después del otro, produjeron el mismo resultado. SHA-256 sin comprimir: `c450698af96e44864a45a6a7cdd2f2fe62b717808f00094850fc29e5df37b76b`. El archivo conserva todas las matrices ordenadas y el desglose del segundo tramo.
