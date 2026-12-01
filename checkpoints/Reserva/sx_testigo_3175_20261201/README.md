# Contacto interno · testigo directo de Sx a s = 31,75

Se reproduce el control de solapamiento y las 254 filas en dos clones limpios. El tramo causal acreditado sigue en **31,625 de 40**. No se instala ningún cambio.

## Qué se comprobó

Se reconstruye una perturbación de prueba en amplitud y fase a partir de los resolventes de la Gram global firmada. Se usa la combinación de desplazamiento, carga y fase separadas que define el presupuesto del núcleo. La perturbación se normaliza mediante evaluación directa de su métrica cuadrática, no por la matriz de Gram inflada. Se comprueban asimismo las restricciones de coordenadas del selector y de norma volumétrica **en el soporte de Sx**. Se reduce la escala si alguna de esas restricciones lo exige. El testigo no se identifica con el estado real ni con una trayectoria completa; muestra valores alcanzables en esta relajación algebraica. Las desigualdades fuera del soporte y las correlaciones dinámicas entre fuentes no se pueden inferir de esta prueba.

| Medida | Resultado |
|---|---:|
| Testigo respecto al mayorante archivado, mínimo | 99.960806% |
| Mediana | 99.992030% |
| Máximo | 99.993913% |
| Testigo en s=31,75 | 3.315549572e-05 |
| Sx archivada en s=31,75 | 3.316168916e-05 |

## Corrección del cribado regional previo

La instrumentación distingue el presupuesto preliminar que usa la emisión Sx del presupuesto final del refinador. En la última fila, el preliminar fue D=4.971564918e-05, Q=6.446353673e-06, β=1.341845859e-04; el final fue D=4.425814877e-05, Q=6.433639947e-06, β=1.126251222e-04. El ensayo regional anterior usó el segundo para sus Gram regionales. No se acreditó por separado que ése encierre la emisión: **se retira la mejora regional como certificado** y se conserva el mayorante de solapamiento por soporte **1.020941169e-4**. El tramo causal previo nunca instaló ese ensayo y no cambia.

## Contraste favorable

Para las 91 emisiones con certificado sustituimos Sx directamente por su testigo, en lugar de una cota superior, y dejamos FB, la regla de solapamiento, los radios y el resto del transporte sin cambios. Este reemplazo es favorable y **no es un certificado de la marcha ni un máximo probado sobre todas las alternativas**. El núcleo queda en **1.020065556e-04**, frente a 1e-4. La banda media conserva su prueba congelada: 7.965916659e-05.

No se modifica M2, W, tolerancias, Jacobiano físico, fuerza, corona, Θ, M3, main, selector ni radios. La puerta del piloto sigue exigiendo cruce atribuible simultáneo de E y Q por r60 y entrega útil.

**Siguiente comprobación.** Aclarar y comprobar una cota autoconsistente para todo el subintervalo, usando el presupuesto de entrada de Sx y las desigualdades dinámicas de D/Q/β. No sustituirlo directamente por el presupuesto posterior sin una prueba de recinto. El Gram actual apenas deja margen de optimización numérica.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/sx_testigo_3175_20261201/cribar.py`

SHA-256 del JSON: `280816ea78816d6863b181af5ec2f4a4db8b88a455267172bff81a91f91daca5`. Concatenar las partes en orden antes de descomprimir con gzip.
