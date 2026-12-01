# Contacto interno: transporte FB–Sx en s = 31,875

Dos ejecuciones desde el inicio reproducen exactamente las 255 filas de control. Núcleo de 1.043222493e-04 a 1.028726389e-04; exterior 9.057637299e-05. El núcleo no cierra: al menos una banda sigue fuera incluso con las 96 emisiones. El tramo acreditado por marcha causal sigue en **31,75 de 40** y no se instaló ningún cambio.

| Emisiones desde el corte | Ahorro en energía de caras | Cota del núcleo | Cota exterior | Holgura del núcleo |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 5.835260669e-06 | 1.035479988e-04 | 9.057637299e-05 | -3.547998826e-06 |
| 32 | 6.580730803e-06 | 1.031941850e-04 | 9.057637299e-05 | -3.194184993e-06 |
| 64 | 6.900616714e-06 | 1.029521855e-04 | 9.057637299e-05 | -2.952185453e-06 |
| 96 | 7.002800654e-06 | 1.028726389e-04 | 9.057637299e-05 | -2.872638929e-06 |

## Método

Se usó el soporte exacto donde actúa Sx: 529 celdas de r=0.0125 a 13.2125. Con el mismo peso radial asimétrico de caras (0,25/0,305), se acotó la parte de FB que coincide con ese soporte mediante duales revisados independientemente de la optimización. Se conservó la cota de FB total como alternativa. Para cada emisión, el término combinado es a lo sumo la raíz de FB² + Sx² + 2·Sx·FB en el soporte; se toma el mínimo con la suma de las cotas individuales. **Sx conserva el recinto preliminar válido para toda la subventana**, no se toma del resultado posterior. Se mantuvieron las demás fuentes, el núcleo de transporte positivo y los saltos, con verificación de igualdad exacta de la energía de control.

Desde j=215, cada ventana propagó por separado cotas de D, Q y β, manteniendo la entrada, radios e historia aceptada del control y sin incidir en el selector. En cada fila se tomó un mínimo de cotas válidas para esa misma entrada física. En la banda exterior se reutilizó el certificado E6² + 64 E31² de la auditoría anterior con la misma trayectoria y radios. Las otras tres bandas se conservaron. La holgura de cada una compara tanto la entrada previa como el nuevo punto con su radio.

**Siguiente comprobación.** Antes de otra marcha, medir la ganancia residual de adelantar el transporte de caras a j=190 y j=163, primero a historia fija y usando sólo recintos certificados. Si ese ahorro es insuficiente, desglosar la contribución acumulada de transición y carga en D en lugar de repetir esta misma cuadrícula de ventanas. Mantener E6² + 64 E31² como candidato exterior, sin instalarlo por separado. Esto verifica cotas de error; no mide entrega útil y no habilita el piloto. Se conservan M2, las tolerancias y la puerta física por r=60.

## Recuperación

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/transporte_31875_20261201/cribar.py
sha256sum checkpoints/Reserva/transporte_31875_20261201/resultado.json
gzip -dc checkpoints/Reserva/transporte_31875_20261201/resultado.json.gz | sha256sum
```

SHA-256 de ambas vías: `b80692664e8f12869b14551f7262e74267b8b3fc0526bb8b7fdff16f89d6b7c3`. [Recibo de recuperación](RECUPERACION.json).
