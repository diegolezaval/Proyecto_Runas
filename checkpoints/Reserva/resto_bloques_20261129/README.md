# Contacto interno: realimentación exterior por bloques

La marcha de control vuelve a recuperar las 229 filas originales, sin cambios de entrada, radios ni modelo. En s=28,625, el dual exterior elige una sola de las cinco normas: la de r≥160, en cada una de las 32 emisiones recientes. Esa norma aporta entre 93,75 % y 99,05 % del objetivo dual; entre 183 y 242 coeficientes exteriores dejan un residuo positivo para la cota de caja. No se interpreta ese residuo como un conteo de celdas físicamente saturadas. En 60–160, los mismos duales eligen dos o tres normas.

El nuevo cálculo limita en conjunto los dos componentes de Φ y el componente de χ. Conserva la parte temporal de referencia y el hecho de que el término trilineal actúa sobre el mismo error, sin exigir ningún signo al error desconocido. Se limita el radio de cada celda con el último pase local original disponible, se compara con la cota anterior y se transporta solo el ahorro por los núcleos y saltos registrados.

| Ventana del cribado congelado | Ahorro en E exterior | Nuevo techo en s=28,625 |
|---|---:|---:|
| Últimas 32 emisiones | 0,00123673 | 1,012615467e−4 |
| Últimas 55 emisiones | 0,00185946 | 1,001632605e−4 |
| Últimas 96 emisiones, de las que 66 admiten el cambio | 0,00210575 | 9,972819274e−5 |

La única ventana que cierra con el piso vigente es la larga. Los 163 840 controles fabricados del Jacobiano medio respetaron el mayorante (máximo valor/cota 0,9790).

## Marcha causal

La frontera acreditada pasa de **28,5 a 28,625 de 40**. La primera fila donde hay un pase local y se cambia el dual termina en s=20,5 (la ventana de cribado de 96 empieza antes). En s=28,625, el exterior baja a 9,690674392e−5. En s=28,75 solo r≥160 vuelve a superar el límite, con 1,033991744e−4; el núcleo cumple con 9,097261388e−5. No cambia la extensión física del ensayo ni se ejecuta piloto.

**Relevo.** Localizar otra vez el máximo en s=28,75 con esta marcha y recuperar los pesos que lo dominan. Si el exceso sigue condicionado por E4 global, contrastar una norma de energía espacial más localizada como sexto presupuesto, sin quitar las cinco originales. Medir con historia fija si su menor soporte compensa el coste de las caras del peso y si cubre el máximo sin trasladar el fallo a otra celda. No repetir la malla angular de la cota ni restaurar vías descartadas. El piloto requiere todavía cruce atribuible conjunto de energía y carga por r60 y entrega útil.

Dos clones limpios reprodujeron ambos JSON byte por byte.

[Protocolo, reconstrucción y comandos](PROTOCOLO.md) · [Recibo](RECUPERACION.json)
