# Contacto interno · dual específico de realimentación en s = 31,75

Se reprodujeron las 254 filas y el ensayo previo de E9 byte por byte en dos clones limpios. El tramo causal acreditado sigue en **31,625 de 40**. No se instala ningún cambio.

Se examinan los pesos 0 y 2 de E9 (mesetas [90,94] y [85,99], ambos con decaimiento 0,15). Para cada emisión aplicable de las últimas 128 se obtiene un mayorante positivo específico de realimentación FB, con objetivo igual al peso local multiplicado por la ganancia al cuadrado. El programa lineal propone multiplicadores; el mayorante se calcula por separado con el dual verificado, cotas de celda, presupuestos originales y, cuando está vigente, las restricciones espaciales externas derivadas de su piso. Se toma el menor entre el control anterior y el nuevo dual. Sólo se sustituye FB en el diagnóstico, conservando otras fuentes, saltos y formas de conversión.

| Ventana | Filas con recorte, perfiles 0 / 2 | Recorte de FB transportada, perfiles 0 / 2 | Cota media | Celdas fuera | Celdas fuera si FB fuera cero en la ventana |
|---:|---:|---:|---:|---:|---:|
| 32 | 32 / 32 | 67.6157% / 66.5561% | 8.258957909e-05 | 0 | 0 |
| 64 | 64 / 64 | 75.9182% / 74.6186% | 7.997391282e-05 | 0 | 0 |
| 96 | 91 / 91 | 76.8136% / 75.4873% | 7.965916659e-05 | 0 | 0 |
| 128 | 91 / 91 | 76.8136% / 75.4873% | 7.965916659e-05 | 0 | 0 |

La columna de FB cero es un contraste favorable **hipotético**, no un certificado adicional. El mínimo por celda da **7.965916659e-05** con 0 celdas medias pendientes, frente a 1,010502227e-4 y 58 antes de este ensayo. Se mantienen por separado las tres bandas que ya pasan. El núcleo conserva 1.020941169e-04; el umbral de núcleo y banda media es 1e-4.

## Presupuesto de cierre

Se calcula por bisección el recorte uniforme que necesitaría cada uno de los dos perfiles en toda su contribución transportada de FB, manteniendo las demás fuentes y toda la historia fijas. El resultado indica si merece la pena otro certificado; no autoriza la marcha ni representa energía entregada.

| Perfil | Recorte hipotético requerido de FB | E9 máxima para cierre |
|---:|---:|---:|
| 0 | 14.9607% | 2.872052287e-02 |
| 2 | 13.2390% | 2.932793021e-02 |

No se altera el integrador, W, tolerancias, Jacobiano físico, fuerza prescrita, corona, Θ, M3, main, selector ni radios. La puerta del piloto sigue exigiendo cruce atribuible simultáneo de E y Q por r60 más entrega útil.

**Siguiente comprobación.** La banda media ya pasa a historia fija. Contrastar el producto cruzado nuclear FB–Sx por subregiones con topes certificados de ambos, sin instalar cambios hasta cierre conjunto.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/dual_local_3175_20261201/cribar.py`

SHA-256 del JSON: `3b04c075667b64a1bc012601593087501fd4285b31c7df84d585d9c6158494fd`. Concatenar las partes en orden antes de descomprimir con gzip.
