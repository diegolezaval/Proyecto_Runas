# Realimentación conjunta con separación trilineal

**La cota de las cinco bandas se acredita hasta s=24,875 de 40**, frente a s=24,25. El primer intervalo no acreditado es s=25,0: falla sólo el núcleo r<10; las dos bandas exteriores ya no limitan en esa fila.

## Contraste congelado

Se reprodujeron las 195 filas de referencia, con los mismos radios y el mismo contacto. Se examinaron las 32 emisiones entre s=20,5 y 24,375. Aplicar en cada celda las cinco normas a la vez, sin separar el trilineal (A), mejora la banda intermedia, pero deja la exterior por encima de 1e−4. La variante B añade la separación matricial del trilineal y supera el cribado en ambas bandas. El ahorro exterior E de B en este diagnóstico es 0,01911326; el de A es 0,00009394.

| Historia congelada en s=24,375 | 60–160 | ≥160 | ¿Cierra? |
|---|---:|---:|:---:|
| Referencia | 9,650173e−5 | 1,067589e−4 | No |
| A · cinco normas y techo original | 8,662143e−5 | 1,062689e−4 | No |
| B · mismo dual y resto trilineal separado | 5,600495e−5 | 7,064014e−5 | Sí |

Las cifras de cribado son un diagnóstico sobre una historia congelada, no una nueva frontera. A y B comparan el valor de separar el trilineal **dentro** del techo conjunto; no afirman que se necesite ese dual para capturar todo el beneficio.

## Método

Sea u la masa de error canónico al cuadrado en una celda, y W_j el cuadrado del peso de la norma X_j. El techo puntual L y la ganancia local G permiten usar y=min(u,(L/G)²). El cuadrado de la emisión en el canal i queda acotado por la suma de c·y, con c=W_i G². Se imponen simultáneamente las cinco restricciones W_j·y≤X_j² y el techo celular y≤C=(L/G)². Para cualquier λ_j≥0 basta escoger μ≥max(c−Σ_j λ_j W_j,0): la cota es Σ_j λ_j X_j²+μ·C. La búsqueda por coordenadas propone λ; no se presume que el mínimo encontrado sea óptimo. El código coloca el objetivo y los techos hacia arriba, los pesos y el producto del lado izquierdo hacia abajo, verifica todas las desigualdades y redondea hacia arriba el objetivo dual.

La variante B conserva la incertidumbre de referencia y el término mixto. En r≥60, separa el incremento puramente trilineal sobre la bola canónica: al integrar el segmento de error, la contribución de radio B es |g|B/√3; la de la referencia, no integrada como error, usa 2|g|‖W‖/√3. Para el resto se integra la matriz de radios de la fórmula sin g. Se toma el mínimo de la ganancia original y la separada; el techo local también puede usar la bola canónica ya implícita en el mismo radio de evaluación. No se modifica el Jacobiano que interviene en la traza física.

Los 100 problemas pequeños se contrastaron con un programa lineal independiente: ninguno de los mayorantes quedó por debajo de su óptimo dentro de la tolerancia del control. En los duales sintéticos, el margen relativo mínimo registrado por celda fue aproximadamente 2,00e−12. Se contrastó el resto matricial separado en 122.880 muestras fabricadas de celdas. Los controles no establecen que la búsqueda por coordenadas encuentre el dual óptimo.

## Marcha causal

Se seleccionó B según el protocolo. Se activó desde la fila que termina en s=20,5, sin modificar el prefijo de s=20,375 ni la inversa de inicio. Se recalcularon los radios y los presupuestos de cada fila. En s=24,375, la cota ≥160 es 6,304092e−5 (en la referencia superaba 10⁻⁴). En s=24,875, el núcleo queda en 9,908018e−5; en s=25,0 su cota es 1,075635e−4, mientras 60–160 y ≥160 quedan en 6,699469e−5 y 8,753205e−5. El intervalo rechazado no prueba que el error físico exceda el tubo. No se mide transferencia, no se amplía la corona y no se habilita el piloto.

**Siguiente prueba del mismo contacto.** Recuperar en s=25,0, a igual entrada y cinco radios, el radio de evaluación y la rama activa de la cota del núcleo. Separar la contribución de D, Q y fase a la cota puntual y las fuentes que acumulan D y fase en el tiempo. En esta fila el techo de caras vale 2,667949e−5 y el trabajo conjunto 2,853189e−5; son insumos de la desigualdad, no una atribución aditiva. Antes de cambiar la evolución, evaluar cuánto recorte demostrado exigirían las caras o la restitución de la fase. Preservar el nuevo cálculo exterior y el resto físico.

[Protocolo](PROTOCOLO.md) · [Resumen](resumen.json) · [Serie y diagnósticos](resultado.json.gz) · [Recibo](RECUPERACION.json)

Reproducción: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 conjunto.py`. Produce `resultado.json`; la copia publicada usa `gzip -n -9`.
