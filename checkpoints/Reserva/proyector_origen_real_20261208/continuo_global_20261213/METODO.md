# Reconstrucción global, controles y alcance

La comparación es adelantada menos original. Se distinguen tres objetos.

* El recálculo [en el arco interior](arco/INFORME.md) tiene sus propios radios, supuestos de aritmética y pruebas locales.
* [La integral en el extremo de masa](MASA.md) usa intervalos de la diferencia del salto. El corte en frecuencia en el primer factor no equivale a un recorte temporal.
* La reconstrucción de los dos arcos por mallas es un cálculo numérico del continuo en su conjunto. No se han extendido los radios de ninguno de los dos controles a la malla completa.

## 1. Ambas hojas y ambas preparaciones

Se reconstruye en la malla radial de volumen finito, con paso espacial 0,025, temporal $h=0.001$, $\lambda=6400\sin^2(p/2)$, $\theta=2\arcsin(h\sqrt{m^2+\lambda}/2)$, $\varphi=\pm\theta$ y medida angular positiva, para $m=1,100$. La velocidad centrada es $-i\sin\varphi/h$. Las dos celdas son 2399 y 2400. La normalización del salto por $2\pi i$ deja un factor común i que desaparece de los productos. Las partes real e imaginaria de Φ se tratan como fuentes distintas hasta formar el campo complejo. En χ se comprueba la anticonjugación entre signos.

La historia de caras se corrige con las dos proyecciones auxiliares del mismo reloj. Se verifica el empalme y se aplica una vez la corrección de posición en el índice 384000. Se toman 600000 o 984000 filas antes de la media muestra en τ=600. Se evalúa el polinomio trigonométrico de cada componente centrando primero el índice, con una FFT real en precisión extendida y 48 pesos cardinales simétricos. Se vuelve al reloj de la portadora con la fase compleja. El estado de retoma lleva $e^{i600000\varphi}$. Para el modo 3 se usan los centros de los intervalos de los coeficientes firmados y su ajuste regular en **las dos caras** antes de restar hojas. En ese cálculo global no se propagan todavía todos los radios de proyección.

La variable espacial del sistema es $(j+1/2)q_j$. El enlace es $a_j=1+1/(4j^2-1)$ y la diagonal es $2+1/(2x^2)-4\sin^2(p/2)(1+1/(12x^2))$, $x=j+1/2$. Se avanza una columna regular y dos particulares de observador. Se corrige en la fila J con la razón de salida $F_{J+1}/F_J$ y la continuación geométrica de los observadores. La solución particular no lleva una pared. En la recurrencia central se conservan partes bajas de las actualizaciones y se acumulan los doce productos por bloques. En $p<0.00065$ y $\pi-p<0.00065$ se interpola **la parte finita antes de dividir** en grado 88. En esos nodos se usa la ecuación de primeras diferencias en precisión extendida. Para el extremo superior se absorbe el factor alternante. En el inferior, para $j>0$, la diferencia de la diagonal estática y ambos enlaces se reduce exactamente a $-8/(D(D-4))$, $D=4x^2$.

La columna exterior se obtiene con la segunda construcción de [LAPLACE.md](arco/base/LAPLACE.md). Se avanza en la variable real $Jt$ con series de Taylor y se tabula en paneles geométricos. Se conserva la razón de continuación de cada observador después de combinar su imagen. La parte imaginaria de la razón de salida en el eje real se fija por el wronskiano conservado. Se guardan los defectos de corriente **antes** de imponer esa relación y después de interpolar sin corregir. Esa corrección no controla el error de la parte real. El cociente del lector se forma mediante diferencias divididas respecto de la raíz inferior. Se conservan la suma S y el residuo $d=L-\kappa R$ con $\kappa=1.00041675349113228307\ldots$ sin restar dos valores grandes después de dividir.

Se retira B con su ventana en distancia angular al extremo superior, entre $k=\pi-p=2.5\,10^{-5}$ y $5\,10^{-5}$. En el cálculo de fuerza se usa también el complemento en los dos factores. La evidencia previa sobre B cubre B libre con el continuo libre. Los cruces de B con fuerza son una partida distinta.

## 2. Suma en tiempo por transformación angular

Sea $U=R-L$, $S=R+L$, $V=\delta_t S$, $\alpha=(1-\kappa)/(1+\kappa)$ y $\eta_d=-2/(1+\kappa)$. Entonces $U=\alpha S+\eta_d d$. La parte con S se trata exactamente por diferencias. Para la fracción s de paso se escribe $B_n(s)=\Re(\overline{S_{n,s}}S_{n+1,s})$. Con $C=4\pi60^2\,40$ y $\gamma=1,1/2$ para Φ, χ, las contribuciones de esa parte desde N son

$$
 E_\alpha=-\frac{\alpha C\gamma}{2}\int_0^1 B_{N-1}(s)\,ds,\qquad
 M_\alpha=-\frac{\alpha C\gamma}{2}\int_0^1
 \left[(h(N+s)-c) B_{N-1}(s)+h\sum_{n\ge N}B_n(s)\right]ds .
$$

Se obtiene restando $B_{n-1}$ de $B_n$ antes de sumar. Para un intervalo finito se conservan ambos bordes restando las expresiones de inicio y fin. En un límite ordinario hace falta que el borde final ponderado desaparezca. La parte con d usa $\eta_d C\gamma h\Re(\bar d V)$ para E y el peso adicional $h(n+s)-c$ para M. La carga es $2Ch\Im(\bar d R)$ sólo en Φ.

La suma angular usa el núcleo y la derivada de [VALOR_PRINCIPAL.md](arco/VALOR_PRINCIPAL.md). Para $a=e^{i\varphi}$, $z=e^{i(\varphi-\psi)}$, $K=\pi\delta_{2\pi}+1/2+(i/2)\mathrm{PV}\cot((\varphi-\psi)/2)$ se tiene $zK=K-1$. De ahí, con los polinomios q y d del documento de referencia (aquí se llama $d_q$ al segundo),

$$
 qK=\frac{2+\cos\varphi}{3}K-(1/3+\bar a/6),\qquad
 d_q K=-i\,\frac{\sin\varphi}{6}K-\frac{\bar a-1}{12}.
$$

La derivada del primer factor se toma **antes** de introducir la fase de corte. Para la parte de momento con derivada se usa $ih\,\overline{F'}$ con $F'=dF/d\varphi$. Las dos orientaciones con la máscara interior llevan la derivada sobre la máscara y su factor. Al intercambiar L y R en la carga se cambia el signo. En la prueba de transposición global se deriva $V=-i\sin(\varphi) S/h$ en lugar del residuo. Se incluyen la derivada del seno y la de S. Se mantiene la misma primitiva para el término simétrico.

Se integran el término diagonal en una dimensión y el resto con dos reglas intercambiadas de Lobatto y Fejér sin nodos coincidentes. La diagonal continua tiene coeficiente π y se incluye una vez. La media de las dos reglas permite reunir el numerador antisimétrico del valor principal. La carga de las frecuencias distantes se agrupa para cada uno de los cuatro orígenes angulares, de forma que la distancia de dos frecuencias de masa no se calcula por sustracción de ángulos casi iguales. Si $u=\tan((\varphi-\varphi_*)/2)$, $v=\tan((\psi-\varphi_*)/2)$,

$$
 \frac{1+uv}{2(u-v)}=\frac{1+u^2}{2(u-v)}-\frac u2 .
$$

Un grupo de centro t se expande en $(v-t)/(u-t)$ únicamente cuando su módulo no supera el parámetro de aceptación. El resto relativo de la parte con polo, en aritmética exacta y **antes** de sumar con signo, es a lo sumo ese parámetro a la potencia del rango usado. No es el error relativo del contraste. Se comparan árboles y sumas directas en ARBOL.json. El control es una fracción de la suma absoluta de términos. La separación de vértices, la orientación de la derivada, el término diagonal y la integración temporal tienen controles distintos.

## 3. Qué significa el límite calculado

La malla principal aproxima la integral de la banda física con redondeo ordinario, cortando donde se pierden los extremos. No se atribuye una cola ordinaria al escalón que produciría truncar allí una densidad no nula. Como control se aplica una rampa cúbica de cero a uno en los primeros dos paneles y la inversa en los últimos dos, se extiende por cero y se repite con la derivada transpuesta. Para el interpolante continuo de soporte así cerrado y suave por tramos, los coeficientes son $O(n^{-2})$ y los productos admiten suma ordinaria con primer momento. Las derivadas unilaterales de los polinomios no tienen que coincidir. La discretización de esa integral sigue teniendo error. El control de fracciones quita de cada extremo un octavo de paso con cuadratura de Gauss de dos nodos exacta hasta grado tres, sobre la misma síntesis.

Faltan radios para la reconstrucción continua de la banda, en particular la prolongación compleja del Green y los observadores, estabilidad y redondeo de las recurrencias, interpolación de la historia y de los cocientes cerca de las raíces, cuadratura del núcleo, extremos omitidos y bordes ponderados. Variar J, el paso, la FFT, el grado y el agrupamiento a la vez sirve de prueba cruzada. No permite aislar la incertidumbre de cada uno. Para una estimación rigurosa del error de la malla sería necesario, por ejemplo, acotar en cada panel los residuos del resolvente y el error de derivada en los cocientes ya combinados y pasarlos por el núcleo simetrizado. Los resguardos de aritmética del cálculo interior en cuádruple precisión no se han trasladado a las rutinas vectorizadas.

## 4. La fuerza que se interrumpió al construir la parte libre

Para cada posición de la retoma se calculan $S_0$ con los [acoplamientos corregidos](https://github.com/diegolezaval/Proyecto_Runas/blob/bdce32ab225a529cc26f0bdb69a37ca7b94c39e4/checkpoints/Reserva/proyector_origen_real_20261208/separacion_ligado_real/correccion_fuerza/README.md) y $T_0=S'(q_0)v_0$. No se avanza la ecuación. En la variable de serie $z=e^{i\varphi}$ la semipatada inicial da media muestra de fuerza. Como identidad de series formales,

$$
 (1-z)^2\left(S_0/2+\sum_{j\ge1}z^j S_j\right)
 = (1-z^2)S_0/2 + zhT_0
 + z(S_1-S_0-hT_0)
 + \sum_{j\ge2}z^j(S_j-2S_{j-1}+S_{j-2}) .
$$

El índice cero de esta identidad corresponde a τ=600. Se comprueban 42 secuencias con aritmética racional. En la banda propagante, los dos primeros términos divididos por $(1-z)^2$ valen

$$
 \frac{i(\sin\varphi/h)S_0-T_0}{h(m^2+\lambda)} .
$$

Se aplica el Green espacial proyectado con el reloj de τ=600 y se recomputa la forma cuadrática completa, con el mismo complemento de B. La diferencia de la forma conjunta y las dos propias conserva **ambos** órdenes de interferencia. Es una sensibilidad a una separación algebraica de la fuerza. El uso de $T_0$ no sustituye la primera diferencia discreta. Si se prolongara aisladamente el valor más la pendiente, aparecería un polo auxiliar en $z=1$, fuera de la banda. La cancelación de las partes auxiliares y la contribución a los modos exigen conservar el resto. En particular, las fuerzas de 600 a 900 siguen teniendo una respuesta después del corte y deben intervenir junto con las posteriores. El intervalo $0\le s\le1$ en el control de sensibilidad sólo recorre la familia formal $X+sX_F$. No representa una hipótesis acerca de la amplitud de la fuerza desconocida.

## 5. Centroide y contabilidad

El archivo BALANCE.json combina como escenario el prefijo publicado hasta 899,999 con cada una de las dos colas propuestas desde 900. El paso intermedio, B y los demás términos se mantienen separados. Para cada pulso se usa $c+M_i/E_i$ con $c=63.209155810178025$ y energía total **propia**. Una perturbación de tamaño $e_i$ en energía y $m_i$ en momento modifica el cociente a lo sumo en

$$
 \frac{m_i+|M_i/E_i|e_i}{E_i-e_i}\qquad(e_i<E_i).
$$

El archivo indica qué suma de radios de M cabría si la energía fuese exacta o tuviese error individual a lo sumo $10^{-9}$. Son cálculos condicionales de precisión. El único criterio de aprobación sigue siendo $|\Delta|+$ incertidumbre total para los tres observables del prerregistro. No hay cambio del cargo de la línea 3.
