# Extremo ordinario del cruce Weyl–modos próximos

**Las dos correcciones reproducen 2,57042010241×10⁻⁹ E·τ para el continuo terminal conjunto. El cruce todavía no queda certificado:** falta una segunda derivada angular uniforme del salto de Weyl. No se demostró divergencia.

Se parte de `63a48908` y de las dos retomas verificadas de τ=600, con un solo trabajador. En `geometria.py` se aplica `(-1)^j` al brazo izquierdo y al collar largos antes de contraerlos con el regular alternado. No cambia el signo ya incluido en la prolongación exterior. En `cap.py` se recupera exactamente la parte analítica de grado i con `(6400/λ)^(i+1)/6400`. Se recalcularon las dos hojas con el prefijo causal y el empalme registrado.

| Cota en E·τ (redondeada hacia arriba) | Original | Adelantada | Suma |
|---|---:|---:|---:|
| Continuo terminal consigo mismo, con el borde de su primitiva | 1,10756×10⁻⁹ | 1,46287×10⁻⁹ | 2,57043×10⁻⁹ |
| Nuevo cruce oblicuo de Weyl: términos sin el multiplicador de los cortes, sin la primitiva | 3,29×10⁻¹³ | 5,22×10⁻¹³ | 8,51×10⁻¹³ |
| Nuevo cruce de Weyl con modos próximos completo **si** A₂≤0,01 por pulso y campo (incluye ambos extremos y la primitiva) | 6,725×10⁻⁸ | 6,736×10⁻⁸ | 1,347×10⁻⁷ |
| Total ya acotado, incluyendo los dos productos oblicuos anteriores | 3,864×10⁻⁸ | 4,380×10⁻⁸ | 8,244×10⁻⁸ |

La cota condicional conjunta del cruce nuevo queda por debajo del objetivo de 3,34×10⁻⁷ E·τ. Los controles del núcleo ordinario abarcan ambos signos, ambos cortes y `Nb≈1, 2, 6, 12` con `Ng=0,88 y 1,04`. Son controles del cálculo de extremos, no una medición de la derivada del salto físico. Los bloques τ=600…700, 700…800 y 800…900 se mantienen independientes y no ajustan las constantes.

## Qué impide cerrar

Con la primera derivada, la estimación del extremo oblicuo aún contiene `h₁ log(Nb)`. Ningún factor finito de reducción de esa estimación resuelve por sí solo todos los cortes N. El primer término sin cota utilizable es el que deriva dos veces la condición saliente de Weyl en el producto compartido con la fuente, el proyector y el lector. No basta derivar el producto truncado de salida: la segunda derivada de la fase deja un sumando exterior que no es absolutamente sumable. El paso verificable es sumar dos veces por partes esa cola espacial en diferencias discretas y acotar los términos de borde al pasar al semieje; después hay que propagar la derivada del cociente y la de los demás factores en ambas hojas, sin perder la contracción firmada. La prueba de corte temporal no sustituye a ese cálculo espacial.

Para cumplir el objetivo 0,01 **después** de la ventana suave, basta que la suma de supremos de `|x² A''|` **antes** de aplicarla no exceda **0,00903777** (Φ original) ni **0,00847417** (Φ adelantada). Para χ basta **0,00999993** y **0,00999992**, respectivamente. La transición consume por sí sola, como cota, hasta 0,00096223 y 0,00152583 en Φ; el resto no está verificado. La sensibilidad del presupuesto conjunto está tabulada por campo y pulso en [EXTREMO.json](EXTREMO.json).

De los **6,74×10⁻⁶ E·τ compartidos**, quedan **6,65756×10⁻⁶ por asignar**. Si se acreditase la hipótesis A₂≤0,01 en ambos pulsos y campos, quedarían **6,52296×10⁻⁶**. Ninguna de esas cifras es una cota para la fuerza futura: faltan también los cruces restantes, las bandas complementarias y el error del lector. El paso 3, las donantes, el piloto y la automatización siguen en pausa. No hubo nuevas evoluciones M2 ni lineales.

[Derivación de las cotas](PRUEBA.md) · [Cotas del continuo](TERMINAL.json) · [Cruce y controles](EXTREMO.json) · [Recibo de reproducción limpia](RECIBO.json).
