# Contacto interno: adelanto del transporte en s = 31,875

Dos ejecuciones desde el inicio reproducen exactamente las 255 filas. Adelantar a j=190 la trayectoria auxiliar de la misma cota FB–Sx lleva el núcleo de 1.028726389e-04 a 1.009261059e-04, un recorte de 1.946533053e-06. La banda exterior sigue pasando a historia fija; el núcleo aún excede el límite. Cota exterior 9.057637299e-05, límite de ambas bandas 1,000000000e-04. El tramo corroborado por marcha sigue en **31,75 de 40**.

El primer ahorro de cara aparece en j=196. Entre j=163 y 189, las caras de entrada reales de `refine0` no cambian con el candidato (separación mínima 7.863243848e-08). Con las mismas emisiones, recinto y fase, adelantar a j=163 da la misma trayectoria de cotas: en esas filas la entrada y la cara serían las del control y producen el mismo mínimo. El ahorro h·Σ de límites de cara hasta j214 es 5.960760713e-07; no debe interpretarse como transferencia útil ni igual al cambio en D.

## Trabajo y carga que alimentan D

Se comprobó por fila `D = D_entrada + h·(trabajo + k_c·dq + defecto de posición + defecto de velocidad + término de volumen)`, usando el mínimo de las ramas conjunta y separada. La parte del trabajo conjunto se desglosa de manera aditiva a partir de sus normas interior y de transición; el reparto no es una derivada al variar una de las fuentes. Este cuadro suma los aportes ponderados por h en j190…254, incluido el candidato al paso rechazado; no reconstruye por sí solo el D final si se aplica otro mínimo a la entrada siguiente.

| Serie | Prescrita | Interior | Transición | Caras | Carga k_c·dq | Ramas conjunta / separada |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| control | 2.188771117e-09 | 1.116010236e-06 | 3.807241893e-06 | 3.145572847e-05 | 6.704132745e-06 | 65 / 0 |
| nuevo | 2.188771117e-09 | 1.020103721e-06 | 3.640040913e-06 | 3.031144579e-05 | 6.663656462e-06 | 65 / 0 |

En j254, la alternativa usa D=4.324617348e-05. El anexo conserva las normas, el mínimo ganador, el trabajo desglosado, los términos de carga y los residuos de reconstrucción por fila. Se prueba sólo la trayectoria auxiliar, sin intervenir el selector ni ninguna fila aceptada.

**Siguiente comprobación.** No repetir inicios de la misma cara. Medir la sensibilidad de la holgura a los términos acumulados de transición y carga del núcleo, con ramas verificadas y perturbaciones unilaterales a historia fija. Buscar una cota independiente sólo para un término que alcance el ahorro requerido; conservar E6² + 64 E31² sin instalarla por separado. No se autoriza piloto ni se cambian M2, las tolerancias o las puertas de cruce y entrega por r=60.

## Recuperación

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/adelanto_31875_20261201/cribar.py
sha256sum checkpoints/Reserva/adelanto_31875_20261201/resultado.json
gzip -dc checkpoints/Reserva/adelanto_31875_20261201/resultado.json.gz | sha256sum
```

SHA-256 de ambas vías: `dfaeb0331def4285fdc949782c2748985f8cc3c626178222e418b8776143ce46`. [Recibo](RECUPERACION.json).
