# Dos formas de calcular la salida exterior

En las fórmulas siguientes la normalización de la columna puede elegirse a conveniencia. Se usan solo razones e integrales divididas por la misma columna. Todas las fuentes tienen soporte antes de 63000 y el observador derecho se sigue hasta infinito.

## 1. Expansión en inversas de j en las dos uniones

Para $\sin p>0.019$ en los ensayos se usa $\widetilde F_j=z^{j-J}P(J/j)$ y $P(0)=1$. En la ecuación de la sección 2 de METODO.md las vecinas de $t=J/j$ son $t/(1\pm t/J)$. Igualar los coeficientes en $t^2,\ldots,t^{n+1}$ determina sucesivamente los de P. El multiplicador del coeficiente de orden r en la identidad de orden $r+1$ es $r(z^{-1}-z)/J$. No se obtiene por diferencias numéricas.

En $|t|\le1000$ los dos argumentos vecinos tienen módulo <1016. Acotar el residuo por $H=6\sum|P_l|1016^l$ en la circunferencia y sumar la cola de Cauchy en $0\le t\le1$. La suma hacia atrás para $j\ge J$ tiene error a lo sumo

$$
 \frac{H J \exp[(e/(6J)+1/(2J^2))/\sin p]}
 {(1-1/1000)\,1000^{n+2}(n+1)\sin p}.
$$

Aquí se han usado $\sum_{l>J}(J/l)^{n+2}\le J/(n+1)$ y la iteración ordenada. En cotas.py se usan 18 y 20 órdenes y se para si falla el límite interno de resto.

Para la continuación de un peso geométrico $q=\rho z$, el término de grado cero suma $q/(1-q)$. Para $l>0$ la suma de $q^k[J/(J+k)]^l$, desde k=1, es la esperanza de $q/(\exp(X/J)-q)$ para X de ley gamma de forma l y tasa 1. El cociente en todo disco de radio $s/2$ alrededor del semieje positivo está acotado por $4/s$. Se obtiene comparando con $1-q e^{-u}$ real en u y usando $e^{s/2}-1\le0.65s$. En la expansión hasta orden $m-1$, la fórmula de resto integral sobre el segmento real da cota $(4/s)(2/(sJ))^m(l)_m$ antes de aplicar el coeficiente de P. Se incorpora también el error de la columna dividido por $1-|\rho|$. El programa adjunta los radios de los dos observadores por separado.

## 2. Fórmula que también cubre los límites del tramo regular

Para $s=\sin p\ge0.00009999$ y $J\ge64000$ se evita exigir $Js$ grande. Escribir

$$
 F_j=z^j[1+\int_0^\infty e^{-jt}g(t)\,dt],\qquad
 K(t)=\frac{1}{z^{-1}e^t+ze^{-t}-z-z^{-1}} .
$$

Con $C_b(t)=(e^{-bt}-1+bt)/b^2$, los inversos de Laplace en j de los dos coeficientes de la recurrencia son $a(t)=et/6-(2-e/3) C_{1/2}(t)/4$ y $d(t)=C_{3/2}(t)/2$. La ecuación es

$$
 g=K\,[a*(\delta_0+g)+z\,d*(\delta_0+e^{-t}g)].
$$

El símbolo estrella aquí representa convolución de Volterra. Como $|K(t)|\le1/(2st)$ en el eje real, la contracción en la norma con peso $e^{-Jt/2}$ y el término independiente están acotados por $b=(e/6+1.5/J)/(sJ)$. Esto usa $1/(t+v)\le1/t$ y $|C_\nu(t)|\le t^2/2$. En particular $b/(1-b)<0.13$. La solución normalizada es única. Para p complejo la misma factorización con los dos senos hiperbólicos da la contracción de METODO.md.

Se introduce $y=Jt$, $G(y)=g(y/J)/J$ y tres primitivas $H_0,H_1,H_2$ tales que

$$
 [J^2/K(y/J)]G=eH_0/6-(2-e/3)H_1/(4J)+zH_2/(2J),
$$
$$
 H_0''=G,\quad H_1'''=G-H_1''/(2J),\quad
 H_2'''=e^{-y/J}G-3H_2''/(2J).
$$

Todas parten en cero, con $H_0'(0)=H_1''(0)=H_2''(0)=1$ y $H_1'(0)=H_2'(0)=0$. Son las convoluciones anteriores por cambio de escala. En el primer intervalo se cancela el cero simple del multiplicador de G antes de dividir series. Las otras divisiones son por un término constante no nulo comprobado en el cálculo.

**Justificación del disco de Taylor de cada paso.** El primer intervalo es [0,1], con radio 3. Después se pasa de a a $5a/4$ en discos de radio $3a/4$, 24 veces. Sus puntos tienen $|y|<301$ y están en el sector $\Re y/|y|\ge\sqrt7/4$. Para un punto de ese sector y para todo su radio desde el origen,

$$
 |\sinh(y/(2J)\mp ip)|^2
 \ge (\Re y/(2J))^2+\max(s-|\Im y|/(2J),0)^2\ge 7s^2/16 .
$$

En el primer disco usar $s-3/(2J)>0.76s$ si $Js\ge6.39936$. En ambos casos $|\sinh(y/(2J))|\ge0.999|y|/(2J)$ por su serie. El núcleo $|K(y/J)|/J^2$ queda por debajo de $1.001/(2Js|y|\sqrt7/4)$. En los segmentos los términos fuente escalados están bajo $0.68|y|$ antes de convolución. En efecto $|e|\le4$ para p real, $|y|/J<0.00471$ y el núcleo de orden dos se acota por su serie absoluta. Incluyendo el factor $e^{-y/J}$ basta 0,69. La iteración ordenada en cada radio da $|G(y)|\le0.1e^{0.1|y|}$, con holomorfía también en cero por el cero común. Aplicar las mismas integrales a las primitivas y a sus derivadas hasta orden dos. Para los cocientes $q/(e^{y/J}-q)$, $q=\rho z$, usar $1/(e^{\Re y/J}-1)\le4J/a$ desde a=1, y $1/(s-3.001/J)$ en el primer disco. En los cálculos con $64000\le J\le80000$ resulta suficiente $10^{28}$ para todas las series usadas, incluidos los productos geométricos con G.

Se calcula hasta grado 180, con resto $1.5\cdot10^{28}/3^{181}$ por estado. Los momentos $W_n=\int_0^1 h_0 e^{-\alpha(a+h_0t)}t^n dt$ se suman en sentido descendente mediante $(n+1)W_n=h_0 e^{-\alpha(a+h_0)}+\alpha h_0 W_{n+1}$, con $h_0$ el largo del intervalo. Se inicia con $0\le W_N\le h_0e^{-\alpha a}/(N+1)$. Se usan $\alpha=1,1+1/J$. El error integrado de truncamiento por paso se protege por 60 veces el resto. La cola desde $a_f=(5/4)^{24}>211$ cuesta como máximo $0.13 e^{-a_f/2}$ en las columnas. En los cocientes geométricos se multiplica por $J/a_f$. Así

$$
 F_J/z^J=1+\int e^{-y}G(y)dy,\quad F_{J+1}/z^J=z[1+\int e^{-y-y/J}G(y)dy]
$$

y el sufijo desde $J+1$ de un peso de razón $\rho$, antes de dividir por $F_J/z^J$, es $q/(1-q)+\int e^{-y}G(y)q/(e^{y/J}-q)\,dy$. Se comprueba el Wronskiano $a_{J+1}\Im(\overline{F_J}F_{J+1})=s$ y se contrasta con la expansión anterior donde coinciden.

En laplace.py cada centro es un par de enteros a escala $2^{400}$ y el error un radio en norma uno. Un producto usa $r_v(\|w\|_1+r_w)+\|v\|_1r_w$. Se truncan las dos componentes y el radio con tres unidades de resguardo. El producto escalar redondea una sola vez al final. La inversión exige $4r<\|v\|_1$ y se protege por $8r/\|v\|_1^2$ además de ese redondeo. Las entradas no racionales y las envolventes finales se calculan con mpmath.iv.

## 3. Sustitución y precisión

abierto.c obtiene dos soluciones en binary128 y vuelve a sustituirlas. El residuo en norma uno se multiplica por $37/\sin p$ y por la masa de cada fuente. Se usa el modelo de redondeo al más próximo para las operaciones de GCC y libquadmath, con $u<10^{-34}$ y sin contracción de operaciones. El encierro de los parámetros de salida se suma en la última fila con el factor 2,01 por pasar de radios de componente a norma uno y por el enlace. Las coordenadas impresas y leídas tienen más decimales que binary128. El guardado de la conmutación del empalme en binary64 cuesta menos de $10^{-34}$ por el tamaño comprobado en control.py.

En la segunda sustitución el error de evaluar cada fila es menor de $300u$ por la suma en norma uno de la solución y una constante, ya sumadas las contribuciones vecinas. Los pesos antes de cancelación suman <0,01. Incluso $2\cdot 82010$ redondeos por peso y sus factores de escala caben en $3\,10^{-31}$. Las sumas no negativas llevan factor 1,001. El producto con cada columna lleva $3\,10^{-29}\sum |f_j|\|y_j\|_1+10^{-33}$, que cubre la preparación de la columna, la suma de hasta 63000 términos y el transporte decimal. Los subnormales descartados son despreciables frente al término absoluto. La precisión del proyector físico fuera de los coeficientes congelados no forma parte de este modelo.

Para el prefijo se usa la suma de Goertzel inversa sobre cada columna real. Con $c=(m^2+\lambda)h^2$, $b_j=(2-c)b_{j+1}-b_{j+2}+Y_j$, la suma es $b_0-e^{-i\theta}b_1$. Los datos y el producto se truncan a escala $2^{110}$ y c se redondea a $2^{126}$. Como $\sin\theta>0.000999$ y la masa es <20, por inducción con el propagador de seno se tiene $|b_j|<21000$. Se conservan 128 bits con signo en los acumuladores y se descompone el producto en partes de 64 bits sin desbordar. Cada defecto se propaga a la suma final con factor de módulo uno. El error es menor que $984000(2+21000/65536)2^{-110}$ más la preparación en binary128. Se usa $4\,10^{-27}$ por columna. El control directo de los dos centros emplea en su lugar sumas trigonométricas reiniciadas cada 128 filas, un Wronskiano y una columna regular.

precision.py usa centros espaciales en enteros a escala $2^{256}$. Una regular y dos particulares fijan las soluciones candidatas. Solo importa su sustitución. Los coeficientes se preparan por fórmulas racionales con errores de unas unidades de escala. La propagación de los pesos suma a lo sumo 82000 truncamientos por rama porque $|\rho|<1$. Con magnitudes de solución < $10^{10}$, menos de 82001 filas y los pesos congelados, $10^{-57}$ cubre los errores de escala en el residuo. Los productos con las fuentes se suman en enteros antes de reescalar y llevan $10^{-55}$ de resguardo. Para la fuente, incluso $10^5$ unidades por entrada cubren multiplicar el dato redondeado por $\mu x/1600$ con los campos archivados.

Por último se separa la dependencia del tercer modo. Para $T=1,K_1,K_1-\kappa$ su contribución es

$$
 \frac{\sigma e^{i\sigma600000\theta}}{\pi}
 [f_L\Im(TK_2/D)-f_R\Im(T/D)]
 \left[\frac{q_3}2+\frac{1000(v_3-i\sigma\omega q_3)}{B(1-\eta)}\right],
 \quad B=6400-\lambda+\delta_0,\quad \eta=(\delta_0-\delta)/B .
$$

Se conservan $1+\eta$ y se encierra el resto por $|\eta|^2/(1-|\eta|)$. Los símbolos $f_L,f_R,q_3,v_3,\delta$ son compartidos entre los nodos de cada caso y deben restituirse antes del producto. Para una ejecución por bloques se pueden integrar primero las funciones que multiplican los productos de esos símbolos y aplicar sus intervalos al final. En DEPENDENCIA.json se distingue el error local independiente del aporte compartido. Los radios independientes por sí solos nunca son el error total. No hay una línea libre nueva.
