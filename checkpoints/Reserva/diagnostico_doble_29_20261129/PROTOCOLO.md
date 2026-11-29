# Protocolo: reconciliación de los dos límites en s=29

1. Recuperar ambos JSON del presupuesto de energía localizado desde su recibo. Verificar sus hashes y repetir la marcha causal con idénticos radios, entrada y límites. El observador del núcleo, el comparador de cinco bandas y el observador del peso localizado no cambian ningún retorno usado en la marcha.
2. Registrar las emisiones de E1, E4 y E6. Separar fuerza prescrita, realimentación, desplazamiento positivo Sx y defectos de posición y velocidad. Reproducir el producto de saltos firmados y los núcleos de cada energía. Comprobar igualdad de los presupuestos dentro del error de aritmética, de la entrada y del resultado completo.
3. En núcleo r<10 verificar D, Q y fase, además del coste de caras. Reproducir el máximo mediante la combinación en cuadratura; al variar la historia de un insumo, conservar los reinicios y ramas de fase registrados.
4. Para r≥160, reproducir el mínimo puntual de la forma original y de E4²+E6²; calcular el máximo sobre toda la banda en cada contraste. Medir por separado el recorte de E4, E6 o E de la banda vecina a los demás presupuestos fijos.
5. Tomar ventanas de 8, 32, 55, 96 y todas las emisiones. Para cada fuente probar recortes proporcionales con la misma fracción en los tres presupuestos afectados. Conservar saltos y demás emisiones. Reportar el menor recorte hipotético que pasa ambos máximos; si ni retirar toda esa fuente basta, dejarlo explícito. Este contraste no mide un recorte disponible ni autoriza una marcha o un piloto.
6. Repetir en otro clon limpio y comparar el JSON byte por byte. No cambiar M2, ventana, radios, corona ni mínimos de transferencia conjunta por r60 (E≥1,66414371e−6, Q≥1,84762579e−6 y entrega útil).

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/diagnostico_doble_29_20261129/auditar_doble.py
```

Para recuperar el JSON sin repetir la marcha:
```sh
cat resultado.json.gz.parte* | gzip -dc > resultado.json
sha256sum resultado.json
```
