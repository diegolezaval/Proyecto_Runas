# Sensibilidad espacial de la referencia de χ preparado

Se mantienen las cuatro ventanas cortas y las dos lecturas esféricas. Se ensayan las separaciones 80 (mayor presupuesto temporal del donante) y 120 (mayor presupuesto temporal de la receptora), con donante cargada y gemela, fases opuestas, y mallas 0,5 y 0,25. Se reconstruye la misma referencia cúbica, incluido el solve elíptico de arranque, en cada malla. No se cambia el criterio físico ni se simula la descarga piloto.

## Qué se distingue

Se calcula la misma traza bicúbica de 512 nodos y una integración angular distinta que corta la esfera en cada cruce con las abscisas radiales y axiales de la malla. Se ensayan 8 y 16 nodos de Gauss por fragmento, tanto con interpolación cúbica como con una implementación bilineal independiente. Los controles son un flujo esférico con valor analítico en ambos canales, reproducción exacta del perfil axial lineal y su derivada normal, y área de esfera. La cuadratura temporal usa 4 nodos (suficientes para estos polinomios).

Por separado, se restringen las cuatro celdas finas que cubren cada celda gruesa mediante promedios ponderados por volumen anular. Se registran desajustes de posición de base y perturbación, y desacuerdo de sus laplacianos discretos, en los dos caparazones de anchura ±2 y en los núcleos. Es una comprobación de consistencia entre mallas: incorpora también la diferencia entre muestra en centro y promedio de celdas, no el residual de una reconstrucción continua.

## Resultado

Se muestran diferencias absolutas de los contrastes a $s=0,04$. En cada celda: E / Q. «Malla» compara 0,5 y 0,25 con el mismo método segmentado cúbico; las otras columnas se calculan en 0,25.

| Separación | Superficie | Malla (cúbica segmentada) | Cúbica menos bilineal | Cúbica global 512 menos segmentada | Segmentada 8→16 (cúbica) |
|---:|---|---:|---:|---:|---:|
| 80 | donante r60 | 2.652612e-16 / 3.567251e-19 | 5.012802e-16 / 1.986998e-18 | 4.211389e-19 / 7.596592e-21 | 2.519425e-29 / 1.848893e-31 |
| 80 | receptora r40 | 3.443612e-21 / 2.644267e-25 | 1.074945e-20 / 5.439364e-25 | 5.591050e-22 / 2.055198e-26 | 7.462979e-33 / 1.175494e-38 |
| 120 | donante r60 | 8.118833e-31 / 7.060515e-32 | 1.568822e-29 / 1.114038e-30 | 9.322345e-32 / 2.421919e-35 | 1.036961e-43 / 1.008935e-43 |
| 120 | receptora r40 | 5.536856e-19 / 4.227979e-20 | 1.229778e-19 / 1.422059e-20 | 5.337203e-20 / 2.333918e-23 | 2.450746e-32 / 2.262968e-33 |

Máximos iniciales de la discrepancia de laplaciano de base sobre caparazón donante, caparazón receptor y núcleos: 5.708509e-06 / 4.825782e-05 / 6.436506e-04. Para la perturbación: 9.171072e-13 / 2.530031e-12 / 6.113285e-09. Los datos conservan cada fase y caso, no sólo la cancelación del contraste.

Las diferencias de lectura son diagnósticos de sensibilidad, no cotas al continuo ni prueba de convergencia de la solución. Tampoco autorizan estimar una descarga a partir de $s=0,04$. No se habilita piloto.

Siguiente comprobación: verificar si se puede reiniciar la referencia local una vez conservando explícitamente las envolventes de posición y velocidad ya ganadas, y comparar con una integración reducida corta independiente. Si la envolvente acumulada deja de distinguir el mínimo de misión o el costo no se justifica, no encadenar por inercia. Se mantiene el presupuesto espacial como condición pendiente para cualquier inferencia física.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/sensibilidad_espacial_chi_20261202/medir.py
```

Dos clones limpios reprodujeron el resultado. SHA-256 sin comprimir: `5d12c54a9e1f633712ea69159283463261f354290f49ac5d7ec995fab2f834ac`.
