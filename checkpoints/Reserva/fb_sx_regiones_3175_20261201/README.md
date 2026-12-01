# Contacto interno · solapamiento radial FB–Sx en s = 31,75

> **Corrección posterior:** la prueba regional utilizó el presupuesto final de D/Q/β, no el preliminar que acota la emisión. La mejora regional se conserva como diagnóstico histórico, no como certificado. Se mantiene la cota por soporte de 1,020941169e-4. [Ver contraste y corrección](../sx_testigo_3175_20261201/README.md).

Se reproduce byte por byte el solapamiento anterior y sus 254 filas en dos clones limpios. El tramo causal acreditado sigue **31,625 de 40**. No se instala el método.

## Verificación

Se divide el soporte efectivo de Sx con cortes en r=3, 6 y 9. Los intervalos de centros activos son 0.0125–2.9875 (120 celdas); 3.0125–5.9875 (120 celdas); 6.0125–8.9875 (120 celdas); 9.0125–13.2125 (169 celdas). Los topes propios de Sx en cada región provienen de la Gram de su operador restringido a la región, con el mismo vector de pesos, métricas y presupuesto D/Q/beta de la fila. Los bloques de fase y amplitud se verifican con factorización, testigos independientes y guarda del residuo. Para FB se certifica por separado el dual positivo con objetivo regional. Se usan las mismas cotas celulares y, cuando se activan, las restricciones espaciales exteriores vigentes.

Para acotar el producto interno, se toma el mínimo del control anterior, la suma de los cuatro productos de topes regionales y una cota de Young con presupuestos globales de normas al cuadrado. En esta última, las cotas duales escalares aprovechan que no se pueden saturar a la vez los extremos de todos los bloques. No se descarta ningún término con el argumento de que los soportes sean disjuntos. Las normas globales de FB y Sx, el operador de propagación y los saltos quedan iguales.

| Últimas filas | Filas con mejora | Control de un soporte | Cota por regiones | Disjunción hipotética en las emisiones con certificado |
|---:|---:|---:|---:|---:|
| 16 | 16 | 1.026287988e-04 | 1.026065179e-04 | 1.021945557e-04 |
| 32 | 32 | 1.023506926e-04 | 1.023034543e-04 | 1.013271607e-04 |
| 64 | 64 | 1.021562645e-04 | 1.020821435e-04 | 1.004371163e-04 |
| 96 | 91 | 1.020941169e-04 | 1.020130617e-04 | 1.001890396e-04 |

El cálculo separado de disjunción representa un extremo favorable hipotético, no una cota certificada. Sobre la mejor variante ensayada, la sensibilidad de recortar uniformemente el mayorante global Sx en las mismas emisiones exige **4.298321%** adicional; tampoco es un ahorro certificado.

## Resultado conjunto congelado

Núcleo **1.020130617e-04** frente al límite 1e-4; banda media **7.965916659e-05** frente al mismo límite. Se conserva la entrada anterior para cada comparación. Las demás tres bandas y sus controles no cambian. No se modifica M2, W, tolerancias, Jacobiano físico, fuerza, corona, Θ, M3, main, selector ni radios. No se abre el piloto: sigue exigiendo cruce atribuible simultáneo de E y Q por r60 y entrega útil.

**Siguiente comprobación.** No repetir cortes radiales sin ventaja medida. Comparar el requisito residual de Sx con un límite directo de la contribución de caras que combine el Gram global con el presupuesto del componente FB. Usar el margen congelado de la banda media como control; no instalar nada por separado.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/fb_sx_regiones_3175_20261201/cribar.py`

SHA-256 del JSON: `bd01c3a25ed45ca5c6eaa68a4d458d87484dd1ebf69cdbd9d6987cc682953b0a`. Las partes gzip deben concatenarse en orden antes de descomprimir.
