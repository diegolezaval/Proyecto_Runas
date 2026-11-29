# Protocolo: realimentación por bloques canónicos en el exterior

1. Recuperar la marcha de control y su recibo, con hashes. Mantener sus 229 filas, radios, ventana, término prescrito con signo, Jacobiano físico y pisos. Instrumentar el dual activo, incluidos los multiplicadores de las cinco normas y el residuo de objetivo que queda para el término de caja. Este residuo no prueba saturación primal.
2. Para el resto mixto usar los mismos radios integrados de Simpson en el segmento. Dividir la matriz de magnitudes en los dos componentes canónicos de Φ y el componente de χ. Usar la mayor norma espectral del bloque Φ, la norma del acoplamiento y la magnitud escalar χ.
3. Mantener el término temporal de referencia. Para el trilineal aplicado al mismo error, sean f y k las fracciones normadas de error Φ y χ, con f²+k²=1, y P e Y límites canónicos del ancho de referencia en los dos bloques. Al techo mixto se añade |g|(Yf+Pk+Bfk) en Φ y |g|(Pf+Bf²/2) en χ, con B el radio local del error. La estimación conserva el producto con el mismo error y no presume cancelar signos. Cotejar el máximo conjunto en 64 subintervalos de f² usando tangentes superiores de las dos funciones cóncavas y convexidad de la norma del par afín.
4. Intersectar esta cota con la ganancia y la caja anteriores. Recalcular dos duales con exactamente los mismos X de las evaluaciones penúltima y final, sin reemplazar las emisiones del control. Transportar las reducciones por núcleos y saltos archivados en ventanas de 1, 8, 32, 55 y 96 filas. Solo se propone el nuevo dual cuando existen cajas locales verificadas (las últimas 66 de control). Las demás filas del cribado de 96 quedan intactas.
5. Verificar la fórmula con campos fabricados y cuadratura independiente del Jacobiano medio aplicado al error. Exigir que dos clones limpios reproduzcan el resultado. No instalar una cota que no cierre el cribado. El cálculo no es un piloto: todavía se requiere cruce atribuible conjunto en r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) y entrega útil.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/resto_bloques_20261129/cribar_bloques.py
```

Si el cribado da una ventana que cierra, volver a marchar desde el origen y aplicar el mínimo nuevo al dual solo cuando haya un pase local disponible dentro de esa ventana. La hora inicial de la ventana y la primera fila modificable se distinguen: el historial solo permite las últimas 66 filas dentro de la ventana de 96. No tocar el Jacobiano físico.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/resto_bloques_20261129/marchar_bloques.py
```

Para recuperar los archivos sin ejecutar de nuevo:
```sh
cat resultado.json.gz.parte* | gzip -dc > resultado.json
cat marcha.json.gz.parte* | gzip -dc > marcha.json
sha256sum resultado.json marcha.json
```
