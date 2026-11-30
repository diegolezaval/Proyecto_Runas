# Contacto interno · s = 31,5 pasa a historia fija

Dos clones limpios reproducen exactamente las **252 filas** de control. Sigue validado **31,375 de 40**. En s = 31,5, el núcleo da 1,035080224e-04 y [60,160) 1,023351663e-04, frente a 10⁻⁴. [40,60) conserva su radio del selector habitual de 5e−7; no se modifica.

Las cinco bandas pasan con el dual desde **j = 209** y E3² + **1024·E2²** en el collar de 80 celdas. Núcleo 9,965302280e-05, [60,160) 9,880920410e-05. El margen se calcula con el máximo de la entrada anterior y el punto nuevo. 

## Contrastes

Los certificados de realimentación se verifican para el peso de caras 0,25/0,25 con las mismas cinco restricciones de volumen y las mismas cotas celulares. Se aprovechan los certificados archivados hasta j = 228 y se reconstruyen **32** nuevos candidatos observacionales para j = 185–216. El optimizador propone multiplicadores; el cálculo usa sólo la cota dual certificada y su mínimo con la anterior. Se respetan los saltos y se actualizan el trabajo, D y β sin cambiar la trayectoria, Q, el selector ni sus radios. En la banda media se mantienen E3²+E2², E3²+8·E2² y E3²+256·E2². Se añaden formas no negativas con margen FV positivo al mínimo celda a celda antes de tomar el máximo.

| Inicio del dual | Núcleo a historia fija | Pasa |
| ---: | ---: | --- |
| 229 | 1,035080224e-04 | No |
| 225 | 1,016438413e-04 | No |
| 221 | 1,010626246e-04 | No |
| 217 | 1,005306711e-04 | No |
| 213 | 1,001450708e-04 | No |
| 209 | 9,965302280e-05 | Sí |
| 205 | 9,964047402e-05 | Sí |
| 201 | 9,955672869e-05 | Sí |
| 197 | 9,955672869e-05 | Sí |
| 193 | 9,955672869e-05 | Sí |
| 189 | 9,954424950e-05 | Sí |
| 185 | 9,953791941e-05 | Sí |

En la última fila Sx representa **81,031 %** de la energía ponderada de caras y la realimentación **18,934 %**. El archivo da la sensibilidad de Sx por ventanas, incluso cuando el adelanto del dual se fija. Eliminar una fracción de Sx en esa sensibilidad no equivale a certificar ese recorte.

**Siguiente verificación del mismo contacto:** marchar desde cero, con el selector normal, usando sólo el dual desde j=209 y la forma media añadida desde j=251. Preservar las 209 filas anteriores y las demás garantías. Mantener M2, W, tolerancias, Jacobiano, fuerzas y corona. No habilitar piloto sin cruce atribuible por r60 y entrega útil.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python cribar.py
cat resultado.json.gz.parte* | gzip -dc | cmp - resultado.json
```

[Recibo de recuperación](RECUPERACION.json).
