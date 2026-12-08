# Regular con signo y primer momento del continuo terminal

**El continuo terminal aislado cabe en el presupuesto. El cruce completo con los modos sigue indeterminado.** Se parte de `58e76402` y de las retomas verificadas de τ=600, sin nuevas evoluciones M2 ni lineales.

| Primer momento terminal (cota absoluta, E·τ) | Original | Adelantada | Suma |
|---|---:|---:|---:|
| Continuo consigo mismo, incluida la primitiva y su borde | **1,11×10⁻⁹** | **1,47×10⁻⁹** | **2,58×10⁻⁹** |
| Dos productos oblicuos parciales del cruce modal próximo, para cualquier corte final | **3,76×10⁻⁸** | **4,24×10⁻⁸** | **8,00×10⁻⁸** |

La primera fila usa todo **0<x≤6×10⁻¹⁵** en ángulo temporal de Verlet. El localizador vale exactamente uno en ese intervalo y decrece suavemente hasta cero en 6,2×10⁻¹⁵. Así el corte artificial no introduce un salto de amplitud. El solapamiento se incluye en esta cota y debe tratarse como partición con el resto del continuo, no como otra entrada que se pueda duplicar.

## Qué cambió en la cota

La comprobación escrita se reprodujo de forma independiente: para el valor binario del peso largo, en todo k∈[0,10⁻⁶], obtuve **17,41984017316048… ≤ S ≤ 17,41985258561634…** y **|k∂ₖS|≤2,482492×10⁻⁵**. El caso decimal también queda dentro del intervalo pedido. Además, se encerró el brazo largo de la segunda solución independiente, necesario para el Green completo. Los resultados están en [LARGA.json](LARGA.json).

La mejora decisiva fue **combinar las dos caras, la fuente y el proyector antes de tomar módulos**. Se conserva el numerador firmado del regular en el collar, con su variación, y la misma amplitud de fuente para ambas caras. Separar los módulos de las caras hubiera perdido esa cancelación y dejado una cota de orden 5×10⁻³ E·τ. El prefijo, el brazo geométrico corto, el collar y la continuación de Weyl están incluidos en las dos hojas. [TERMINAL.json](TERMINAL.json) registra por pulso, campo y signo las amplitudes y sus cotas de derivada.

## Cruce con los modos y saldo

Para el paquete físico más próximo (raíz exterior −exp(−η), 0<η≤10⁻⁶), se acotó en cada banda diádica la masa modal ponderada mediante un control de Bessel de la solución regular. La segunda fila cubre **sólo** los productos que contienen d del continuo con X modal, y los que contienen la parte común analítica de X con d modal. Incluye el término oscilante del corte final de esos productos; no usa promedios ni reemplaza la suma ordinaria por la de Abel. [MODOS.json](MODOS.json) separa las dos contribuciones.

El término final que involucra **X del salto de Weyl** (incluida la parte correspondiente del borde de la primitiva B) sigue sin cota uniforme para cortes finales arbitrarios. La primera derivada sólo da allí una estimación con un logaritmo del corte. Tampoco están cubiertos los modos fuera del paquete anterior ni el cruce con el resto del continuo. No se demostró divergencia.

De los **6,74×10⁻⁶ E·τ compartidos**, las partidas ya acotadas reservan menos de **8,26×10⁻⁸ E·τ**. Quedan **≈6,66×10⁻⁶ E·τ de presupuesto por repartir** entre todos los términos restantes, **no** un margen acreditado para la fuerza futura. La fuerza posterior en Φ y χ, su interferencia, el resto de bandas, sus cruces y el error del lector siguen pendientes. No se calculó un centroide nuevo; cuando pueda cerrarse se empleará la energía de cada pulso por separado.

Los tres bloques 600…700, 700…800 y 800…900 se mantuvieron como contraste independiente de la contabilidad finita [archivo](CONTROL.json), no para ajustar estos límites. [Demostración y recintos](PRUEBA.md) · [Recibo](RECIBO.json). Las donantes, el piloto y la automatización siguen en pausa.
