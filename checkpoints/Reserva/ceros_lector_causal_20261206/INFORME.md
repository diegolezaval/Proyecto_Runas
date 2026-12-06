# Reserva · los dos ceros del lector causal FV

**Dictamen: indeterminado.** Se reproducen los ceros y el aporte con fase de ambas historias. La parte modal no puede recibir una cota uniforme de primer momento con el lector actual: falta su excitación futura, su interferencia con la parte propagante y el error de pared. No se extendió la corrida ni se abrieron las donantes.

## Comprobación de los ceros

| Multiplicador espacial ρ | D |
|---|---:|
| −0,9999857 | −1,68894907×10⁻⁷ |
| −0,9999855 | +2,31901415×10⁻⁷ |

La raíz negativa es **−0,99998561572033784**. En la positiva se obtiene **1−ρ=1,95096858037809×10⁻¹²**. Se comprobó por inercia que hay exactamente un cero ligado real a cada lado en −1<ρ<0 y 0<ρ<1 para **este collar**, no para todo el semieje FV físico. Cada raíz espacial produce las dos frecuencias temporales nativas, tanto en Φ como en χ. No son inestabilidades exponenciales. [Protocolo](PROTOCOLO.md) · [Método](METODO.md).

## Qué fija la historia

La transformada usa las dos historias completas hasta τ900, fase anclada en ese instante, y la muestra inicial física. No incorpora como dato un paso futuro reconstruido. Ejemplos del numerador Z_R−K2 Z_L de Φ (convención temporal θ>0):

| Pulso | Raíz ρ negativa | Raíz ρ positiva |
|---|---:|---:|
| Original | +1,01488×10⁻¹⁰ + 6,29282×10⁻¹¹ i | −1,54412×10⁻⁹ + 5,56310×10⁻¹⁰ i |
| Adelantada | +4,80205×10⁻⁸ − 2,66272×10⁻⁹ i | +5,71448×10⁻¹⁰ − 5,64058×10⁻⁹ i |

[Coeficientes completos](POLOS.json) incluye también θ<0, χ, el residuo temporal correspondiente a cada numerador y lo que añade la continuación lineal de la retoma. La continuación se calculó resolviendo la suma unilateral FV en R1024, sin dar más pasos. Por ejemplo, en el cero negativo Φ de la adelantada, corta la amplitud de cara de ~6,91×10⁻¹⁵ (historia sola, signo temporal positivo) a ~4,28×10⁻²¹ (historia más continuación libre en R1024). Fue una cancelación compleja, no una cota física. Cambiar la terminación dio ~1,56×10⁻²⁰. Ambos resultados son condicionales y están sujetos al error numérico del resolvente.

Se calculó aparte el medio impulso no lineal exacto en la retoma y el funcional por el que la **fuerza futura** modificaría cada numerador. Por ejemplo, el medio impulso exterior de χ en la raíz positiva ya aporta −1,49×10⁻⁷ al numerador de cada pulso, antes del factor de residuo temporal. No es la proyección de toda la fuerza futura. [Desglose de fuerza y coeficiente de pared](FUERZA.json).

## Qué cambia al llevar los modos al flujo

Un modo espacial de K1 real no lleva carga propia. Su energía propia es una diferencia temporal: en el primer momento se conservan ambos extremos y el término de suma por partes. Con las dos frecuencias del mismo modo, el término de borde puede ser oscilatorio y crecer con el horizonte. Entre modos distintos se conservaron las dos contribuciones cruzadas de energía y la corriente cruzada de carga. Sobre las trazas se computó, además, **la interferencia de los polos con el resto del lector** en el flujo de cara. La reconstrucción de ese flujo cerró a menos de 7,6×10⁻¹⁸ por muestra. [Flujos, momentos y cruces](FLUJO.json).

| Comparación con y sin los polos del lector, hasta τ900 | Original | Adelantada |
|---|---:|---:|
| Momento energético que el lector con polos añade, incluidos los cruces | +9,94912×10⁻⁶ | +9,95732×10⁻⁶ |
| Cambio de centroide al sustraer los polos | −2,94338×10⁻⁵ | −2,94581×10⁻⁵ |

Casi todo ese momento es el **cruce**, no el flujo propio de los polos. En cada pulso se usó su propia energía, tanto antes como después de quitar los polos. Los cambios comunes se cancelan en gran parte en el contraste archivado: el centroide adelantada menos original pasó de −5,56963×10⁻⁸ a −7,99805×10⁻⁸, una variación de −2,42842×10⁻⁸. El contraste finito no certifica un centroide radiativo nuevo ni una cancelación futura. En los tres tramos 600–900, el mayor cambio de momento de la adelantada por los polos y la interferencia fue 1,98×10⁻¹¹; esa medición no se extrapola.

## Qué falta para decidir

Los márgenes siguen siendo ~1,63×10⁻⁸ E, 1,46×10⁻⁸ Q y 1,49×10⁻⁵ de centroide. Con el lector actual el término decisivo es el residuo de los polos excitado por la fuerza y por la terminación futuras, junto con su interferencia en el momento ponderado. La amplitud pequeña que fija la historia o la cancelación entre los dos centros ya leídos no basta para acotarlo. A esto se suma el resto propagante de la fuerza exterior y el error de representar el problema sin pared desde R1024.

La siguiente comprobación que puede distinguirlos, **no ejecutada**, es calibrar un lector causal que proyecte los modos ligados por separado. Su prueba ciega debe imponer retorno fuerte, entrada conocida del orden de los márgenes, modos ligados de fase conocida y fuerza exterior, y exigir que el lector recupere la entrada propagante y su momento sin perder el balance total ni modificar el prefijo. Las trazas actuales permiten contrastar cuánto cambia la lectura. Si se conserva el lector original, se necesita la proyección fase-resuelta de las fuerzas futuras sobre los funcionales de [FUERZA.json](FUERZA.json) y la señal de error de pared, con una cota de lo que siga después del último corte. Una corrida más larga con el mismo lector no sustituye ese control.

No se acredita igualdad ni desacuerdo del vacío. No se abrió la comprobación sobre donantes de τ240…540; quedan sin ejecutar la retención y la descarga. Piloto y automatización siguen en pausa. [Recibo](RECIBO.json).
