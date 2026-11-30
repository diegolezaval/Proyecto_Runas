# Contacto interno · E6 pura y meseta extendida cierran s = 31 a historia fija

No se cambia la marcha validada. Esta prueba conserva las 248 filas archivadas, la entrada, los radios y el operador de la primera fila exterior rechazada. Reconstruye exactamente la envolvente exterior anterior (113 celdas por encima de 10⁻⁴) y el efecto de la meseta [206,250], caída 0,15 y coeficiente 16 (sólo quedan cuatro celdas cerca de r = 160).

De 62 combinaciones no negativas de energías ya acotadas, basta **E6 sola** para esas cuatro celdas. Se emplea el peso E6 ya publicado y el mismo collar FV de 320 celdas, sin volver a transportar E6 ni cambiar el piso. Con el mínimo puntual de las formas originales, E6 y la meseta extendida, no queda ninguna celda fuera del límite. La cota puntual exterior máxima es **7,471738698 × 10⁻⁵** en r = 197,2375; contando también la entrada, es **9,714873845 × 10⁻⁵**. Pasan las cinco bandas en la fila congelada. Sin la meseta extendida, E6 deja las 109 celdas lejanas por encima del límite.

## Certificación y recuperación

Para coeficientes no negativos `a_i`, la suma de formas FV con peso `Σ a_i w_i` está acotada por `Σ a_i E_i²`. El conversor publicado comprueba el margen de la factorización LDL, redondea hacia arriba y coteja cuatro diagonales con LU dispersa. El piso firmado .17 − 10⁻¹⁰ dentro del collar y .189 fuera de r = 160 tiene margen positivo de 1,950193181 × 10⁻⁶ en la fila archivada. Los tres paquetes de entrada se comprueban por SHA-256 y se coteja la misma fila y el mismo radio en todos ellos. La prueba es estática: reconstruye las cotas a partir de la cronología previamente auditada, no repite una integración ni da por aceptado el paso.

```sh
cd checkpoints/Reserva/fv_collar_31_20261130
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python cribar.py
cat resultado.json.gz.parte* | gzip -dc | cmp - resultado.json
```

Resultado idéntico en dos clones limpios. Véase [RECUPERACION.json](RECUPERACION.json) para las sumas de verificación.

## Siguiente prueba

Instalar sólo la forma E6 pura y la forma de meseta extendida en el mínimo exterior **celda a celda** con el selector original. Primera prueba: activar ambas desde j = 247 para exigir las 247 filas aceptadas y sus detalles previos idénticos; propagar la nueva energía desde j = 0 con fuentes, realimentación certificada, saltos y guardas, y confirmar en memoria sólo las emisiones de filas aceptadas. En cada candidato comprobar el piso firmado, emplear el E6 de esa fila y elegir radios por el selector, no heredarlos del cribado. Verificar s = 31 y el siguiente límite en una marcha completa desde cero. Sigue acreditado **30,875 de 40**. No cambiar M2, W, tolerancias, fuerza, Jacobiano o corona ni habilitar piloto sin cruce atribuible por r60 y entrega útil.
