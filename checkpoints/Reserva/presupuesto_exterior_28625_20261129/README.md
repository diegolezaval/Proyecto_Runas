# Contacto interno: por qué falla el exterior en s=28,625

En dos clones limpios, la marcha actual se reprodujo con las mismas **229 filas**, entrada y radios. La frontera sigue acreditada en **s=28,5 de 40**. El rechazo en s=28,625 es únicamente exterior: 1,034385115e−4, frente al límite de 1e−4. El máximo queda en r=167,5875. La forma activa con el piso vigente tiene extensión de 320 celdas, λ=0 y peso 0,25 para la energía vecina. El desglose reproduce los diez presupuestos X/E con discrepancia relativa máxima de 1,34e−15.

| Banda | E total | Resto / E | Últimas 32 / resto en E | Resto / X |
|---|---:|---:|---:|---:|
| 60≤r<160 | 0,01016540 | 68,01 % | 48,98 % | 57,43 % |
| r≥160 | 0,05729595 | 82,22 % | 49,55 % | 74,60 % |

El dual de realimentación es el mínimo de las 32 emisiones recientes en las dos bandas. En r≥160, el mayorante temporal del segundo pase alcanza entre 19,09 % y 56,91 % de la suma de las dos cotas separadas en la celda donde más pesa. La mediana espacial por fila es entre 0,15 % y 0,74 %. Esta separación describe los mayorantes por celda, no reparte el presupuesto transportado. Los saltos representan 2,66 % del E exterior al compararlo con la misma historia sin multiplicadores; no se han retirado.

## Qué reducción falta

A entrada y radios fijos, reducir solo E exterior requiere 0,00195338. Reducir solo X exterior requiere 0,05598798; retirar toda E vecina tampoco basta. Si se recorta la realimentación a la vez en X y E de ambas bandas, el objetivo congelado es **8,20 % en las últimas 32 emisiones** o 5,07 % en las últimas 96; eliminar todo el resto de la última fila en ambas bandas no cierra. La fuerza prescrita aporta 17,78 % del E exterior; 79,79 % de su aporte ya corresponde al tramo s≤10, donde actúa el mayorante firmado.

El piso local firmado, verificado con residuo de factorización en el mismo soporte, baja el techo a 1,033017028e−4. Cambia el peso vecino ganador a 1 y el máximo a r=167,5625, pero por sí solo recupera apenas el 3,98 % del exceso. No se instala ningún cambio. No se amplía la corona ni se ejecuta el piloto.

**Relevo:** dirigir el contraste al dual del resto en el exterior: estimar qué celdas y componentes pagan su techo común antes de recortar; conservar la parte temporal y la positividad, sin asumir que el error tiene un único signo. Comparar la misma relajación escalar con una cota del operador de realimentación por bloques canónicos que preserve la matriz firmada conocida donde sea verificable. El soporte, los radios y la historia han de ser los mismos en el contraste fijo. El objetivo comparativo es 8,20 % reciente o 5,07 % en 96 emisiones, no un ahorro ya validado. Mantener los mínimos de misión y la entrega útil como puertas al piloto.

[Protocolo y reproducción](PROTOCOLO.md) · [Recibo](RECUPERACION.json)
