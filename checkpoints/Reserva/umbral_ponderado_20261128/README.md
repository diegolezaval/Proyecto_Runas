# Umbral ponderado en la realimentación

La cota de la donante cargada se acredita hasta **s=24,25 de 40**, frente a 24. La prueba fija de **s=24,125** admite las cinco bandas con los mismos radios y la misma entrada. Con la mejora activa desde la primera fila, en **s=24,375** la banda **≥160** es la única que supera el límite. El piloto y el alcance de corona no cambian.

| Ensayo | s | 60–160 | ≥160 | Resultado |
|---|---:|---:|---:|---|
| Control | 24,125 | 1,019473e−4 | 9,21400e−5 | No acredita |
| Fila fija | 24,125 | 9,98219e−5 | 9,19235e−5 | Acredita |
| Marcha causal | 24,25 | 8,83501e−5 | 9,77449e−5 | Acredita |
| Marcha causal | 24,375 | 9,65018e−5 | 1,067589e−4 | No acredita |

Para cada peso, la parte uniforme se acota con el X ponderado de su propia observación y el exceso se acota por soportes disjuntos, con los cinco máximos de máscara. Se toman los extremos 0 y las cinco ρ al ser una función afín por tramos en t². Los extremos reproducen máscara y global. La implementación evita la resta de cuadrados casi iguales, aplica margen relativo superior y se contrastó con Decimal de 70 cifras en 256 casos de cinco bandas, con masas fabricadas, pesos nulos y multiplicadores iguales. La inversa positiva de inicio y los mínimos anteriores se conservan. El nuevo mínimo actúa solo en las cuatro iteraciones de cota.

En la fila fija, la emisión aplicada de 60–160 cambia de 0,008516847 a 0,005735195 (−32,66 %): suficiente con el historial anterior idéntico. La marcha causal no reutiliza ese ahorro, sino que recalcula X, E, radios y saltos por fila. Dos clones limpios reprodujeron todos los datos byte por byte.

**Siguiente paso del mismo contacto.** Desglosar X y E de la banda ≥160 a igual entrada y radios en s=24,375. Su conversión activa usa la forma mixta con α=0,25, λ=0, soporte interior de ocho unidades y máximo cerca de r=165,7125. La banda supera el tubo por un 6,76 %. Antes de densificar esta familia otra vez, comparar cuánto corresponde al presupuesto acumulado y cuánto a la evaluación puntual; en particular cotejar qué emisiones exteriores recientes dominan y cuánto margen deja la holgura de conversión. Conservar M2, Jacobiano físico, las cinco bandas, cortes de corona y la condición de cruce conjunto y entrega útil para el piloto. La cota numérica no mide transferencia.

[Protocolo](PROTOCOLO.md) · [Resumen](resumen.json) · [Serie íntegra comprimida](resultado.json.gz) · [Recibo](RECUPERACION.json)

Reproducción: `OPENBLAS_NUM_THREADS=1 python3 ponderado.py`. Produce `resultado.json`; la copia publicada usa `gzip -n -9`.
