# Contacto interno · solapamiento de FB y Sx y envolvente media en s = 31,75

Se repiten las 254 filas y se reconstruye el cribado anterior byte por byte en dos clones limpios. El tramo causal acreditado permanece en **s = 31,625 de 40**. Las cinco bandas no pasan simultáneamente. No se instala ningún cambio.

## Núcleo

Se acota FB sólo sobre el soporte firmado de Sx, r=0.0125 a 13.2125 (529 celdas). Sobre las demás celdas Sx es cero. Conservando la cota global de FB, se usa la identidad del cuadrado de la norma conjunta y Cauchy para el producto interno. La cota candidata es la raíz de FB² + Sx² + 2·Sx·FB restringida. Se verifica el objetivo del dual con la máscara exacta y se toma el mínimo con la suma anterior. La fuerza prescrita y los términos de posición y velocidad siguen separados.

Se observaron 91 emisiones con certificado de soporte; la cota restringida es entre 25.0718 % y 78.3353 % de la global. Se propaga sólo el ahorro certificado con los mismos saltos y el comparador exacto de D y β. La columna disjunta es una referencia favorable hipotética, **no** una cota instalada.

| Últimas filas | Emisiones con recorte | Cota nuclear | Hipótesis de soportes disjuntos |
|---:|---:|---:|---:|
| 16 | 16 | 1.026287988e-04 | 1.021945557e-04 |
| 32 | 32 | 1.023506926e-04 | 1.013271607e-04 |
| 64 | 64 | 1.021562645e-04 | 1.004371163e-04 |
| 96 | 91 | 1.020941169e-04 | 9.977907359e-05 |

## Banda media

Se toma simultáneamente el mínimo por celda de las 60 formas verificadas y las previamente vigentes. 5 formas nuevas aportan al menos una mejora durante la construcción; 1397 celdas mejoran. El máximo queda en **1.010502227e-04** en r=91.5625, con 58 celdas fuera del límite. Bloques residuales: [[91.1375, 92.5625, 58]].

No se modifica la marcha causal ni se cambia M2, W física, tolerancias, Jacobiano, fuerza, corona, Θ, M3, main, selector ni radios. El piloto exige cruce atribuible de E y Q por r60 más entrega útil.

**Siguiente comprobación del mismo contacto.** Medir el solapamiento del transporte y del funcional de caras, con una restricción diferente de las ya ensayadas. Si queda una zona media fuera, contrastar nuevas formas con pesos localizados alrededor de las celdas residuales. Conservar todas las puertas físicas.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/solapamiento_3175_20261201/cribar.py`

SHA-256 del JSON: `ab58544335b9c6e2b1119c4047dbe526885fcb72491b50e5ce5cffaed8ba6f96`. Las partes se concatenan en orden antes de descomprimir con gzip.
