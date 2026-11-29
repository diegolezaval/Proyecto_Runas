# Contacto interno · qué limita s=29,25

La marcha publicada se reproduce en sus 234 filas. El tramo validado sigue en **29,125 de 40**. En la primera fila rechazada, el núcleo llega a 1,052023162e−4 en r=0,0125. En el exterior, el máximo es 1,051714872e−4 en r=214,6625 y hay 482 celdas por encima de 1e−4. Allí domina la forma original, seguida de E7 por un margen de 2,505e−8; E6 está más arriba.

| Zona | Qué domina | Qué recorte haría falta a historia fija |
|---|---|---|
| Núcleo | Las caras explican 85,87 % de D; Sx aporta 78,62 % de E1 | Sx solo: 22,61 % de sus emisiones recientes (32), 12,76 % en 55 o 8,74 % en 96. Caras solas: 6,73 % en 32. |
| Exterior | La realimentación aporta 83,41 % de E4; en las últimas 32 filas es 99,91 % de la entrada de E4 | E4 solo: 0,003814242 (5,12 % total). Realimentación simultánea de E4/E6/E7: 25,20 % en 8, 15,63 % en 16 o 10,95 % en 32. |

Incluso retirar todas las adiciones del último intervalo de E4/E6/E7 deja un máximo exterior de **1,022266401e−4** (209 celdas sobre el límite). Se comprueba por dos vías: restar las cinco emisiones medidas y propagar solo lo heredado. Quitar todas las adiciones de dos intervalos sí daría 9,932559445e−5, pero no es un recorte demostrable. A presupuestos restantes fijos, E7 solo requeriría quitar 74,29 % de su total; X4, 46,56 %. Quitar E6 o la energía vecina E3 no basta. Cada cálculo toma el máximo en toda la banda.

En el núcleo no basta tratar la realimentación del mismo modo: para que esa única fuente cerrara ambos fallos, habría que recortar 89,59 % en 32 o 35,66 % en 96. Los objetivos del núcleo y del exterior se justifican por separado. No se instala ningún cambio.

**Relevo.** Priorizar una mejora del mayorante de E4 en una ventana larga y medir su ahorro contra 0,003814242 o el umbral compartido con E6/E7. En el núcleo no repetir el Gram orientado ni el piso FV ya cribados: comprobar primero si un presupuesto conjunto más localizado para Sx puede alcanzar el objetivo de 8,74 % de 96 filas, sin modificar W ni descontar fuentes conjeturales. Exigir cierre fijo de ambas cotas antes de una marcha. El umbral de piloto sigue intacto; no se ha acreditado transferencia útil.

Dos clones limpios reprodujeron los datos byte a byte. [Protocolo](PROTOCOLO.md) · [Recibo](RECUPERACION.json)

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/diagnostico_2925_20261129/diagnosticar.py`. Sin repetir: `cat resultado.json.gz.parte* | gzip -dc > resultado.json`; comprobar el SHA-256 del recibo.
