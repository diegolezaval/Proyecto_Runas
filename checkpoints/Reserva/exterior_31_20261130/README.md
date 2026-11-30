# Contacto interno · qué limita la banda exterior en s = 31

La auditoría de sólo lectura reproduce las **248 filas** de la marcha, con la misma entrada y los mismos radios. El punto exterior es **1,053275527 × 10⁻⁴**, un **5,33 %** por encima de 10⁻⁴. En su máximo (r = **253,5625**) la forma activa es E8. Hay **113 celdas** fuera de límite en el exterior; el rango entre la primera y la última va de r = 160,0125 a r = 254,5875. Eso no significa que todo ese intervalo falle.

| Cota individual en r = 253,5625 | Valor |
| --- | ---: |
| Banco previo | 1,198713839e−4 |
| E6 | 1,202032340e−4 |
| E7 | 1,219026067e−4 |
| E8 | 1,053275527e−4 |

E8 aporta la mayor sensibilidad **local** en esa celda, pero anularla en todas las fórmulas deja la cota global en **1,006107962 × 10⁻⁴**, todavía por encima del límite. Cambiar E6 o E7 por separado no modifica el máximo actual. Reducir sólo E4 necesita **0,02068162009**, el **19,33 %** de E4; se usa el valor comprometido (0,1069849240), no el provisional (0,1073754359).

La realimentación aporta **99,90 %** de E8 y **80,11 %** de E4. Si se reduce por igual la realimentación transportada de las cuatro energías, el umbral congelado es **12,68 %** en los últimos 8 pasos, **6,53 %** en 32 y **5,73 %** en 96. Reducir únicamente la realimentación de E4 en esas dos últimas ventanas exigiría **49,06 %** y **35,11 %** respectivamente. Estos porcentajes muestran cuánto hace falta, no que el recorte esté certificado.

El tramo validado sigue en **30,875 de 40**. La siguiente prueba debe verificar si una restricción espacial más fuerte recorta conjuntamente E4 y E8, o si formas localizadas distintas cubren las celdas que limitan cerca de r160 y r254. Verificar el máximo de toda la banda antes de instalar nada. No repetir el diagnóstico nuclear ni variar el modelo, los radios o los umbrales físicos. No se mide transferencia útil ni se habilita piloto.

[Protocolo](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
