# Presupuesto exterior en s=24,375

La auditoría reproduce las **195 filas** de la marcha ponderada y su primera fila no acreditada, con la misma entrada y los mismos cinco radios. La cota de r≥160 sigue en **1,067589e−4** frente al límite 1e−4. La garantía sigue en **s=24,25 de 40**. No se ha medido transferencia a la receptora.

| Banda | X | E | Realimentación en X | Realimentación en E | Realimentación de E con retardo <4 |
|---|---:|---:|---:|---:|---:|
| 60–160 | 0,02753030 | 0,01609455 | 72,53 % | 85,54 % | 75,02 % |
| ≥160 | 0,09724926 | 0,05691080 | 77,50 % | 88,11 % | 72,63 % |

En r≥160 el término prescrito explica el otro 11,89 % de E; el desplazamiento y los defectos son despreciables a esta escala. El mayor salto acumulado de la métrica firmada multiplica una emisión por 1,07555. Respecto del total con saltos, suprimirlos aritméticamente de la suma exterior reduciría E un 1,57 % y X un 2,67 %. No se suprimieron en la comparación. El 59,99 % de la realimentación acumulada en E exterior se recibió cuando el umbral ponderado fue la rama activa; el 22,65 % cuando fue la celular y el 17,37 % cuando fue la global. Son contribuciones de cotas, no medidas de trabajo físico.

## Presupuesto frente a conversión

La envolvente activa en el máximo de r=165,7125 usa una extensión interior de ocho unidades, α=0,25 y λ=0. Probar 35 pares en esa misma extensión y piso deja una cota de 1,067460e−4: **0,0120 % de mejora**, frente a 6,76 % de exceso sobre el límite. Con X y la E de la banda vecina fijos, la familia publicada requeriría ahorrar aproximadamente **0,00370533 de E exterior**. Quitar toda la emisión de realimentación de la última fila de ambas bandas deja 1,016069e−4: una intervención aislada en esa fila no alcanza bajo esta comparación.

| Emisiones con recorte uniforme hipotético de X y E | Solo ≥160 | Ambas bandas |
|---|---:|---:|
| Últimas 8 | 20,72 % | 20,15 % |
| Últimas 32 | 10,17 % | 9,89 % |
| Historia completa | 7,39 % | 7,19 % |

Estos porcentajes mantienen congelado todo lo demás y no constituyen reducciones demostradas. Afinar la realimentación en varias emisiones tiene una meta cuantitativa; densificar la misma forma, o concentrarse en defectos numéricos, no es la siguiente prioridad.

**Siguiente prueba del mismo contacto.** Comparar sobre las 32 emisiones más recientes, a igual caja, un techo conjunto que use simultáneamente los cinco X ya disponibles y el límite celular del resto integrado. Evaluar primero los ahorros en la historia congelada y comparar el mínimo de los techos ponderado y celular por separado con una cota que imponga ambas restricciones a la vez. Si se usa un dual numérico, verificar al alza todas las desigualdades por celda antes de usarlo en la marcha causal. No cambiar el Jacobiano físico, la dinámica M2, la corona, ni abrir piloto sin cruce conjunto atribuible en r=60 y entrega útil.

Para el cribado del resto integrado, hay un candidato analítico adicional. Si el error de celda está en la bola canónica de radio B, el incremento del Hessiano puramente trilineal, separado del centro y del término mixto, tiene norma ≤2|g|B/√3. Su integral sobre el segmento de error es ≤|g|B/√3. La matriz aislada tiene autovalores z y (z±√(z²+4‖v‖²))/2 antes de multiplicar por g. Hay que rederivar por separado la incertidumbre de la referencia y el resto mixto, y comparar la cota completa. No se puede restar este término de una cota que mezcla coeficientes dentro de un valor absoluto, ni inferir de él el ahorro de la tabla.

[Protocolo](PROTOCOLO.md) · [Resultado](resultado.json) · [Recibo](RECUPERACION.json)

Reproducción: `OPENBLAS_NUM_THREADS=1 python3 desglosar.py`. No modifica los ficheros de la marcha original.
