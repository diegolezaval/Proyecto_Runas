# Reserva: ventana de menor conmutador sin subir la curvatura

**Se acredita s=27,125 de 40**, frente a 27. En s=27,25 solo el núcleo supera el límite, por 5,00 %. Esta es una mejora en la garantía de error, no una medición de descarga. El piloto sigue pendiente.

## Controles y diseño

Se recuperaron exactamente ambos controles de fuente prescrita con signo para las rampas 0,12 y 0,10. En el rechazo de s=27,125, Sx aporta 73,15 % de E1 para 0,12 y 73,87 % para 0,10, y la realimentación aporta 26,58 % y 25,83 %. En ambos casos las caras mantienen la rama γE1. El recorte congelado de caras necesario en las últimas 32 filas es 8,465 % y 1,649 %, respectivamente.

En lugar de probar otro ancho de rampa, se añadieron 13 modos spline al control 0,10 y se fijaron las zonas constantes, la monotonía, el soporte disperso y el máximo de curvatura. Tras 22 propuestas mediante cortes espectrales, la forma seleccionada tiene γ acreditado de **0,08278261568** y curvatura de **0,02806739522**, menor que el límite 0,02806740934 del control 0,10. La disminución de γ frente a ese control es 2,64 %. Se verificó con Cholesky bandado y margen neto 9,983987e−10, no por el valor del programa lineal. El método no reclama haber encontrado el óptimo entre todas las ventanas posibles.

## Pruebas con la historia propia de la ventana

| Comparación | Núcleo en s=27,125 | Último s acreditado |
|---|---:|---:|
| Rampa 0,12, adaptativo | 1,071836472e−4 | 27 |
| Rampa 0,10, adaptativo | 1,013127526e−4 | 27 |
| Nueva ventana, radios archivados de 0,10 | 9,755719378e−5 | 27,125 (fin de prueba) |
| Nueva ventana, adaptativo | 9,729528825e−5 | 27,125 |

Al recalcular desde cero, E1 en la fila fija es 0,0002562476028, frente a 0,0002631072995 en el control 0,10. No se obtuvo la nueva cota aplicando solo un factor a la cara archivada. Las cotas en el primer rechazo s=27,25 son [1,050008022e−4, 2,236888662e−5, 3,253485207e−8, 3,206614474e−5, 5,303540018e−5], con radios [1e−4, 3e−5, 5e−8, 5e−5, 7e−5]. Se mantienen M2, la fuente prescrita con signo, la corona y los mínimos de misión. No se abrió el piloto.

**Relevo.** En s=27,25, D aporta 1,033956112e−4 en la primera celda y la cara activa es 2,301823143e−5. El recorte congelado objetivo de caras en las últimas 32 filas es 6,154 %. No repetir una escalera de W: verificar primero el presupuesto de Sx y realimentación en la historia actual. Si Sx confirma el dominio, contrastar un mayorante de Sx que conserve las proyecciones de carga y fase y vea el residuo del núcleo como vector correlacionado, en lugar de afinar las mismas cajas por componentes. Mantener soporte, signos y las pruebas de energía por fila. No cambiar el requisito de cruce conjunto atribuible por r60 y entrega útil.

[Protocolo](PROTOCOLO.md) · [Orientación](orientacion.json) · [Recibo y partes](RECUPERACION.json)
