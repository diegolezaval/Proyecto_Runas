# Ambos mayorantes integrados activos desde el inicio

La cota de error puntual de la donante cargada se acredita hasta **s=24 de 40**, frente a s=23,25 con activación tardía. El primer rechazo, **s=24,125**, se limita a **60≤r<160**. Es una garantía del error numérico, no una medición de transferencia. El piloto sigue en espera.

| s | Cota 60–160 del control tardío | Cota 60–160 desde el inicio | Cota ≥160 desde el inicio |
|---|---:|---:|---:|
| 23,25 | 9,89001e−5 | 5,02597e−5 | 0,505572e−4 |
| 23,375 | 1,095498e−4 | 5,51947e−5 | 0,548282e−4 |
| 24 | sin fila | 9,18128e−5 | 8,40903e−5 |
| 24,125 | sin fila | 1,019473e−4 | 9,21400e−5 |

Se reprodujo la marcha tardía y su última contabilidad exactas. La nueva marcha aplica las mismas cotas integradas (techo celular y resto por bandas) a partir del primer intervalo, desde historial nulo. Se recalcularon todas las filas, sus cinco radios, los saltos de métrica y los presupuestos X y E. No se ajustaron a posteriori las emisiones viejas. Se conservan la ventana de M2, el selector, el Jacobiano físico y los cortes de corona. Dos clones limpios reprodujeron el resultado byte por byte.

## Qué queda por comprobar

En el primer rechazo la rama global cobra a 60–160 el coeficiente 0,32907101 del núcleo r<10. El cribado del umbral ponderado, **a los mismos X y radios**, baja su cota de emisión de 0,008516847 a 0,005740077 (32,60 %). No es una garantía para el paso completo. La siguiente prueba del mismo contacto es introducir ese mínimo en las iteraciones de realimentación, preservar el inicializador por inversa positiva, y cotejar a igual entrada y radios. Verificar los extremos (máscara y global), multiplicadores iguales y pesos nulos. Recalcular la marcha solo tras justificar el alcance de la mejora, sin cambiar la puerta de cruce atribuible conjunto por r60 ni la entrega útil.

[Protocolo](PROTOCOLO.md) · [Resumen y última fila](resumen.json) · [Serie completa comprimida](resultado.json.gz) · [Recibo](RECUPERACION.json)

Reproducción: `OPENBLAS_NUM_THREADS=1 python3 desde_cero.py`. El código genera `resultado.json`; la versión publicada usa `gzip -n -9`.
