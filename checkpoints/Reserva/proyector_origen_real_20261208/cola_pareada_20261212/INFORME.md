# Reserva · Contraste firmado por pares del complemento libre

Base `db593dbc3483ec2ae288e7a568153dd2e893171b`. Un trabajador, sin nuevas evoluciones. El [balance corregido de B](../balance_B_corregido_20261212/INFORME.md) sigue vigente, sin doble cargo.

## Resultado

**La igualdad en vacío sigue indeterminada.** Se reproduce el adjunto y, más allá de esa réplica, se calcula por pares el contraste completo de ambos campos para un bloque finito inicial y se acota una parte infinita real de `1−W` que antes no estaba calculada: el cruce de masa de χ en `W₂−W₁`. No se obtiene aún la suma física desde τ=900 para el resto del complemento, ni una cota uniforme de todos los cortes.

Con q=32, Λ₁=2×10⁻²¹, Λ₂=6×10⁻¹⁸, el **contraste físico de ese cruce solamente** se encierra en **[8,79897×10⁻⁷, 1,58669×10⁻⁶] E·τ**. Después de la sustracción analítica, su residuo integrado queda en **±3,45225×10⁻⁷ E·τ**. Las transiciones de W₁ y W₂ quedan en τ≈1,6×10¹⁹ y τ≈5,33×10¹⁵. Este sector está dentro de 1−W₁. No se añade a 1−W₁ completo, no es una asignación de saldo y no cambia q ni Λ₁. El caso q=46 no se suma.

### Qué se auditó

- Los 30 miembros del adjunto y los 29 archivos de base pasan sus huellas; las 16 salidas coinciden desde las ocho partes. El prefijo usa 600 000 índices en el original y 984 000 en la adelantada, con medio estado de retoma y empalme único. Se corrige el reloj de la adelantada **por factor complejo antes de restar**, no trasladando el peso final. Se mantienen ambas hojas a cada signo temporal. Se comprueba el signo del salto de d, la primitiva y los cortes fraccionarios con la evidencia reproducida y con una reconstrucción separada.
- En la continuación exterior, el multiplicador de Laplace es el inverso exacto de `exp(t)/z−z−1/z+z exp(−t)`; se cotejó en el arco de masa, el centro y el alto, en ambas hojas. Para los observadores, primero se combina la imagen con la prolongación de la rama directa. La suma geométrica dentro de Laplace coincide en el solapamiento convergente; se mantiene su **continuación racional**, no se suma término a término en la hoja creciente. Para ángulo espacial real u fuera del borde, `|1−α exp(iu)|≥|sin u|` con α≥0; cerca del borde se conserva la separación radial con el polo en vez de extrapolar la cota central. Estos son controles de la construcción, no una certificación de todo el Green complejo ni de las constantes de todos los segmentos de W.
- Las columnas de `TERMINAL.json` se leen en `D=k∂k`. Las de d contienen la escala √x de la envolvente de esa derivada, no la derivada de una nueva variable d/√x. Para pasarlas a x, si x=θ(0)−θ(k) entonces `x/[k dx/dk]≤tan(k/2)/k<0,501` en el extremo: se integra `sin(k)/sin θ(k)`, con sin θ decreciente en k. En los empalmes k=7×10⁻⁷ (Φ) y k=9×10⁻⁷ (χ) resulta x≈4,90354×10⁻¹⁵ y 5,07043×10⁻¹⁵, en la zona plana. Se verificó la notación contra el [código histórico](../extremo_weyl_20261208/extremo.py). No se omiten la corrección regular del modo 3 ni su denominador derivado. No se adopta un derivado terminal como validación global del tramo deformado.
- Para el informe global de W, se preservan **condicionados** los límites del adjunto. No queda acreditada con una réplica la desigualdad uniforme del salto completo en todos sus contornos. El cálculo nuevo del cruce de masa de χ usa d en el eje real y la continuación del **perfil analítico**; no requiere deformar el Green completo del semieje. Así permite avanzar aun sin aceptar todo W.

### Suma por pares sobre ambos pulsos y campos

La reconstrucción puntual aplica la proyección a las dos caras, descuenta B, retira el modo regular de la retoma y divide por el determinante en cada hoja antes de tomar el salto. Se calcula la diferencia de productos como `conj(X_a−X_o)Y_a+conj(X_o)(Y_a−Y_o)`. Para las partes regulares, se agrupan por la diferencia angular y se aplica el núcleo temporal exacto **finito**; para las irregulares se usa su factorización de rango finito. Se suman ambas orientaciones de los cruces. El factor `1−s+s exp(−iφ)` se aplica a cada cara antes del producto. Se integran por separado las fracciones de inicio y fin con cuadratura exacta hasta grado tres. El método directo sobre las mismas trazas es sólo un control independiente de la suma.

Bloque **900,000125…900,127875**, en el reloj físico. El peso `W₁` en él queda por debajo de 10⁻⁵⁰⁷. En la malla más fina los resultados diagnósticos son:

| Campo | ΔE | ΔQ | ΔM centrado (E·τ) |
|---|---:|---:|---:|
| χ | +6,85416×10⁻²⁴ | 0 | +5,73595×10⁻²¹ |
| Φ | +3,82026×10⁻¹⁷ | +3,71521×10⁻¹⁷ | +3,19700×10⁻¹⁴ |

La discrepancia de momento entre los algoritmos sobre la misma señal muestreada es ≤5,13×10⁻¹⁹ E·τ. Sin embargo el total de la otra resolución es +2,14682×10⁻⁹ E·τ. No se usa la convergencia de los algoritmos como cota angular, ni se extrapola la ventana. [Ambas resoluciones y cantidades propias](evidencia/). Las energías y momentos de cada pulso permanecen separados para la comparación. La continuación por onda plana del Green puntual es diagnóstica, no una cota uniforme.

El núcleo infinito con q=32 sobre la diagonal tiene `K_M≈1,32×10³⁸`. Si se sustituyen densidades continuas por masas puntuales y se aplica ese núcleo al muestreo fino, **sólo su diagonal** en χ arroja 4,66×10¹⁸ E·τ. Es un artefacto de cuadratura, no flujo ni prueba de divergencia. La diagonal real no admite ese reemplazo a separación de malla (\gg Λ₁).

### Parte real de 1−W₁ y corrección aplicada

El anillo se expresa como una integral de ventanas con `Λ₁≤ℓ≤Λ₂`, sin recorrer el reloj. Empareja los coeficientes complejos de χ y suma el núcleo nativo con la copia central y las periódicas. Para acotar las fugas no se reemplaza el núcleo por el valor en t=0 a lo largo de todo el contorno. En el arco externo se integra primero el descenso t:

\[
\int_0^\infty t^{-1/2}[(\ell+t)^2+y^2]^{-(j+1)/2}\,dt
\le \frac{\pi}{\sqrt2}\left(\frac{j+1}{2}\right)^{-1/4} |y|^{-j-1/2}.
\]

Se obtiene de la escala `t=|y|v` y Bernoulli. En el arco cercano se integra la diferencia del logaritmo beta con la fase común y sus radios. Para el **residuo** se resta el coeficiente complejo fijo del perfil y se paga la diferencia entre el modelo discreto y su integral con los mismos pesos. Se conservan ambos extremos de la primitiva mediante la suma por partes, incluyendo las verticales de unión del perfil. El primer cribado fallaba al pasar Λ₂=6×10⁻¹⁸ con p≤7×10⁻⁸ (fuga ≈5,39×10⁻⁵ E·τ); no se retuvo esa cota como resultado físico.

Se comprobó un radio real mayor, p≤8×10⁻⁸. El guardarraíl nominal Q<1 no es una hipótesis física de la convolución: en un dominio la fórmula de variación da Q≤1,019565; se admite Q<1,03 y se utiliza **su valor intervalar real** en todos los márgenes. También se ajusta el chequeo auxiliar de la fase a 4×10⁻¹¹ (sin cambiar el resguardo conjunto 10⁻¹⁰ ya pagado). El perfil se acota con 320 en vez de 1000 en el término \(Y^{-5/2}n^{-3}\): cada vertical tiene diferencia de cúbicos ≤20(t/Y)², envolvente ≤1,001√(2/Y), y el fondo aporta <18√Y exp(−nY/2). Las dos verticales y el máximo de n³ exp(−nY/2) suman menos de 320. Esta alternativa, [recalculada en los dos dominios](evidencia/ANILLO_REFINADO.json), es la cifra del dictamen.

### Primer obstáculo para decidir lo restante

No falta sólo una cifra de referencia. Faltan **el residuo físico de 1−W₂** y las demás partidas de W₂−W₁ (autoaporte residual de χ y complemento Φ, con sus cruces). La alternativa ampliada ya pierde precisión a Λ₂=8×10⁻¹⁸: su fuga exterior crece a **6,9633×10⁻⁵ E·τ**, unas **10,65 veces** el margen. La cota central de continuación usada para el resto W₁ tampoco cubre sin más tiempos donde W₂ es grande: para bajar el corte a `n=0,2/Λ₂` conservando la misma constante, su amortiguamiento debería ser del orden de 3,72×10⁻¹⁵ por muestra en vez de 1,4×10⁻¹⁸. Es una insuficiencia de los mayorantes, no una medida de exceso.

Incluso el **subtotal condicionado** referencia integral + residuo candidato W₁ + residuo nuevo del cruce χ está en [5,75671×10⁻⁶, 7,50637×10⁻⁶] E·τ, sin las partidas faltantes, y cruza el margen compartido. No utilizarlo como `ΔM` del complemento. El control siguiente que evitaría repetir la fuga es resolver las **dos hojas exteriores para la diferencia de numeradores en el reloj común**, con una envolvente del salto completo y de la prolongación de los observadores en el tramo de unión. La integración por pares debe usar celdas de frecuencia o descensos complejos con residuo analítico, no picos discretos en la diagonal. Mantener un solapamiento finito con núcleo exacto y verificar sus dos extremos antes de promover el intervalo. La existencia del límite y la validez para cortes arbitrarios son requisitos distintos.

## Balance

Quedan ≈6,53662×10⁻⁶ E·τ compartidos. Se introduce y retira una sola vez la referencia analítica, que por sí sola no tiene significado físico. En el contraste final se usa exactamente `(M_a−M_o)/V_a−M_o(V_a−V_o)/(V_a V_o)` con M centrados y energías totales propias. No se suma un cambio parcial de centroide. Se conservan aparte modos, fuerza heredada entre 600 y 900, fuerza posterior, interferencias y error del lector. Umbrales: 2×10⁻⁸ E, 2×10⁻⁸ Q, 2×10⁻⁵ centroide. Línea 3 sin cargo nuevo; M2, donantes, piloto y automatización en pausa.

## Reproducción

```bash
bash reproducir.sh /ruta/copia-db593dbc /ruta/ocho-partes /ruta/salida-nueva
```

Se contrastan los datos del adjunto con sus huellas, los resultados con `SALIDAS.sha256` y el trabajo nuevo con [EVIDENCIA.sha256](EVIDENCIA.sha256). No se publican las retomas crudas ni las mallas espectrales temporales. [Recibo](RECIBO.json).
