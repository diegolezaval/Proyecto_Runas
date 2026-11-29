# Protocolo: primer rechazo exterior con proyecciones Sx

- Recuperar la marcha y el cribado de `925ebc3` desde el recibo y verificar ambos SHA-256. Repetir los candidatos con la ventana, M2, pisos, fuerza prescrita con signo y techos exteriores originales. Instrumentar sin cambiar valor de retorno. Exigir coincidencia exacta de la trayectoria guardada, entrada, radios, cinco cotas y primer rechazo.
- En cada emisión, cotejar el mínimo entre global, máscara, techo celular, umbral y dual de realimentación con el comparador. Las emisiones históricas usan la última evaluación; para el X de la última fila se usa la penúltima evaluación, igual que el comparador. Acumular las cinco fuentes (prescrita, resto, Sx, defecto de posición y defecto de velocidad) mediante sus núcleos positivos y el producto de saltos realmente aplicado. Reconciliar los diez presupuestos X/E con los archivados; no inferir un error físico observado del desglose.
- En las cajas de ambos pases exteriores guardar separadamente el mayorante de variación temporal de referencia y el incremento según el error. Informar máximos y medianas de su proporción por celda y banda. No identificar esa razón geométrica con una fracción transportada del total ni sumar temporal e incremento como si fueran independientes.
- Reconstruir el mínimo puntual de las formas publicadas con el piso exterior 0,189, comparar con el piso uniforme anterior y probar en el mismo soporte el piso local del potencial firmado. Proponerlo por autovalores y verificarlo con Cholesky y residuo. No instalar el piso local. Cuantificar reducciones congeladas por presupuesto y ventanas de 1, 8, 16, 32, 55, 96 y todas las emisiones. No convertir el recorte requerido en una mejora certificada.
- Repetir el programa completo en otro clon limpio. Comprobar SHA-256 de JSON reproducido y de las partes recuperables. Se mantiene la puerta de piloto: cruce atribuible conjunto por r60 (E≥1,66414371e−6 y Q≥1,84762579e−6) y entrega útil.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/presupuesto_exterior_28625_20261129/auditar_exterior.py
```

Recuperar sin repetir:
```sh
cat resultado.json.gz.parte* | gzip -dc > resultado.json
sha256sum resultado.json
```
