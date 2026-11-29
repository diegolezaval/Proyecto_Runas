# Protocolo: presupuesto de energía localizado en r≥160

1. Recuperar el recibo y las partes de la marcha por bloques. Reproducir sus 230 candidatos aceptados/finales, exigir misma entrada, mismos radios y resultado JSON, y recuperar la forma activa sin alterar los cinco presupuestos que certifican el control.
2. Predeclarar las mesetas [160,168], [160,176] y [160,184] con decaimiento exponencial del peso de energía de 0,25 o 0,50 a ambos lados, discretizadas en los centros existentes. No se agrega ninguna celda ni se recorta el dominio. Para cada peso, acotar las caras con la tasa de crecimiento discreta usada por las cinco normas. Propagar el mismo producto de saltos firmados y los dos defectos no negativos con el núcleo de la energía.
3. Medir la fuerza prescrita directamente con cada peso. Para el desplazamiento Sx, usar la proporción de pesos en el soporte exacto de S. Para el resto, construir el menor techo entre la proporción global contra el exterior, el techo en las cinco bandas y, cuando esté disponible, el dual celular sobre los mismos cinco X de control. El sexto presupuesto no reemplaza ninguna cota del control.
4. Convertir con formas positivas E4²+bE3²+aE6², para a∈{0,25;1;4;16} y b∈{0;0,25}, el mismo soporte de 320 celdas de extensión y el piso vigente exterior de 0,189. Acotar la inversa diagonal por LDL, margen positivo y un sistema disperso de contraste. Aplicar el mínimo punto a punto, en toda r≥160. No confundir el máximo anterior con el máximo de la envolvente nueva.
5. Repetir desde un segundo clon limpio y comparar bytes del resultado. No certificar un intervalo por un cálculo que no cierra en toda la banda. El piloto requiere todavía cruce atribuible conjunto en r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) y entrega útil.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/energia_localizada_20261129/cribar_local.py
```

Si la forma individual cierra, se elige la de menor máximo en toda la banda. La marcha comienza en el origen y transporta los insumos de la sexta energía durante todo el historial, pero solo la usa en la aceptación desde el rechazo de control en s=28,75. Debe reproducir las filas de control anteriores sin cambios. La nueva cota en cada candidato usa únicamente las emisiones previas aceptadas y la presente, con los saltos correspondientes; no toma prestada ninguna emisión futura.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/energia_localizada_20261129/marchar_local.py
```

Recuperar sin repetir:
```sh
cat resultado.json.gz.parte* | gzip -dc > resultado.json
cat marcha.json.gz.parte* | gzip -dc > marcha.json
sha256sum resultado.json marcha.json
```
