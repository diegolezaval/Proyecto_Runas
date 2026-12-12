# Cómo calcular lo pendiente sin integrar muestra a muestra

La comparación es adelantada menos original. La identidad exacta para el primer momento del autoaporte del complemento es
$$
 \Delta M=\mathcal S+\underbrace{(\Delta M_W-\mathcal S_W)}_{\mathcal R_W}
                  +\underbrace{(\Delta M_{1-W}-\mathcal S_{1-W})}_{\mathcal R_{1-W}}.
$$
Hay dos caminos equivalentes. Usar directamente BALANCE.json más el término real con $1-W$, o usar RESTA.json y calcular el último residuo. La segunda ruta facilita retirar una parte que crece logarítmicamente al prolongar el reloj. **No sumar ambas rutas.** La energía y la carga no llevan esta sustracción de momento.

## 1. Referencia sumada sin extrapolar el flujo

Se elige una constante fija $P_0=-2.73098\,10^{-10}+i\,3.2548\,10^{-11}$ próxima al coeficiente complejo de la diferencia en χ. La identidad anterior vale para cualquier elección. Sea
$$
 F=2C\gamma_\chi h^2\pi\omega_0,\quad
 f_s=1-s+s e^{-i\theta_0},\quad \alpha_s=c/h-s,\quad
 B(v)=\mathbb E_{x\sim\Gamma(1/2,1)}\frac{x}{x+iv}.
$$
Se define una sucesión escalar que ya incluye el paso de integración h
$$
 S_n(s)=-F|f_s|^2(1/n-\alpha_s/n^2)\Re[P_0 B(\delta n)]\quad(n\ge N).
$$
Su suma es $\mathcal S$. Equivale al producto de los dos perfiles de Laplace de masa del mismo signo, extendidos por definición a todos los tiempos. Para la fracción integrada $\int|f_s|^2ds=1-(1-\cos\theta_0)/3$, y la media de s con ese peso es $1/2$. Las fases de lanzamiento de los dos pulsos permanecen en la cuenta real.

Por integración en el tiempo continuo u,
$$
 \int_N^\infty B(\delta u)\frac{du}{u}=\mathbb E\log(1-i x/(\delta N)).
$$
La parte principal del segundo miembro es $-\gamma_{\rm Euler}-2\log2-\log(\delta N)-i\pi/2$. El resto queda bajo $(3\pi+2)\sqrt{\delta N/\pi}$ por la misma mayoración de logaritmo y arctangente de INTERFERENCIA.md. El código acota la constante de Euler con la suma armónica hasta 1000 y Euler–Maclaurin. Para el término del centro se usa $|1-B(v)|\le\sqrt{2\pi v}$, por integración de $v/\sqrt{x^2+v^2}\le\sqrt2v/(x+v)$ sin el factor exponencial. Reemplazar la integral centrada por $\alpha_s/N$ cuesta ≤$2|\alpha_s|\sqrt{2\pi\delta/N}$. El error de discretización es menor que $4/N$ usando $|B|\le1,\ |u\,dB/du|\le1$ en la integral del módulo de la derivada. Se comparan dos cuadraturas independientes del modelo en CONTROLES.json.

Para W, la integral continua desde 0 sin el centro da exactamente $\mathcal J$ de INTERFERENCIA.md. En efecto, al promediar el corte $X\sim\Gamma(q,\Lambda)$ se obtiene $\mathbb E\log(1-i x/(\delta X))$, y $x/(\Lambda X)$ tiene distribución beta de segunda especie con parámetros $1/2,q$. La variación total para sustituir la suma se acota con $5\,\mathbb E(1/X)$. El término del centro cuesta a lo sumo $2\cdot63210\,\mathbb E(1/X+1/X^2)$, y el tramo anterior a N se acota por $2(\Lambda N)^q/(q-1)!$ para la parte sin centro. Se conserva la misma $\mathcal J$ en el término físico y en la referencia, pagando $F|P_\Delta-P_0||\mathcal J|$, los resguardos de COLA y los otros autoaportes de BALANCE. Esto da el límite de $\mathcal R_W$.

Para $q=32$, la referencia integrada sola está entre $6.6287723$ y $6.6287738$ en unidades de $10^{-6}\ E\cdot\tau$. **Esta cantidad se introduce y retira por definición.** No prueba un exceso de la preparación. La comparación con los $6.53662\,10^{-6}$ compartidos solo indica que perder el signo del residuo podría impedir una decisión. Aun si $\mathcal R_{1-W}$ valiera cero, la envolvente restante cruzaría esa referencia. En caso de necesitar más precisión, la contribución más costosa en $\mathcal R_W$ es acotar por separado los autoaportes de $r,l$ en χ. También allí interesa restar antes de tomar módulos.

## 2. Núcleo exacto de la suma pendiente

Para dos nodos $i,j$ de amplitudes que incluyen el signo de la hoja, jacobiano, fase de lanzamiento y peso angular, usar $\mu=\overline{\varphi_i}-\varphi_j$ y $z=\exp(i\mu-\Lambda)$. Se admite ángulo complejo con $\Im\mu>-\Lambda$. Definir $T_j=\sum_{n\ge N}z^n(\Lambda n)^j/j!$. Desplazar un índice da
$$
 T_0=z^N/(1-z),\qquad
 T_j=\frac{z^N(\Lambda N)^j/j!+z\sum_{k=1}^j(\Lambda^k/k!)T_{j-k}}{1-z}.
$$
Así, para la parte complementaria
$$
 K=h\sum_{j=0}^{q-1} T_j,\qquad
 K_M(s)=(hs-c)K+(h^2/\Lambda)\sum_{j=1}^q jT_j .
$$
Se evalúa $1-z$ con expm1, incluso en coincidencia exacta de frecuencias. Un tramo entero $[N,B)$ se calcula restando los dos inicios. Los tramos de borde fraccionarios se calculan aparte. Para $f_i=1+s(e^{-i\varphi_i}-1)$, las dos integrales de $\bar f_i f_j$ y $s\bar f_i f_j$ son polinomios de grado a lo sumo tres. El producto usa la velocidad centrada nativa $-i\sin\varphi_j/h$.

En pareado.py, cada fila tiene el orden
$$
 (\varphi,\ L_o,\ R_o,\ L_a,\ R_a).
$$
Las dos preparaciones deben tener nodos comunes. Formar las dos hojas, aplicar la proyección y el complemento $1-\eta_B$, y multiplicar cada amplitud por su dato complejo de integración, incluido el desplazamiento de reloj. En E y M se usa $U=R-L$ y $V=-i\sin\varphi(R+L)/h$. En Q se usa L con R. La resta se hace como $\overline{x_a-x_o}y_a+\bar x_o(y_a-y_o)$ para cada pareja. Son necesarios los dos órdenes de los cruces y todos los signos. Si se usa el flujo directo en esos dos factores ya están incluidos los bordes de la identidad por partes.

Ejemplo de uso de la rutina de referencia, con filas de alta precisión construidas en la misma convención.

    import mpmath as mp
    from pareado import bloque
    mp.mp.dps = 100
    e, q, m = bloque(filas, 32, mp.mpf('2e-21'), N=900000,
                      sector='complementaria', fraccion=None, campo='chi')

La llamada integra la fracción completa del paso. Para acotar o contrastar el comienzo de un intervalo se admite una fracción fija, o un par de fracciones en orden creciente. El argumento fin es un índice excluido. El sector todo admite corte finito o caída estricta en el producto de los ángulos complejos. La serie infinita sin amortiguación en la diagonal real requiere un límite justificado por separado. La rutina de referencia usa alta precisión ordinaria. Debe envolverse la cuadratura para asignar errores, especialmente cuando se restan dos sumas de valores grandes.

## 3. Orden de cálculo para evitar una malla de $1/\Lambda$

La aplicación directa de la regla doble en la diagonal real tendría una anchura del orden de Λ. Dividir el tiempo antes de elegir nodos. La identidad vale para cada bloque. Se puede reservar un primer intervalo finito para una reconstrucción causal con error controlado y usar el núcleo a partir de su primer índice no cubierto. Hay que aplicar $1-W$ a ambos. Si se resta la referencia, usar el mismo inicio y el mismo final para ella.

En los dos arcos de masa con frecuencias de igual signo, una vez probada la deformación, parametrizar por los descensos positivos t y v de la fase. En las verticales puras $\mu=i(t+v)$. Para la parte de referencia de la sección 1, las densidades conjugadas dan el producto
$$
 P_0\,\sqrt{v/t}\,\frac{-it}{\delta-it}.
$$
Su integral, multiplicada por $-4C\gamma_\chi\omega_0 |f_s|^2K_M(s)$ y tomando parte real, reproduce exactamente la referencia complementaria. Se comprueba usando $\int_0^\infty\sqrt v e^{-nv}dv=\sqrt\pi/(2n^{3/2})$. El par de descensos puede escalarse con $r=t+v,\ w=t/r$, jacobiano r. La singularidad de la razón de raíces se integra con $w=\sin^2 u$. Restar la densidad dentro de la integral exige transformar ambas a **las mismas coordenadas** y mantener las extensiones sobrantes. Si las deformaciones no coinciden, utilizar el escalar de RESTA una sola vez después del emparejamiento.

Para el contorno en p de CONTORNO.md se usa el ángulo complejo exacto, con su pequeña parte real adicional. La diagonal de p no es la vertical exacta de θ. En esa diagonal se puede usar $\mu=\bar\varphi_i-\varphi_j$ directamente y dividir descensos geométricamente. No reemplazar la fase real por su límite de masa en las caras físicas.

Un control útil es reproducir $\mathcal R_W$ por el método de integración que se elija y exigir inclusión en ambos dominios estáticos. Otro es variar el instante de unión de la reconstrucción inicial y la integral, conservando ambos bordes. El acuerdo numérico de dos elecciones sirve para detectar errores. La decisión necesita cotas del error de cada una, incluso de las colas del observador y de los segmentos de unión.

## 4. Qué queda al terminar esta cuenta

Si se acreditan $1-W$ y W, reunir los contrastes firmados del complemento y las energías por pulso. Añadir el balance B corregido una vez. Llevar los denominadores propios hasta el final. Mantener aparte los modos restantes, la fuerza existente entre 600 y 900, las fuerzas posteriores y sus interferencias, y el error de lectura. La decisión de vacío necesita las tres tolerancias simultáneas. Un estimador grande solamente descarta ese estimador. Una cota superior que cruza la referencia deja el resultado indeterminado.
