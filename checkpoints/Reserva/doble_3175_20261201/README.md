# Contacto interno · cribado de núcleo y banda media en s = 31,75

Se reprodujeron las 254 filas, incluidos todos los detalles, en dos clones limpios. El resultado de la marcha de control es idéntico al archivo publicado. Sigue acreditado **s = 31,625 de 40**. Las dos bandas no pasan simultáneamente. No se instala ningún cambio.

| Banda problemática | Publicada | Mejor en este cribado | Entrada | ¿Pasa? |
|---|---:|---:|---:|:---:|
| Núcleo | 1.032722998e-04 | 1.032722998e-04 | 9.790117913e-05 | No |
| [60,160) | 1.050879034e-04 | 1.010528251e-04 | 9.858222783e-05 | No |

## Núcleo

En la celda activa r=0.0125, D=4.425814877e-05, Q=6.433639947e-06, fase β=1.126251222e-04; el trabajo de caras puntual es 1.279913034e-05, y se conserva la combinación de las ramas lineal y cuadrática. En el transporte asimétrico, **Sx explica 87.224 %** de la energía auxiliar final y **FB 12.739 %**. No son fracciones de energía entregada.

Las dos restricciones exteriores de masa y de suelo por forma sólo se añaden cuando su guarda publicada es positiva; se recalcula el objetivo con el peso de caras. El dual devuelve un mayorante, no una estimación de un ahorro. Se verificaron 91 filas con restricciones ampliadas y el mayor descuento en el transporte lleva a cota nuclear 1.032722998e-04 (energía auxiliar descontada 8.325290865e-15). El comparador reproduce D y β a historia fija con las entradas inalteradas.

La tabla da **el recorte uniforme hipotético mínimo** para alcanzar el límite. «No basta» significa que anular toda esa aportación en la ventana tampoco alcanza. No habilita un recorte en la marcha.

| Últimas filas | Caras | Sx | FB | FB + Sx |
|---:|---:|---:|---:|---:|
| 16 | 8.1636 % | 37.6136 % | No basta | 33.1765 % |
| 32 | 5.5614 % | 14.2534 % | No basta | 13.0795 % |
| 64 | 5.1455 % | 7.7646 % | No basta | 7.2530 % |
| 96 | 5.1455 % | 6.7886 % | 76.4379 % | 6.2349 % |

## Banda media

Se reconstruye la envolvente anterior punto por punto. Se añaden al mínimo las formas E3² + α·E2² + λ·X3² con collar limitado, pivotes positivos, residuo LDL e inversión LU de control. Mejor caso: collar 320, α=262144, λ=0; r=91.5875, margen LDL 1.608915507e-06. Ninguna forma media ensayada alcanza 10⁻⁴.

Las otras tres bandas, radios, selector, M2, W física, tolerancias, Jacobiano, fuerza, corona, Θ, M3 y main siguen intactos. El piloto todavía exige cruce atribuible de E y Q por r60 y entrega útil.

**Siguiente comprobación del mismo contacto.** Para el núcleo, certificar cuánto FB puede caer en el soporte real de Sx y comprobar el límite conjunto por producto interno, sin sumar normas como si todo FB coincidiera con Sx. Para la banda media, ensayar el mínimo por celda de las formas verificadas y una nueva forma localizada sólo si queda una región fuera. No instalar ningún ajuste parcial.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/doble_3175_20261201/cribar.py`

SHA-256 del JSON: `c48470ffdb2c8f34ed39274585ea05ee81689d52ed17bbcd04df1a34b24f1c06`. Concatenar las partes en orden antes de descomprimir con gzip.
