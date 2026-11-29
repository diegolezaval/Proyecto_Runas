# Rampa de Reserva: presupuesto y métrica exterior en s=25,375

**La frontera acreditada sigue en s=25,25 de 40.** Se recobraron exactamente las 203 filas de la [rampa seleccionada](../sx_conjunto_20261129/README.md), incluida la entrada, los radios y el rechazo en s=25,375. Un piso local verificado del potencial firmado en esa última fila baja la cota exterior de 1,067182095e−4 a 1,038252404e−4 con el mismo historial. Aún supera el límite de 1e−4. No se modifica la marcha ni se ejecuta piloto.

## Presupuesto del primer rechazo

| Banda | E al final | Resto como fracción de E | Últimas 32 como fracción del resto en E | X al final | Resto como fracción de X |
|---|---:|---:|---:|---:|---:|
| 60≤r<160 | 0,01350341924 | 76,50 % | 51,35 % | 0,03071549433 | 66,41 % |
| r≥160 | 0,05717172191 | 83,85 % | 55,88 % | 0,12148722295 | 75,40 % |

En r≥160, las 32 emisiones de realimentación más recientes aportan 0,02678767539 en E. El efecto de los saltos en el E exterior total es 2,20 % de ese total (resta aritmética con historia congelada, no eliminación física de saltos). En el E exterior acumulado, 60,97 % del resto se contabiliza en el mínimo umbral/dual y 32,29 % en el techo celular. En el X exterior acumulado pesa más el techo celular que el mínimo nuevo; la emisión final usa la evaluación penúltima para X. La discrepancia relativa frente a los presupuestos archivados no supera 9e−16 en ninguna de las cinco bandas. Son asignaciones del mayorante, no errores observados ni transferencias.

## Conversión espacial con los presupuestos fijos

El menor piso verificado de la métrica firmada en r≥160 a lo largo de las 203 filas es 0,1899972911; en el rechazo es 0,1899973989. En el soporte interior de ocho unidades, el mínimo en todas las filas es 0,1899974909. El residuo de las factorizaciones de tres componentes queda por debajo de la reserva numérica; el margen remanente supera 9,60e−7 en las unidades de la matriz. Gershgorin sin cambio de base no acredita por sí solo 0,189 y no se usa para reclamar ese piso. Se mantienen los mismos pesos, presupuesto de energía firmado y 16 formas de conversión.

| Piso en la conversión | Máximo exterior | Radio del máximo | Ahorro en E exterior necesario a X y E vecina fijos | Fracción del resto exterior reciente equivalente |
|---|---:|---:|---:|---:|
| Original | 1,0671820945e−4 | 166,4625 | 0,003696497 | 13,80 % |
| 0,189 solo en r≥160 | 1,0396797671e−4 | 166,4125 | 0,002241467 | 8,37 % |
| Local firmado en todo el soporte | 1,0382524039e−4 | 166,3875 | 0,002164165 | 8,08 % |

Con el último piso, incluso retirar todo el resto de la última fila en ambas bandas deja 1,0105200005e−4. El objetivo congelado para 32 emisiones, repartido entre ambas bandas y aplicando la misma fracción a su resto en X y E, es 7,90 %; para las últimas ocho, 18,94 %. Esto no demuestra que exista una cota causal capaz de obtenerlo. La forma ganadora en el máximo vuelve a ser la de extensión 320 celdas, λ=0 y α=1.

**Relevo.** Mantener la rampa y recuperar, en las últimas 32 emisiones, cuál de umbral o dual fija su mínimo y cuáles restricciones del dual quedan saturadas; separar el resto temporal de referencia del incremento dependiente del error. Antes de modificar nada, verificar si un techo multintervalo con el término firmado común, o una mejor cota certificable de ese resto, puede alcanzar el 7,90 % congelado. El piso local se puede combinar en el cribado porque ya se comprobó sobre los potenciales firmados, pero no se incorpora sin una marcha causal con la verificación de piso por fila. No asumir independencia ni cancelación temporal sin prueba, ni abrir otro piloto. Siguen exigidos cruce conjunto atribuible por r60, mínimos de energía y carga de 1,66414371e−6 y 1,84762579e−6, y entrega útil.

[Protocolo y reproducción](PROTOCOLO.md) · [Libro y pisos por fila](resultado.json) · [Recibo](RECUPERACION.json)
