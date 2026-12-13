# Continuo en el reloj nativo

Este cálculo aborda la coincidencia de frecuencias. Su salida está en evidencia/CONTINUO.json. El programa comprueba las desigualdades numéricas que se indican. La justificación analítica y los resguardos de redondeo quedan propuestos para revisión independiente.

## 1. Qué se integra

Sea $X$ el continuo libre complementario de B del lector congelado. En cada arco $\varphi=\sigma\theta(p)$ se usa medida angular positiva y síntesis $\int f(\varphi)e^{-in\varphi}\,d\varphi$. El factor global de fase $i$ de base/METODO.md se cancela. En cada caso se forman $U=R-L$, $V=-i\sin(\varphi)(R+L)/h$, con $h=0.001$. En el intervalo $I=[0.01,0.05]$ defino

$$
 t=(p-0.01)/0.04,\qquad w=(1-t^{64}-(1-t)^{64})^2,\qquad A=wX,\qquad Z=(1-w)X .
$$

A y Z se extienden por cero fuera de I. Los nombres WW, WZ y ZW del JSON significan $A,A$ y las dos orientaciones con Z. A se anula con su primera derivada en ambos extremos. En Z se admite un salto. La letra W de estos nombres identifica solo la ventana espectral del programa. Es independiente de los filtros temporales $W_1,W_2,W_3$ de la rama.

Se toma $N=900000$, $c=63.209155810178025$, $C=4\pi\,60^2\,40$ y $\gamma=1,1/2$ en Φ, χ. Para el flujo de energía y su momento centrado se integra la parte real del producto conjugado de U y V con prefactor $C\gamma h$. Para Q se toma $2Ch$ por la parte imaginaria del producto conjugado de L y R en Φ. En la orientación ZW se conjuga el producto entero para colocar siempre el factor suave primero. Se intercambian U y V y, en Q, L y R con inversión de signo. El contraste usa $\overline{\Delta F}G_a+\overline{F_o}\Delta G$, en el reloj común.

La suma de los tres términos mide el incremento por incluir A **dentro de I**. Si $D=X\,1_{I^c}$, aún faltan ambos cruces de A con D y la forma cuadrática de $Z+D$. Separar $Z$ y $D$ para el momento propio puede producir bordes artificiales. Es preferible conservar $Z+D$ unido. La sustitución anterior con la ventana diminuta Y se usa como control independiente, sin acumulación.

## 2. La diagonal continua y la derivada

Se interpola linealmente cada campo durante cada paso y se integra el producto. Para $a=e^{i\varphi}$, $b=e^{-i\psi}$ y $z=ab$, los pesos del producto y del mismo producto por la fracción del paso son

$$
 q=(1+z)/3+(a+b)/6,\qquad j=(1+a+b)/12+z/4.
$$

El peso del momento es $(nh-c)q+h j$. Dado que $n z^n=-i\partial_\varphi z^n$, se integra por partes en el primer factor, que siempre lleva w. El borde espectral se anula. Para $F,G$ ya enmascarados, el integrando del momento sin el núcleo pasa a ser

$$
 \big[(-c q+h d)\overline{F}+ihq\,\overline{F'}\big] G,\qquad
 d=j-z/3-a/6=(1-a)(1+b)/12 ,
$$

donde la prima deriva respecto del ángulo. Se multiplica ahora por $e^{iN(\varphi-\psi)}$. La derivada actúa antes de retirar esa fase. En particular, al derivar V se incluye $-i\cos(\varphi)/h$ y al derivar w aparece $1/(\sigma\theta')$. No se ha llevado el reloj a cero en el lanzamiento adelantado.

Con $\delta=\varphi-\psi$, la serie geométrica desde el índice cero en sentido de Abel es

$$
 K(\delta)=\pi\delta_{2\pi}(\delta)+1/2+(i/2)\operatorname{PV}\cot(\delta/2).
$$

Se obtiene descomponiendo $1/(1-r e^{i\delta})$ en su constante, mitad del núcleo de Poisson y su conjugado, y tomando $r\uparrow1$. Aquí A es de clase $C^1$ por tramos analíticos, con derivada continua al extender por cero. Sus coeficientes son $O(n^{-3})$ por integración por partes. Los de Z son $O(n^{-1})$. Los productos con primer momento convergen absolutamente y el límite de Abel da la cola ordinaria. Esa conclusión vale para estas piezas.

La parte de valor principal se calcula sobre dos mallas intercaladas. Para un numerador B en un solo arco se integra

$$
 \tfrac{i}{4}\cot((\varphi-\psi)/2)\,[B(\varphi,\psi)-B(\psi,\varphi)] .
$$

El cociente tiene singularidad removible. También se promedian ambas orientaciones de las mallas para los arcos opuestos. La parte delta se calcula una vez como $\pi\int B(\varphi,\varphi)d\varphi$. En particular, saltarse los pares de índices iguales sin añadir esta integral daría otra respuesta.

Para reutilizar una transformación por columna G se usan $(1-z)K=1$ y

$$
 qK=\tfrac{2+\cos\varphi}{3}K-\left(\tfrac13+\tfrac{1}{6a}\right),\qquad
 dK=-i\tfrac{\sin\varphi}{6}K-\tfrac{a^{-1}-1}{12}.
$$

El control de 128 pasos resta dos límites con $N$ y $N+128$. El cálculo de referencia reconstruye los 129 tiempos y usa dos puntos de Gauss en cada paso, exactos para el polinomio cúbico. pruebas.py contrasta además con secuencias temporales sintéticas de soporte conocido. Comprueba un impulso antes del corte, en el corte y después, además de una combinación de 23 índices. El producto de dos polinomios de Fourier permite detectar el signo erróneo del valor principal o la omisión de la delta incluso si ambos extremos se calcularon con el mismo error.

## 3. De la función real a las reglas de integración

En cada panel de grado n se usan Lobatto de grado n y Fejér I de n puntos. Su unión da Lobatto de grado 2n. Los pesos son positivos y suman dos en la coordenada normalizada. La parte doble usa el promedio de Lobatto por Fejér y Fejér por Lobatto. La diagonal usa la regla de grado 2n. Al trabajar con el numerador antisimetrizado las reglas operan sobre una función analítica. Aquí el error se estima sobre esa función verdadera y luego se añade el error de evaluar cada muestra. No se supone que el interpolante de una carta se pueda continuar arbitrariamente lejos.

La rutina grid_data verifica las distancias de las elipses de cada panel y añade la carta central de grado 64. Se usan los discos del documento base/METODO.md, incluido su exponente 154000. Sean H la semianchura del panel, R el semieje imaginario máximo, $\rho$ el parámetro de elipse y $s=\sin p_{\min}$. La distancia a la recta del panel no supera R, incluso en las puntas. Al restituir la fase en los dos cortes, un mayorante para una cara en el disco es

$$
 P=10^{15}\exp(193000R)/s^2,\quad
 r=\max_p 4P\,\rho^{-(n-1)}/(\rho-1) <2\,10^{-32}.
$$

Aquí el máximo recorre los paneles. El exponente usa $154000+900128\cdot0.043<193000$. La regla de grado $n-1$ aplicada a una función acotada por P tiene error a lo sumo r en promedio normalizado. En efecto, los coeficientes de Chebyshev están acotados por $2P\rho^{-k}$ y la diferencia de dos promedios positivos cuesta a lo sumo dos veces la cola. En la diagonal con grado 2n, el mismo argumento para $P^2$ da a lo sumo $r^2$.

Se amplía el disco en $1.5\,10^{-6}$, dentro del radio permitido. El incremento de la exponencial es menor que 1,4. En él, $|w|,|1-w|<40$. Para Φ y χ respectivamente se toman $v=3,102$ para el máximo de $|\sin\theta/h|$, $D=0.043,0.0009$ para $|\theta'|$ y $b_*=0.006,0.00014$ como mínimos para $|\theta'|$ y para la cuerda por unidad de separación en p. Se verifica la separación con

$$
 \cos\theta(p)-\cos\theta(q)=-0.0032\sin((p+q)/2)\sin((p-q)/2).
$$

Para p en el tubo y q real se tiene $\Re p\ge0.00945$ y $|\sin((\theta(p)+\theta(q))/2)|<0.0023,0.101$ en cada campo. Se usa $|\sin((p-q)/2)|\ge0.999|p-q|/2$ y el factor de exponencial de módulo mayor que 0,9999 de la cuerda. Para signos opuestos la separación es mayor. La derivada resulta de $\theta'=1.6\sin p/(\sin\theta/h)$.

En el eje se comprueban $|F|,|G|<12$, $|F'|<10^{10}$ por ortogonalidad de Lobatto, primero en la coordenada normalizada y después dividiendo por el mínimo del jacobiano. Para el polinomio de grado n el máximo es a lo sumo $\sqrt{2n}$ por el mayor módulo nodal, por ortogonalidad discreta y Cauchy. Se aplica también al polinomio derivado y se añaden los restos. El mínimo del jacobiano es mayor que 0,30 del mínimo muestreado, directamente de los extremos del panel y de la monotonía del seno y la frecuencia en este intervalo. Para w se usa $|\partial_p w|<10^5$. En el eje $\theta'>0.013$ en Φ y $>0.00014$ en χ.

Se definen $g=40\cdot1.4\cdot2v$ y $\eta=7.5\,10^{-7}$. El factor G complejo queda bajo $gP$. En M se usan $f=g(100+0.0011/(\eta b_*))$ y $f_r=1.2\,10^7$ para el factor derivado complejo dividido por P y su cota real. Cauchy en radio $\eta$ se aplica al factor antes de introducir la fase de corte. En E y Q se usan $f=2g$ y $f_r=24$. Los coeficientes q y d están cubiertos por estas constantes.

A distancia en p mayor que $3.5\,10^{-7}$ el integrando simetrizado sin jacobianos queda bajo $P H_0$ con

$$
 H_0=(12 f+f_r g)\,2/(b_* \cdot 3.5\,10^{-7}).
$$

A distancia menor se usa el principio del máximo sobre la circunferencia de radio $\eta$ centrada en la variable compleja. La resta anula la única singularidad posible, y en el contorno la distancia supera $3.5\,10^{-7}$. Los dos gastos de radio, éste y el de la derivada, caben en la ampliación previa. El conjugado de un factor se continúa por reflexión de Schwarz.

La cota para la regla tensorial se obtiene reemplazando una variable cada vez, con la otra real. Con $l=0.08D$ la rutina bound usa

$$
 4Ch\left[4l^2rH_0+2\pi l r^2fg\right].
$$

Incluye los dos signos, el contraste por diferencia de las dos formas y el factor dos de la carga. Es una cota para **cada** orientación y campo. El radio numérico se suma aparte.

## 4. Incertidumbre de las evaluaciones

Se interpola desde los centros y radios nodales mediante los cardinales de Lobatto $L_j(t)$. Para Fejér se evalúan en forma trigonométrica, con diferencias de cosenos factorizadas. Se añaden $\sum_j|L_j|e_j$ al valor y $\sum_j|L'_j|e_j$ a su derivada, más los restos de elipse de cada cara. El peso de la derivada incluye el cambio de variable y se propaga antes de tomar módulos. En la resta de pulsos se incluyen los errores de ambas columnas. La proyección compartida se restituye antes de formar los productos. Propagar su incertidumbre rectangular en cada sitio es conservador aunque pierda correlación.

El programa supone la aritmética indicada en METODO.md. Usa $4\,10^{-12}$ por suma absoluta en las matrices cardinales de dimensión menor que 1402, evaluando las dos partes de la derivada por separado en el mayorante. Se tabulan los senos con intervalos antes del redondeo. Para el núcleo se almacena $\tan(\varphi/2)$ en dos partes y se usa $(1+u v)/(2(u-v))$. Las diferencias con signo igual y magnitudes cercanas son exactas en la parte alta por el lema de Sterbenz. La parte baja viene de binary128. Se verifica $|u-v|>2\,10^{-15}$. Se añade $3\,10^{-10}$ por suma absoluta en las contracciones del núcleo y $10^{-11}$ en la suma final, para menos de 50000 sumandos. Las cuentas con cancelación se resguardan con las magnitudes anteriores a la resta. Estos supuestos de plataforma y las estimaciones analíticas requieren auditoría aparte de comparar ficheros.
