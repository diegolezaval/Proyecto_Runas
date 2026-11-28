# Presupuesto del primer rechazo del núcleo

**La frontera se mantiene en s=24,875 de 40.** Se reprodujeron las 200 filas, incluido el rechazo de s=25. En todas ellas, el máximo del núcleo se alcanza en r=0,0125 con la restitución en cuadratura. En s=25 el mayorante puntual es 1,07563545e−4: D aporta 1,06071451e−4 y, en cuadratura, fase 1,49209447e−6 y carga 3,14543e−10. Eliminar sólo la restitución deja D por encima de 1e−4.

La rama de caras activa es γE₁ en todas las filas. Las caras explican el **92,34 % de D** y el 93,30 % de β en la asignación positiva de esta cota. La fase se inicia por techo de volumen en tres filas y por el coeficiente dual en las demás; Q siempre usa su integral.

| Fuente de E₁ en s=25 | Total | Fracción |
|---|---:|---:|
| Desplazamiento positivo Sx | 1,60449793e−4 | 68,95 % |
| Realimentación | 7,18754116e−5 | 30,88 % |
| Prescrita | 3,95454628e−7 | 0,17 % |
| Defectos de posición y velocidad | 6,26e−15 | Despreciable |

### Sensibilidad congelada

Ni borrar todas las caras de la última fila cierra: queda 1,00532721e−4. La reducción uniforme necesaria de caras en las últimas 32 filas es **8,38 %** con respuesta de fase o **8,47 %** con fase fija. Las 13 formas K+λI con piso uniforme no reducen ninguna de esas cotas; con el piso del menor autovalor por celda, el mejor resultado baja apenas a 1,07536705e−4. El techo por cajas de componentes tampoco mejora la rama activa.

En la primera celda (el máximo de toda la referencia), el cribado por emisiones indica que habría que ahorrar aproximadamente **17,19 % de Sx reciente** o **39,05 % de realimentación reciente**: para cada una de las últimas 32 filas de caras se recortan las 32 emisiones de la fuente considerada, sin cambiar los demás términos. Un recorte del 25 % en Sx proyecta 9,656329e−5 en esa celda. Los recortes son metas de diagnóstico, no ahorros demostrados ni una certificación espacial nueva.

## Método

La instrumentación no modifica el comparador. En cada fila recoge el estado entrante D, Q y fase, el trabajo directo y el mayorante espacial del núcleo. Si el trabajo directo activo usa la norma conjunta hypot(I,Z+C) de interior I, transición Z y caras C, las asignaciones positivas se calculan como I², Z(Z+C) y C(Z+C) divididos por esa norma, con el redondeo superior original. Su suma reproduce el término conjunto, pero no mide trabajos físicos separados. La carga y la fase conservan los reinicios debidos a mínimos no integrales.

La energía de transición 10–40 se reconcilia contra las cinco fuentes observadas en cada fila: fuerza prescrita, realimentación, desplazamiento positivo, defectos de posición y velocidad. Se aplican los núcleos causales y todo el producto de saltos de métrica posterior a cada emisión, incluido en los retardos tabulados. La fuerza prescrita se asigna por banda radial a partir de los cuadrados de la norma, no como si las fuentes fueran sumas lineales.

## Candidatos de la ventana de prueba

La calibración de `perfil.py` conserva exactamente las filas y columnas no nulas de [T,W]. Mide la norma de ese conmutador con el piso y el gradiente ya verificados, usando la misma desigualdad de Cholesky con margen. Una meseta de pendiente, unida por rampas suaves en ambos extremos, reduce la constante de caras sin mover el soporte. Con rampas de 0,20 se obtiene γ=0,09565943 (−16,56 %) y la curvatura máxima aumenta ×1,75; con rampas de 0,25, γ=0,10203625 (−11,00 %) y la curvatura aumenta ×1,56. Son controles geométricos, no una afirmación de ahorro sobre las fuentes reales: cambiar W obliga a recalcular el conmutador, las proyecciones, las cajas y los presupuestos. W es una ventana de la prueba, no un cambio de M2, de la geometría física ni de la corona.

**Siguiente prueba del mismo contacto.** Mantener W de entrada. Aplicar las cinco normas X simultáneas al techo celular de Sx, que ya tiene una implementación de dos bandas separadas, y medir su efecto en las últimas 32 filas a caja fija. Priorizar la rama que efectivamente se aplica, no sólo un techo inactivo. Pedir un ahorro comparable al objetivo de 17,19 % y verificar la cota completa con las cinco bandas antes de marchar. Si no hay margen matemático suficiente, contrastar por separado las ventanas de rampa 0,20 y 0,25, rearmando todos los términos afectados para no trasladar D o β de una ventana a otra. No modificar M2 ni corona; el piloto sigue pendiente del cruce conjunto atribuible por r60 y la entrega útil.

[Protocolo](PROTOCOLO.md) · [Resumen](resumen.json) · [Calibración de ventanas](perfil.json) · [Recibo e integridad](RECUPERACION.json)

Reproducción: ejecutar `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 desglosar.py`, luego `OPENBLAS_NUM_THREADS=1 python3 resumir.py` y `OPENBLAS_NUM_THREADS=1 python3 perfil.py`. Para recuperar la serie íntegra publicada: `cat resultado.json.gz.parte0{1,2,3} | gzip -dc > resultado.json`.
