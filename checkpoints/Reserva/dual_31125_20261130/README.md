# Contacto interno · el recorte certificado cierra s = 31,125 a historia fija

Se reproducen las **249 filas** (248 aceptadas) con igual selector. Se compara el resto de realimentación con un dual generado por HiGHS y verificado algebraicamente, sin cambiar sus cinco restricciones de volumen ni las cotas celulares. Para Sx se usa el mismo resolvente del peso 0,25/0,25 con cuatro particiones del soporte: r = 6, 8, 10 (control) y 12. Se conserva el mínimo con la cota anterior. No se usa el objetivo primal del optimizador como garantía.

| Últimas subventanas | Resto: recorte ponderado / cota nuclear | Sx: recorte ponderado / cota nuclear | Ambos: recorte ponderado / cota nuclear |
| ---: | --- | --- | --- |
| 8 | 93,923 % / 9,647136852e-05 | 0,000 % / 1,011350582e-04 | 63,199 % / 9,647136852e-05 |
| 16 | 93,628 % / 9,118491631e-05 | 0,000 % / 1,011350582e-04 | 58,655 % / 9,118491631e-05 |
| 32 | 92,855 % / 8,656569554e-05 | 0,000 % / 1,011350582e-04 | 51,594 % / 8,656569554e-05 |

La cota inicial era 1,011350582e-04. El mejor certificado conjunto de 32 subventanas da **8,656569554e-05** frente a 1,000000000e-04. Pasan las cinco bandas a igual entrada y radios. No se instala ningún cambio. El tramo causal acreditado sigue en **31 de 40**.

El recorte ponderado de la tabla es su efecto sobre la energía local de caras al final de la ventana, no un descuento uniforme sobre cada emisión ni una medida de energía entregada. La comparación congela fuerzas no lineales, carga, otras cuatro bandas, radios y entrada. Usa los saltos reales, las dos ramas de trabajo y los tres controles de fase de la última auditoría. El archivo incluye multiplicadores, guardas del dual, proyecciones, recortes y cinco márgenes.

**Siguiente comprobación del mismo contacto:** integrar sólo el dual verificado del resto en el transporte de caras desde j=241 (ventana mínima de ocho con margen observado); preservar las 241 filas previas exactas. Dejar Sx intacto, recomputar las cotas desde el origen con el selector normal y comprobar el nuevo primer rechazo. No habilitar piloto sin cruce atribuible por r60 y entrega útil.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python cribar.py
cat resultado.json.gz.parte* | gzip -dc | cmp - resultado.json
```

Dos clones limpios produjeron exactamente el mismo resultado. [Recibo](RECUPERACION.json).
