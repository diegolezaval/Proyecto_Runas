# Reserva: dos rampas cortas para el trabajo de caras

**El tubo queda acreditado hasta s=27 de 40**, antes 26,5. Las rampas 0,12 y 0,10 alcanzan la misma frontera. Se conserva 0,12 como referencia por su menor curvatura; 0,10 queda registrada como contraste con mayor margen puntual en las filas finales. En s=27,125 solo falla el núcleo en ambas. No se ejecutó piloto.

## Causa del rechazo anterior

Se reprodujeron exactamente las 213 filas de la marcha con el techo firmado de la fuerza prescrita. En s=26,625 el máximo es la primera celda FV, r=0,0125, con cota 1,071024334e−4. D aporta 1,054906319e−4; las contribuciones de fase (1,611801503e−6) y carga (3,843183474e−10) se combinan en cuadratura. El trabajo de caras es γE1 en las 213 filas y aporta 91,09 % de D y 92,16 % de fase. En ese rechazo E1=0,0002568425366: Sx es 75,77 %, realimentación 23,97 %, fuerza prescrita 0,25 % y defectos numéricos despreciables a esa escala. Reducir la cota solo en la última fila no puede cerrar, aun a cero: queda 1,006585724e−4. Haría falta un recorte uniforme de caras de 8,196 % en las últimas 32 filas o de 7,281 % sobre toda la historia con los otros términos fijos y la fase recalculada. La alternativa previa de cajas de componentes vuelve a no aportar mejora para esas 32 filas.

## Comparación con la ventana recalculada

| Rampa completa | Constante FV γ | Curvatura máxima | Núcleo s=26,625, radios archivados | Núcleo s=27, adaptado | Núcleo s=27,125, adaptado |
|---|---:|---:|---:|---:|---:|
| 0,20 (control) | 0,09565942712 | 0,01747968303 | 1,071024334e−4 | No alcanzado | No alcanzado |
| 0,12 | 0,08696348085 | 0,02446412558 | 8,099632587e−5 | 9,927924951e−5 | 1,071836472e−4 |
| 0,10 | 0,08503103794 | 0,02806740934 | 7,702639657e−5 | 9,393120366e−5 | 1,013127526e−4 |

Ambos candidatos mantienen exactamente el soporte disperso del conmutador y las zonas constantes de la ventana. El resultado no se obtuvo multiplicando el historial viejo por una constante: se recompusieron también E1, los radios válidos de prueba, la carga y la fase desde cero. Por ejemplo, a radios fijos en 26,625, E1 baja a 0,0002078615003 con 0,12 y 0,0002002829486 con 0,10. El exterior cambia menos de 2,2e−13 en la cota de esa fila. En s=27,125, con 0,12, las cotas de las otras cuatro bandas son [2,228659794e−5, 3,133079414e−8, 3,041343937e−5, 5,013656799e−5]. Los radios son [1e−4, 3e−5, 5e−8, 5e−5, 7e−5].

En s=27,125, si solo se reduce el coste de caras en las últimas 32 filas y se vuelve a propagar su efecto en fase, el objetivo congelado de 0,12 es 8,465 %; para 0,10 es 1,649 %. En la diferencia de caras de esa última fila, una partición simétrica atribuye 30,3 % a γ y 69,7 % a E1. No implica que se pueda trasladar el E1 de una ventana a otra. [Orientación reproducible](orientacion.json)

**Relevo.** Mantener 0,12 como referencia y usar 0,10 como contraste (no como otro proceso). En el primer rechazo s=27,125, separar cuánto del coste de caras procede de la constante γ y cuánto de la variación de E1 causada por la ventana. No densificar la familia por inercia. Solo si el objetivo lo justifica, contrastar una forma de W con el mismo soporte y una restricción explícita de curvatura, o una cota espacial del trabajo Sx/caras que use el perfil del estado a la vez. Acreditar todas las bandas otra vez antes de instalar. No cambiar M2, la referencia, el techo firmado de la fuerza exterior o la corona. Sigue sin habilitarse piloto hasta medir un cruce conjunto atribuible por r60 y entrega útil.

[Protocolo](PROTOCOLO.md) · [Recibo y partes de resultados](RECUPERACION.json)
