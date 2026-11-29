# Reserva: fuerza prescrita acotada sin perder sus signos

**El tubo de error queda acreditado hasta s=26,5 de 40**, frente a 25,625. En s=26,625 solo supera el límite el núcleo r<10. La banda exterior queda en 4,0257033e−5. No se alteró el integrador o la trayectoria de referencia y no se ejecutó piloto.

## Reconciliación del rechazo anterior [s=25,75]

| Banda | E prescrita | E resto | X prescrita | X resto |
|---|---:|---:|---:|---:|
| 60≤r<160 | 0,003563840 | 0,010039661 | 0,011589206 | 0,021133572 |
| r≥160 | 0,010372110 | 0,048380506 | 0,033595079 | 0,097794044 |

La fuerza prescrita explica 17,65 % de E exterior. Sus primeras 80 emisiones aportan 91,93 % de ese término, y el reparto espacial asigna 97,85 % a r≥160. Los saltos multiplicativos aportan 0,001423787 a la suma E exterior frente a una suma diagnóstica sin sus multiplicadores. A historia congelada, bajar solo la fuerza prescrita de ambas bandas necesita un recorte uniforme de 35,55 %; hacerlo en las últimas 32 emisiones no basta ni suprimiéndolas. Se mantienen las cinco entradas y radios al hacer la comparación congelada.

El techo nuevo usa la suma firmada de los correctores en cada mitad de subintervalo y la diferencia algebraica de la fuerza en el mismo puente y puente corregido. Conserva los residuos de posición y velocidad, el Jacobiano y la fuerza de carga registrados. Con alcance s≤10 y r≥60, la reducción de la norma prescrita ponderada exterior por fila está entre 55,16 % y 75,79 % en esas 80 emisiones. Transportada hasta s=25,75 y sin cambiar el resto, ahorra 0,006200176 en E exterior y deja la envolvente en 9,535469705e−5, por debajo de 1e−4. En 60–160 deja 6,819644757e−5. El cribado no se presentó como marcha causal.

## Marcha desde cero con radios adaptados

| s final | Núcleo r<10 | 60≤r<160 | r≥160 | Resultado |
|---|---:|---:|---:|---|
| 26,25 | 8,529435205e−5 | 2,137566259e−5 | 3,431599587e−5 | Acreditado |
| 26,375 | 9,194736902e−5 | 2,244245071e−5 | 3,617741406e−5 | Acreditado |
| 26,5 | 9,917962036e−5 | 2,357445827e−5 | 3,815429589e−5 | Acreditado |
| 26,625 | 1,071024334e−4 | 2,477685850e−5 | 4,025703300e−5 | Rechazado solo por el núcleo |

En el rechazo los cinco radios son [1e−4, 3e−5, 3e−8, 3e−5, 5e−5]. D=4,617060081e−5, Q=1,272979984e−6 y β=8,438361447e−5; la última emisión de trabajo de caras en la contabilidad del núcleo es 2,456940991e−5. El exceso puntual del núcleo es 7,10 %. La validación sigue siendo del tubo de error, no de la descarga: se mantiene cruce atribuible conjunto por r60, mínimos de energía y carga y entrega útil a la receptora.

**Relevo.** En s=26,625 auditar el presupuesto del núcleo con esta historia, a igual entrada y radios, y separar contribuciones puntuales de D, Q y fase, trabajo por caras, defecto, Sx y realimentación. No reutilizar porcentajes del rechazo antiguo de s=25 ni repetir variantes ya descartadas. Si vuelve a dominar el trabajo de caras, calcular primero qué reducción requeriría en la misma historia. Solo si hay mérito, contrastar una ventana mejor con el mismo soporte del conmutador o una estimación conjunta de caras verificable. Conservar tanto este mayorante exterior como el criterio de piloto.

[Protocolo](PROTOCOLO.md) · [Presupuesto](auditoria.json) · [Prueba a historia fija](cribado.json) · [Marcha](causal.json.gz) · [Recibo](RECUPERACION.json)
