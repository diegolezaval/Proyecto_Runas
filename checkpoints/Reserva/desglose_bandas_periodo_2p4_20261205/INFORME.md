# Paso 3 · cierre de la variante de período radial 2,4

**Variante cerrada.** La predicción lineal de descarga depende de la banda lateral lenta. La igualdad del presupuesto incidente quedó **indeterminada** y **no se demostró descarga selectiva del núcleo**. No se hicieron nuevas evoluciones para este desglose o su publicación.

[Desglose publicado en el chat, sin cambios](RESULTADO.json) · [Recibo de reproducción limpia](RECIBO.json) · [Código de postprocesado](desglosar.py)

Se separaron los cambios exactos de campos y velocidades iniciales en ajuste de portadora y bandas laterales lenta y rápida. Se conservó la fase del coseno referida a `r−120`, no al centro recalibrado, y se incluyó en la velocidad la derivada completa de la envolvente. Las tres partes se contrajeron con los covectores guardados de la ventaja cargada−gemela, y el valor nominal se sumó una sola vez.

| Ventaja lineal, s=200…240 | E en r40 | Q en r40 | E en r60 | Q en r60 |
|---|---:|---:|---:|---:|
| Ajuste de portadora | −1,16238e−11 | −1,16919e−11 | −9,60893e−13 | −1,38674e−12 |
| Banda lenta | +1,879332e−6 | +2,086437e−6 | +1,649265e−6 | +1,867501e−6 |
| Banda rápida | +2,06075e−12 | +2,13406e−12 | −4,75931e−12 | −4,56016e−12 |
| Total incluido el nominal | +1,881299e−6 | +2,088112e−6 | +1,684323e−6 | +1,901879e−6 |
| Sin banda lenta | +1,967184e−9 | +1,674388e−9 | +3,505779e−8 | +3,437768e−8 |

Sin la banda lenta, la ventaja lineal en r60 es solo **2,11 %** y **1,86 %** de los mínimos de E y Q. La resta es un diagnóstico del adjunto, no una preparación recalibrada. El cierre algebraico con la aplicación directa es ≤1,70e−21 en las cuatro lecturas; no es una cota física de la predicción no lineal.

La [medición en vacío](../vacio_modulacion_recalibrada_20261205/INFORME.md) no acreditó igualdad del presupuesto. La [validación de la frontera r50](../validacion_frontera_r50_20261205/INFORME.md) se detuvo antes de repetir el par. La variante no acredita descarga selectiva ni habilita la receptora. Corridas de vacío y donantes, refinamientos, segunda variación, piloto y automatización siguen en pausa.
