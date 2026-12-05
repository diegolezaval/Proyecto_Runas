# Paso 3 · gradiente radial completo del pulso de carga

[Prerregistro](PRERREGISTRO.md) · [Resultado estructurado](RESULTADO.json) · [Recibo](RECIBO.json) · [Gradiente radial en CSV comprimido](GRADIENTE.csv.gz)

**Cerrado: los techos separados pasan, pero ninguna forma suave común alcanza el objetivo.** Se estudia la envolvente incidente real alrededor de 0,010 en el soporte original; la lectura lenta en χ queda fija.

| Observable | Nominal cargada−gemela | Mejora máxima relajada | Techo afín | Margen numérico |
|---|---:|---:|---:|---:|
| E en r=40 | +1.97674685e-09 | 2.42435262e-06 | 2.42632936e-06 | 1.00000000e-10 |
| Q en r=40 | +1.68394559e-09 | 2.69145921e-06 | 2.69314316e-06 | 1.00000000e-10 |
| E en r=60 | +3.50635114e-08 | 2.11215739e-06 | 2.14722091e-06 | 1.00000000e-10 |
| Q en r=60 | +3.43836292e-08 | 2.39344022e-06 | 2.42782385e-06 | 1.00000000e-10 |

En r=60, **incluyendo** el margen numérico, los techos representan **129 %** y **131.4 %** de sus mínimos. Se calculó un techo diferente para cada observable y se relajó incluso la suavidad del prerregistro. No se está atribuyendo a una misma forma la suma de los dos óptimos.

La salida propia nominal de la cargada en r=60 es +4.93349427e-06 E / +5.47873764e-06 Q. En el diferencial nominal, la corona cambia -3.30867181e-08 E / -3.26997622e-08 Q; el flujo diferencial por r40 es +1.97674685e-09 E / +1.68394559e-09 Q. El máximo cierre de D40−D60 con el cambio de inventario de la corona es 2.629e-12. Este cierre verifica la contabilidad, no el error de propagación ni el origen de una descarga nueva.

## Cotejo y método

- Cargada encendida y apagada: 241 observaciones originales por rama de flujos, inventarios y trabajo reproducidas exactamente. Empalmes de carga y espera a τ240, 260, 280 y 300 idénticos a sus estados R512 guardados. Cada bloque reconstituido verifica los seis arreglos en el punto siguiente. Se conservan los controles on/off publicados de la gemela histórica, que no depende de la forma de carga. Se descuenta el trabajo firmado de cada rama en E, nunca en Q.
- Se resta el adjunto on−off en τ300 y se propaga el saldo una sola vez por la espera y la carga. Máxima diferencia de las dos sensibilidades previas en el empalme: 9.694e-21. Al retroceder hasta el pulso: 7.271e-18, comparando las direcciones continuas de la publicación. La representación centrada de la pendiente de una forma tabulada difiere a lo sumo en 5.764e-19 sobre esas dos direcciones.
- El adjunto en vacío conserva los tres observables: E=0.338017024570113, Q=0.105557514444582, llegada=63.209155810178. Máximo desacuerdo del jacobiano publicado: 1.184e-11. Los ajustes compensatorios (log-amplitud, log-frecuencia, centro) también cierran: 2.494e-13 máximo. La proyección se hace en todo el soporte FV, no solo en las direcciones x² y x³.

Con la suavidad y el límite del 5 % restablecidos, el mejor perfil conjunto en r60 llega a 8.03473 % como mínimo entre los canales y la salida propia; el techo dual con margen es **8.04074 %**. El óptimo lineal da D60 = +1.35767457e-07 E / +1.48451785e-07 Q, y mantiene la salida propia por encima de ambos mínimos (Yc = +5.03419822e-06 E / +5.59280579e-06 Q). En ese perfil, D40 = +1.17044134e-07 E / +1.29432962e-07 Q y el cambio de corona inferido por balance es -1.87232763e-08 E / -1.90189013e-08 Q. Si adicionalmente se exige que el diferencial que sale del núcleo alcance los mínimos por sí mismo, la fracción conjunta baja a 7.01609 %. El soporte de la cota dual corrige el residuo en los coeficientes usando el límite del 5 %. No se interpreta el perfil óptimo subumbral como propuesta de ensayo. No se ejecutó ninguna forma nueva. Se trata de un techo de primer orden, no un límite de la respuesta no lineal, de otras familias de pulsos ni una validación con 3U. La receptora, el piloto y la automatización siguen en pausa.

## Coste y reproducción

Adquisición: **24.14 min** con un solo trabajador. Las fases medidas (incluidas relecturas de los bloques) constan en el recibo. Postprocesado desde copia limpia: **0.62 s**, con resultado y gradiente byte a byte; no se repitió la adquisición. Los campos y checkpoints crudos quedan locales. El recibo fija las huellas de los covectores y los productos.

`computar.py RAIZ_REPO FUENTES_FORMA DATOS_EXPLORACION DATOS_FORMA DATOS_ESPACIAL ADQUISICION` documenta la adquisición única; `analizar.py ADQUISICION/COVECTORES.npz SALIDA` reproduce el cribado sin nuevas evoluciones.

