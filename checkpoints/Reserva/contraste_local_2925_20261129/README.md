# Contacto interno · el exterior cierra a historia fija, el núcleo no

En s=29,25, añadir al dual exterior dos presupuestos de masa deducidos de E6 y E7 reduce la cota sobre **toda** la banda r≥160, sin mover los radios de la marcha. El núcleo no mejora al añadir cuatro cotas espaciales al dual de Sx. No se instala ninguna variante. El tramo causal validado sigue en **29,125 de 40**.

| Emisiones recientes | Cota núcleo | Máximo exterior | Celdas exteriores por encima de 1e−4 |
| ---: | ---: | ---: | ---: |
| Control sin cambios | 1,052023162e−4 | 1,051714872e−4 | 482 |
| 32 | 1,052023162e−4 | 9,012294908e−5 | 0 |
| 55 | 1,052023162e−4 | 8,395369038e−5 | 0 |
| 96 | 1,052023162e−4 | 8,085538395e−5 | 0 |

**Exterior.** Con 32 filas, el recorte transportado a la última observación es 0,009408326 en E4, 0,014965551 en E6 y 0,016209198 en E7. Eso equivale al 28,97 %, 62,08 % y 61,67 % de la realimentación de esa ventana, respectivamente. El máximo se mueve de r=214,6625 a 218,9625, donde aún domina la forma original. Se usa el mínimo por celda de las tres formas, no el máximo antiguo como sustituto del dominio. El menor autovalor de la métrica firmada en las filas observadas supera 0,18999929, por encima del piso empleado, 0,189. En la ventana de 96 se conserva sin descuento la realimentación de 25 filas antiguas sin par celular, y se comparan las 71 restantes.

**Núcleo.** La partición de 529 celdas mejora el dual de cinco X en las 96 filas, pero ni una alcanza el techo Sx que realmente usa la marcha. Su mejor cociente contra el techo activo es 1,05231: queda al menos 5,23 % por encima. El ahorro efectivo de Sx es cero, frente al 8,74 % requerido en 96 filas. El control de dos celdas comprueba que los multiplicadores propuestos por LP, verificados por separado, evitan el estancamiento que puede sufrir la búsqueda por coordenadas.

**Relevo.** Reservar el candidato exterior de 32 filas y no repetir el dual Sx regional. Con W fijo, comprobar si la parte de E1 que controla el trabajo de caras puede acotarse por una energía propagada para el soporte de esas caras, incluidos los bordes y el historial original (no por recalibrar el mismo γ). Se debe estimar antes el aporte del exterior a ese soporte y el coste de los bordes del peso; descartar barato si no cubre el margen pendiente. Solo con las dos zonas cerradas a historia fija, evaluar una marcha causal desde cero. Ninguna cota numérica aquí prueba transferencia útil.

[Protocolo](PROTOCOLO.md) · [Recibo e integridad](RECUPERACION.json)

Reproducción: desde la raíz, `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/contraste_local_2925_20261129/cribar.py`. Sin repetir la marcha, concatenar en orden `resultado.json.gz.parte*` y descomprimir con `gzip -dc`; cotejar SHA-256 con el recibo.
