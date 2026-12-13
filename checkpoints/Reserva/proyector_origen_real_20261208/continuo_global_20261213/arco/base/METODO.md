# Del problema abierto a una envolvente entre nodos

Propuesta para revisión independiente sobre la base 78836831. Estos argumentos, en especial los de continuación compleja y redondeo, forman parte del resultado que se debe auditar. Los programas comprueban las desigualdades numéricas y las sustituciones indicadas. No son un verificador formal de la demostración.

## 1. Qué objeto se interpola

Se adopta el lector congelado y las unidades de METODO.md del balance corregido de B y de diagnostico.py de cola_pareada. En las coordenadas sin fantasma

$$
x_j=j+1/2,\quad \mu_j=1+1/(12x_j^2),\quad a_j=1+1/(4j^2-1),\quad b_j=2+1/(2x_j^2)
$$

para $j>0$ y con $a_0=0$, $b_0=4$. En cada columna real de la retoma se resuelve para $X=xq$

$$
 -a_jX_{j-1}+(b_j-e\mu_j)X_j-a_{j+1}X_{j+1}=\mu_jx_j f_j/1600,\qquad
 e=4\sin^2(p/2),\quad \lambda=1600e .
$$

La fila cero recupera $q_1/q_0=1-e/3$ sin fuente. El Green es simétrico por transposición simple. Sean $F_j$ las soluciones salientes con $F_j\sim z^j$, $z=e^{\pm ip}$. Eliminar $j>J$ cambia la última diagonal en $-a_{J+1}F_{J+1}/F_J$. En la ecuación transpuesta de cada observador se añade en J el término $\sum_{l>J}O_l F_l/F_J$. Así bastan dos soluciones complejas y sus productos con las doce columnas reales. La segunda hoja conjuga únicamente los coeficientes espaciales.

Los dos observadores son delta de cara dividida por $x_j$ menos las dos proyecciones congeladas. Para cada vector modal v, norma N y razón real $\rho$ se usan $l=c_Lv_0/(2240.5N)$ y $r=c_Rv_{239}/(2479.5N)$ con los dos coeficientes de borde de modos.py. La proyección tiene peso $l\rho^{2240-j}$ en la izquierda, $v_{j-2240}w_{j-2240}/(Nx_j)$ en el collar y $r\rho^{j-2479}$ a la derecha. En los tres tramos se resta la imagen $l\rho^{2241+j}$. Es esencial conservarla. Desde 2480 el coeficiente combinado es $(r\rho-l\rho^{4721})\rho^{j-2480}$. Se multiplica por el valor del vector en 159 o 160. CONTROL.json comprueba masa de cada observador <0,0021 aun sin usar cancelaciones, de las seis fuentes de cada pulso <1,031 en la ecuación escalada y del prefijo proyectado <17,39.

Con $h=0.001$, $m=1,100$, $\theta=2\arcsin(h\sqrt{m^2+\lambda}/2)$ y $\omega=\sin(\theta)/h$, la parte de retoma en cada cara antes de la corrección es $Y_{\rm final}/2+1000(G_v-i\sigma\omega G_q)$. Se resta de ella

$$
 f_{\rm cara}\left[q_3/2+\frac{1000(v_3-i\sigma\omega q_3)}{6400+\delta-\lambda}\right].
$$

La retoma completa lleva $\exp(i\sigma600000\theta)$. La historia de 600000 o 984000 filas termina antes de la media fila. Se aplica el salto de posición del empalme adelantado una vez en 384000. Al prefijo adelantado se le aplica $\exp(-i\sigma384000\theta)$ tras la suma nativa. Las dos componentes de Φ se combinan como campo complejo en ambas hojas.

Las columnas del collar se propagan desde ambos lados según la sección 4 del balance corregido. Escribiendo $D=1-K_1K_2$ y $Z$ para las caras completas, el vector archivado es

$$
 (R,L,d)=\frac{\sigma}{2\pi i}\sum_{\ell=\pm1}\ell
 (1,K_{1,\ell},K_{1,\ell}-\kappa)
 \frac{Z_{R,\ell}-K_{2,\ell} Z_{L,\ell}}{D_\ell}.
$$

Aquí $\kappa$ es $K_1$ en el polo inferior, encerrado por los signos de D en dos reales a $10^{-28}$ del centro de cotas.py. La derivada de $K_1$ respecto de la razón está por debajo de 10 en ese entorno por el control del collar de la sección 3. Este d no es el de una base con multiplicador dependiente de la frecuencia.

**Convención de fase.** Con el divisor $2\pi i$ de la base, la densidad guardada de χ es anticonjugada. Multiplicar por $i$ para volver a la serie temporal física con síntesis $e^{-in\varphi}$, $\varphi=\sigma\theta$. En efecto, para un oscilador escalar real el salto normalizado del resolvente es una delta en $\lambda$. El jacobiano es $2\omega/h$ y los dos coeficientes de la convención guardada son $\sigma(v-i\sigma\omega q)/(2\omega)$. Al devolver el factor i se recuperan q y v por la diferencia central. Se prueba en control.py y se contrasta la simetría de χ en verificar.py. La fase común se cancela en $\overline U V$ y $\overline L R$. Al cruzar con una fuerza o un modo en otra convención hay que llevar ambos factores a la misma fase. Esta observación por sí sola no cambia los autoaportes publicados.

## 2. Control del eje real

La recurrencia de las columnas exteriores se escribe

$$
 F_{j-1}-2\cos p F_j+F_{j+1}=A_jF_j+D_jF_{j+1},\quad
 A_j=e/(6j^2)-(2-e/3)/(4j^2x_j),\quad D_j=1/[j^2(2j+3)].
$$

Para $s=\sin p$ real positivo, la serie ordenada de Volterra se controla con $\min(l-j,1/s)$ y $|A_l|+|D_l|\le e/(6l^2)+1/l^3$. El Wronskiano saliente y entrante tiene módulo $2s$. La solución regular real tiene coeficientes conjugados, de modo que $|G_{ij}|\le E_i E_j/s$ cuando $|F_j|\le E_j$. Hasta $p=0.5$ usamos 6 en cero y $\exp(1.086/j)$ en j positivo. Hasta 2.5 también sirven $\exp(2.005/j)$ y en cero $0.75[(20/9)E_1+(16/15)E_2]<15$ por la fila 1.

Una mejora que se usa en la segunda malla vale en todo $p\ge0.5$. Introducir $v_j=(-1)^j\sqrt{\mu_j} F_j$, $\alpha_j=(1-1/(3j^2)+1/(9j^4))^{-1/2}$ y $c_j=-\cos p-1/[2(3j^2+3j+1)]$. La transferencia de $(X,Y)=(v_j,\alpha_{j+1}v_{j+1})$ a $((2c_j X-Y)/\alpha_j,\alpha_j X)$ conserva

$$
 |X|^2+\frac{|Y-c_j X|^2}{\alpha_j^2-c_j^2}.
$$

Al ir hacia el origen, $\alpha$ aumenta y c baja. Si $c_1\ge0$, el coste en norma de cambiar los parámetros entre dos transferencias está por debajo de $1+(c_{j+1}-c_j)/\sqrt{1-c_j^2}$. La suma de los incrementos queda bajo $\arcsin c_\infty-\arcsin c_1\le\arccos(13/14)$. Si $c_1<0$, todos los c tienen módulo <0,95. Se usa la norma con $Y-c_{j+1}X$ primero y el cambio de denominador por separado. Para explicitar este último caso, $\alpha_j^2-\alpha_{j+1}^2\ge2(c_{j+1}-c_j)$ para $j\ge1$. Con $t=j-1$ la diferencia entre ambos miembros vale $3(9t^2+19t+5)/[(3t^2+3t+1)(3t^2+9t+7)(3t^2+15t+19)]$ por sustitución. Por ello el denominador aumenta también cuando c es negativo. Basta $\exp(1/(14\sqrt{1-0.95^2}))$. La norma en infinito es $\sqrt 2$. Se obtiene $E_j<2.07$ hasta la fila 0. Así 37/s sirve para cada entrada del Green real en todas las evaluaciones de los dos programas. Las dos $\alpha$ y a de las distintas coordenadas no son intercambiables.

## 3. Discos que cubren las dos hojas

Sea $u\in[10^{-4},\pi-10^{-4}]$, $s=\sin u$. Fijar el índice auxiliar $c_*=\max(c_{\min},\lceil3/s\rceil)$ en cada disco. La fórmula de Laplace de LAPLACE.md vale para $|p-u|\le s/8$. Allí $|K(t)|\le1/(1.74st)$, $|z|\le1.14$, $|e|\le4.04$. Los núcleos fuente tienen mayorante $b t+b_1 t^2$ con $b=4.04/6$, $b_1=0.72$. En la norma $L^1(e^{-c_*t}dt)$ se obtiene

$$
 m_*=\frac{b+b_1/c_*}{1.74s c_*},\qquad d_*=\frac{b+2b_1/c_*}{1.74s c_*^2}.
$$

El término libre y la contracción se acotan por $m_*$. En la diferencia de índices se gana $1-e^{-t}\le t$ y se usa $d_*$. Por tanto $|F_j/z^j-1|\le m_* /(1-m_*)$ para $j\ge c_*$ y $|F_{c_*+1}/F_{c_*}-z|\le1.14 d_* /(1-2m_*)$. Cauchy con radio adicional $0.1s$ acota la derivada del cociente por 2 en los discos pequeños. Esto continúa la razón exterior, incluso en la hoja creciente.

Se usan dos variantes. Para la primera $c_{\min}=64$ y $r=\min(0.00055,0.018s)$. Para la segunda $c_{\min}=16$ y $r=\min(0.002,0.018s)$. Si $|p-u|\le r$, al perturbar el bloque hasta $c_*$ la serie del resolvente, en las envolventes reales anteriores, tiene razón acotada por

$$
 2.04r\sum_{j\le c_*}\mu_j E_j^2+\frac{1.001\cdot2\cdot0.018}{(1-m_*)^2}.
$$

En el segundo término usar en el último índice la envolvente de Laplace real, reduciendo allí la anterior si hiciera falta. Para el primer plan se usa $5(c_*+1)$ en los extremos y 550 en el centro con $c_*=64$. Para el otro se aísla el comienzo de la suma baja en 0, 1 y 2 y se usa $5(c_*+1)$ desde $p=0.5$. Se aprovecha $r(c_*+1)\le\max(r(c_{\min}+1),3\cdot0.018+2r)$. Las contracciones calculadas son menores que 0,665 y 0,641.

Para prolongar hasta cualquier índice, si solo $j>c_*$ se multiplica $G_{i,c_*}$ por $F_j^+/F_{c_*}^+$. Si ambos superan $c_*$, se añade al producto de dos razones por $G_{c_*,c_*}$ el Green de Dirichlet

$$
 \frac{\pm1}{2i\sin p}
 \left(F^-_{\min(i,j)}-\frac{F^-_{c_*}}{F^+_{c_*}} F^+_{\min(i,j)}\right)F^+_{\max(i,j)}.
$$

El signo depende del orden del Wronskiano. Solo se usa su módulo en este paso. La identidad pasa a los discos por continuación. En la primera variante da $2000\exp(r(i+j))/s$. Para los observadores después de 64000 usar dentro de la representación de Laplace el cociente $q e^{-t}/(1-qe^{-t})$, $q=\rho z$, en lugar de prolongar la serie divergente. En el eje, el denominador es al menos $\max(1-|\rho|,s)$. El cambio al pasar al disco es a lo sumo $1.003r$. La suma se controla por dos veces la masa geométrica real, con el factor de crecimiento de la columna en 64000.

En el collar se repite Volterra finita de la base en el disco de radio 0,0015 o 0,004. Tras normalizar por la potencia libre, el costo de la propagación de n pasos se acota por $\exp(\mu n(n+1)e^{2nR}/2)$ con $\mu=0.669/2240^2$ o $0.674/2240^2$ y $R$ el radio mayor. La primera diferencia usa $n\mu e^{2nR}$ en lugar de la suma triangular. Dividir por dos menos el mayorante y restituir la razón radial da los límites de discos.py y acelerar.py para $|K_i-z|$. Cauchy acota $|D'|<3.2$. Como $|1/D(u)|\le0.505/s$ por la corriente conservada de la base, $|1/D(p)|<0.53/s$. No se retiene un polo aislado en el salto.

La variación de e es a lo sumo $2.04sr$. Tanto $e(u)$ como $4-e(u)$ son al menos $s^2$. El control relativo de $\omega^2=(m^2+\lambda)(1-(m^2+\lambda)h^2/4)$ da variación relativa de $\theta'=1.6\sin p/\omega$ menor de 0,05 y $|\theta'|<0.043$. La distancia al polo superior queda por encima de su separación $\delta$. La rama inversa centrada contiene el disco de radio $0.95\theta'(u)r$ por comparación con la parte lineal en la circunferencia.

## 4. Dos opciones de interpolación

En la primera, las fuentes terminan antes de 63000, los sufijos se suman desde 64000 y las fases del reloj común cuestan a lo sumo $600000\cdot0.043$ en el exponente. Con las masas de CONTROL.json, los multiplicadores de velocidad y las dos hojas, para cada R, L y d basta $10^{15}\exp(154000r)/s^2<10^{60}$. La malla de DISCOS.json está definida en discos.py. La semianchura relativa H/r es menor de 0,395. Cabe una elipse de Bernstein de parámetro 4, también en la variable angular usando la inversa. Los paneles de control en $0.02,\pi-0.02$ tienen $H=0.000012$, elipse 48 y grado 64.

Para el segundo plan se separa antes de interpolar la fase de retoma $\exp(i\sigma600000\theta)$ y se restituye en cada factor. Para evitar pagar dos veces el alcance de las fuentes, sea $d_*=\max(c_*,2479)$, aquí un índice. Para ambos índices mayores que $c_*$ escribir el Green como $A F_i^+F_j^++B F^-_{\min} F^+_{\max}$, con $|A|\le190/s$ y $|B|\le1/(1.96s)$ por la fórmula anterior. Si $j>d_*$, en el segundo producto la suma de observador para $i>d_*$ se hace exactamente como

$$
 F_j^+\sum_{i>d_*}O_i F_i^-
 -F_j^+\sum_{i>j}O_i F_i^-
 +F_j^-\sum_{i>j}O_i F_i^+ .
$$

En los dos últimos términos se cancelan las potencias de z en j antes de mayorar. Cada sufijo se continúa por el mismo cociente de Laplace. Para $j\le d_*$ la suma exterior ya es separable. El resto finito cuesta $\exp(r(d_*+j))$. Con la masa del observador se obtiene $4000\exp(r(2479+j))/s$ como cota de la columna observada. Tras modular, los prefijos tienen índices de módulo a lo sumo 984000. Basta $10^{15}\exp(66000r)/s^2$.

PLAN.json fija paneles largos en p. Se toma $s$ mínimo del panel y semieje menor $R=0.999\min(0.002,0.018s)$. Cada punto de la elipse dista del segmento real a lo sumo R, también en las tapas. La unión de discos cubre así la elipse completa y $\rho=R/H+\sqrt{1+(R/H)^2}$. Los extremos matemáticos se regeneran con partition(), sin usar como nuevos nodos los decimales redondeados del informe.

Para grado n y máximo M en la elipse, el resto de interpolación en $t\in[-1,1]$ se acota por $4M\sum_{j>n}\rho^{-j}$ y su derivada por $4M\sum_{j>n} j^2\rho^{-j}$. Esto incluye el alias de los polinomios de Chebyshev en Lobatto. Para derivar respecto del ángulo dividir por la cota inferior de $H\theta'$, y al restituir el portador añadir $600000$ por el error de valor. Los 351693 nodos son un plan, con extremos compartidos. La versión reducida de CONTROL.json usa 33 muestras reales por unión con este mismo argumento y contrasta las demás.

En la cuenta ideal los errores se anulan en las juntas. Admiten derivada débil en $L^2$ aun extendidos por cero. Como cota deliberadamente holgada de cada norma de cara completa basta $10^{30}$. En el eje desde $10^{-8}$ hasta $\pi-10^{-4}$ usar $37/s$, $0.505/s$, las masas ya señaladas y $\omega<130$. Entre cero y $10^{-8}$ usar el límite de masa de la sección 3 de la base, $|G|<8\,10^5$. En este tramo $1/|D|<10^{12}$ por el cero inferior encerrado en cotas.py. En efecto el error de la derivada de D respecto a la de $1-z^2$ es menor de 0,8 por Cauchy sobre las desviaciones del collar en radio 0,0015. Se integra desde el cero en la razón compleja. La punta alta se cubre con las normas de la sección de balance. Para cada producto transferir el peso al error mediante Parseval. El factor $10^{11}$ cubre $2\pi h C$, ambos sentidos, cuatro casos, dos caras, velocidad hasta 130 y el centro temporal, incluido el desplazamiento fraccionario. En esta cifra ideal faltan las incertidumbres nodales reales, que sí se incluyen en EFECTO.json para las dos uniones. El valor ideal y ese control no se acumulan.
