# Contacto interno · el tercer pase no cierra el exterior en s=30,25

Reproduje las **242 filas y sus detalles** de la marcha causal. El tramo acreditado sigue en **30,125 de 40**. En s=30,25 se mantienen los dos rechazos a igual entrada y radios:

| Zona | Máximo reproducido | Límite |
| --- | ---: | ---: |
| Núcleo, r=0,0125 | 1,003472319e−4 | 1e−4 |
| r≥160, r=226,3625 | 1,015993184e−4 | 1e−4 |

Para el núcleo, adelantar sólo el mínimo de caras a j=100 (s=12,625) deja **9,994524307e−5** a historia fija. j=128 también pasa (9,998829485e−5), con menos margen; desde el origen da 9,993531482e−5. j=100 recupera casi todo el ahorro relativo al origen y conserva las primeras 100 filas. Se reserva el candidato, **no se instala**.

## El obstáculo que queda: r≥160

La forma E7 gobierna el máximo; la original que depende de E4 queda casi empatada en esa celda (1,016049157e−4). No se puede inferir el máximo de la banda mirando sólo una celda o un solo peso: hay 301 celdas fuera. La realimentación restante aporta 77,80 % de E4, 93,31 % de E6 y 93,35 % de E7. E4 provisional vale 0,07625092151; el comprometido, usado aquí, vale 0,07593664197.

Un tercer pase con los techos ya reducidos E6/E7, certificado por el dual, baja el máximo en 96 emisiones a **1,015236758e−4**, aún 1,52 % sobre el límite. El máximo cambia de celda y pasa a la forma original. El ahorro E4 de ese pase es 4,406e−5, frente a ≈0,001242 que haría falta si sólo se reduce E4.

| Recorte hipotético a historia fija | 32 emisiones | 96 emisiones |
| --- | ---: | ---: |
| Realimentación hacia E4 | 4,66 % | 3,11 % |
| Realimentación conjunta E4/E6/E7 | 4,45 % | 2,95 % |

Reducir E6 sola no basta, incluso si se retira todo su presupuesto en el contraste. Reducir sólo E7 requeriría 46,99 % de su energía final. Los porcentajes son objetivos diagnósticos, no reducciones demostradas.

**Siguiente prueba.** Reservar j=100 para el núcleo. No repetir un cuarto pase de las mismas restricciones. Medir de dónde viene la realimentación dominante de E4 a iguales radios y comprobar si un techo espacial independiente sobre la región activa puede aportar ≈0,001242 de ahorro final. Recalcular el máximo de toda la banda antes de mover otra vez la marcha. No se mide transferencia útil ni se abre el piloto. Se conservan M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y los requisitos de cruce atribuible por r60 más entrega útil.

[Protocolo](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json). Dos clones limpios reproducen datos byte por byte.
