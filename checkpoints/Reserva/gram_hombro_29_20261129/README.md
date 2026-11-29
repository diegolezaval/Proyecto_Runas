# Contacto interno · el hombro exterior cumple a historia fija

Se reprodujo el rechazo de s=29 con sus 232 filas, la misma entrada y los mismos cinco radios. El núcleo sigue por encima de su límite. La prueba no instala cambios: el tramo validado sigue en **28,875 de 40**.

| Banda | Control en s=29 | Mejor alternativa probada | Límite |
|---|---:|---:|---:|
| Núcleo, Gram orientado | 1,052998375e−4 | 1,047951088e−4 | 1e−4 |
| Exterior r≥160, mejor forma individual con los controles previos | 1,032300010e−4 | 9,205020389e−5 | 1e−4 |
| Exterior, envolvente de las formas ensayadas y los controles previos | 1,032300010e−4 | 9,194449307e−5 | 1e−4 |

El Gram aprovecha la orientación de las restauraciones de carga y fase. Mejora 219 de las 232 emisiones de Sx, pero solo recorta 0,713 % del total bruto de Sx de las últimas 32 y 1,24238e−6 del E1 acumulado al rechazo. El techo puntual del núcleo baja un 0,479 %. Se verificó el residuo de cada resolvente en las coordenadas originales y un margen positivo de al menos 7,22257e−4 en amplitud y 0,308927 en fase. No es un puente suficiente para s=29.

De 48 combinaciones exteriores, 24 cumplen sobre toda la banda a los presupuestos archivados. La mejor forma individual añade el peso con meseta [160,208] y decaimiento 0,25 con coeficiente 4 y sin término de energía vecina. Usa E4² + 4E7², donde E7 se integra con las mismas fuentes y saltos desde el origen. En r=191,6375, su mínimo con los dos controles previos es 6,115205110e−5; su máximo relevante se desplaza a r≈214,91, aún por debajo de 1e−4. No cambia el dominio físico.

**Relevo.** Conservar el candidato exterior individual (no desplegar 48 formas). El mayor ahorro pendiente está en el trabajo de caras del núcleo. A igual W, comparar la métrica FV vigente con una restricción certificada de su forma completa que conserve el piso firmado por celda en lugar de 0,17 constante y retenga las caras válidas que unen el soporte con sus vecinos. Verificar la ganancia con un testigo y un mayorante espectral; no repetir la misma escalera de ventanas o el mismo Gram. Calibrar el recorte que aún falta a historia fija y repetir causalmente solo si ambos máximos cumplen. No se acredita nueva transferencia ni se habilita el piloto.

[Protocolo](PROTOCOLO.md) · [Recibo](RECUPERACION.json)

Reproducir desde la raíz: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/gram_hombro_29_20261129/cribar.py`. Para recuperar el JSON sin repetir: `cat resultado.json.gz.parte* | gzip -dc > resultado.json`. Verificar el SHA-256 del recibo.
