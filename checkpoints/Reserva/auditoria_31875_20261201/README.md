# Auditoría del primer rechazo del contacto interno: s = 31,875

Se reprodujeron desde el inicio las 255 filas del control, con entrada y radios idénticos en el primer rechazo. El resultado completo de la marcha de control conserva SHA-256 `130ea57505ff99244ac924cb02433694e8b91158bdfbe8d1141515b391dfe04c`. El tramo acreditado sigue en **31,75 de 40**. No se cambió el selector, el integrador M2, las tolerancias, ninguna fila previa ni el contrato de cruce por r=60.

| Banda que falla | Control | Contraste a historia fija | Radio permitido |
| --- | ---: | ---: | ---: |
| Núcleo | 1.043222493e-04 | 1.011652625e-04, anulando sólo la cara del paso actual | 1.000000000e-04 |
| Exterior r ≥ 160 | 1.033952775e-04 | 9.057637299e-05, mínimo por celda de las formas probadas | 1.000000000e-04 |

## Núcleo

El barrido cambió el factor de la contribución de caras en un modelo auxiliar sobre la misma entrada (1, 0,75, 0,5, 0,25 y 0), sin sustituir el estado usado por el control. Ni los factores intermedios ni la anulación de la cara son cotas físicas probadas: el cero es un control optimista para distinguir el coste del último paso del coste acumulado. El máximo de la cuadratura de control está en r=0.0125. Su componente D, la componente Q y la componente β antes de la combinación final son 1.021169843e-04, 2.056363163e-09, 2.205264094e-06.

## Exterior

Se ensayaron 114 combinaciones positivas de pesos en el orden E4, E6, E7, E8 y E31 con los mismos cinco presupuestos del control. Por linealidad de la forma de volumen finito, los presupuestos se combinan en cuadratura con esos mismos pesos positivos. Todas las conversiones conservaron el piso exterior validado, margen LDL positivo y contraste independiente por LU dispersa en cuatro celdas. Se toma el mínimo **por celda** con la envolvente de control, no el mínimo de los máximos. El máximo pasa de r=253.6375 a r=253.7375, y quedan 0 celdas fuera de las 86 iniciales. La mejor forma individual usa pesos [0.0, 1.0, 0.0, 0.0, 64.0]; su cota, combinada sólo con el control, es 9.057637299e-05.

**Siguiente comprobación.** No repetir un ajuste que actúe únicamente en la subventana 254. Cuantificar, con los recintos de Sx ya válidos y el soporte certificado de FB, el recorte del transporte de caras sobre historia aceptada anterior a 254. Propagar una alternativa paralela D/Q/β sin retroalimentar el selector. Conservar la nueva envolvente exterior sólo como candidata: no instalarla hasta cierre conjunto. Las otras bandas no se alteran. No se autoriza un piloto: estas son cotas de error, no evidencia de transferencia útil.

## Reproducir y recuperar

Desde la raíz de un clon de la rama científica:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/auditoria_31875_20261201/auditar.py
sha256sum checkpoints/Reserva/auditoria_31875_20261201/resultado.json
gzip -dc checkpoints/Reserva/auditoria_31875_20261201/resultado.json.gz | sha256sum
```

Ambos métodos dan `193517cd0d4e0633c2d5d4e476c71c65634d3ad0b44344a4849f2e53daf790a1`. Dos clones limpios produjeron resultados idénticos byte por byte. El [recibo](RECUPERACION.json) identifica la base, el entorno y los archivos verificados.
