# Protocolo: presupuesto causal de E1 y proyecciones de Sx

1. Recuperar ventana, fuerza prescrita con signo y marcha adaptativa de la base 5117af8. Verificar SHA-256 del JSON reconstruido. Repetir sin instalar ningún cambio en el comparador; exigir identidad de la marcha publicada, incluido el rechazo en s=27,25, la entrada y los cinco radios.
2. Desglosar E1 de cada fila como suma de las cinco emisiones bajo su núcleo causal y los saltos posteriores exactos. Reconciliar D, Q y fase con sus ramas y reinicios. Medir objetivos de recorte en ventanas de 1, 8, 16, 32, 55 y toda la historia, fijando la realimentación, referencias y radios de control al estimar el efecto de cambiar Sx. El recorte hasta el límite de 1e−4 es sensibilidad, no nueva certificación.
3. Cribar una cota distinta de las cajas. Para la emisión hacia E1 y tanto los dos soportes de S por separado como su unión, aplicar a coordenadas canónicas el operador firmado T=m₁S/W. Los residuos de amplitud y fase están controlados conjuntamente por D en las formas C=A+4ω²vvᵀ y P restringida a u⊥. Un primer mayorante usa el máximo de las dos ganancias inducidas y suma la restauración en cuadratura. El segundo conserva el reparto del presupuesto: si d_a²+d_b²≤D², la norma cuadrada no supera (a·d_a+c_a)²+(b·d_b+c_b)², donde c_a=‖Tκ‖Q y c_b=‖Tu‖β. Para μ>max(a²,b²), completar cuadrados da μD²+μc_a²/(μ−a²)+μc_b²/(μ−b²). Se toma el mínimo de 121 multiplicadores válidos, del mayorante triangular y de las dos divisiones de soporte. Se añade un término explícito para las entradas mixtas no nulas del operador de máquina. Aplicar el mínimo contra el techo previo, sin reemplazar el comparador.
4. Para la ganancia residual, resolver sistemas bordeados independientes y formar la matriz de Gram de salida. Acotar el error de inversa por los residuos de Frobenius, el piso coercivo publicado y la norma de Frobenius de T. Comprobar un mayorante del autovalor por Cholesky y registrar su residuo y margen. Los factores de margen siguen el cálculo de punto flotante del comparador, no un cálculo exacto por intervalos.
5. Propagar la diferencia de emisiones sin cancelaciones entre tiempos, solo por el núcleo y los saltos guardados. Si no cierra ni usando las últimas 32, 55 o todas las emisiones disponibles, no se justifica una marcha adaptativa con este mayorante. Si cierra, instalar la cota como mínimo solo en la emisión hacia E1 y marchar de nuevo desde el origen. Los otros cuatro canales de emisión Sx quedan intactos; las cotas posteriores se recalculan. La marcha acotada no autoriza el piloto.
6. Repetir desde otro clon limpio, comparar byte por byte; no cambiar M2, Jacobiano físico, corona, preparación ni mínimos de misión. El piloto exige cruce atribuible conjunto por r60 de E≥1,66414371e−6 y Q≥1,84762579e−6, con entrega útil a la receptora.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python checkpoints/Reserva/presupuesto_sx_20261129/auditar_sx.py
# Solo si el cribado congelado cierra:
python checkpoints/Reserva/presupuesto_sx_20261129/marchar_proyeccion.py
```

Controles de orden canónico y signos, con campos fabricados en las mismas matrices:
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/presupuesto_sx_20261129/verificar_proyeccion.py
```

Para recuperar los dos resultados sin repetir el cálculo:
```sh
cd checkpoints/Reserva/presupuesto_sx_20261129
cat resultado.json.gz.parte* | gzip -dc > resultado.json
cat marcha.json.gz.parte* | gzip -dc > marcha.json
sha256sum resultado.json marcha.json
```
