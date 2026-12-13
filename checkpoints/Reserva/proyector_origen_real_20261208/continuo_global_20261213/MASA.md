# Cálculo en el umbral de χ con el reloj completo

Este control usa los intervalos de salto de la rama constante de [COLA.json](https://github.com/diegolezaval/Proyecto_Runas/blob/bdce32ab225a529cc26f0bdb69a37ca7b94c39e4/checkpoints/Reserva/proyector_origen_real_20261208/cola_pareada_20261212/paquete/Reserva_cola_pareada_db593dbc/evidencia/COLA.json) y su [justificación](https://github.com/diegolezaval/Proyecto_Runas/blob/bdce32ab225a529cc26f0bdb69a37ca7b94c39e4/checkpoints/Reserva/proyector_origen_real_20261208/cola_pareada_20261212/paquete/Reserva_cola_pareada_db593dbc/METODO.md). Es una deducción condicionada a esos insumos. No usa la convergencia de las dos mallas. Se aplica al término de interferencia que figura en la [identidad del perfil de masa](https://github.com/diegolezaval/Proyecto_Runas/blob/bdce32ab225a529cc26f0bdb69a37ca7b94c39e4/checkpoints/Reserva/proyector_origen_real_20261208/cola_pareada_20261212/paquete/Reserva_cola_pareada_db593dbc/INTERFERENCIA.md).

## Término aislado

En las convenciones de esa identidad, escribo $D=L_{\rm cara}-\kappa R$ y $A$ para el perfil de masa de R. Aquí A es el perfil de χ, independiente de la ventana en $[0.01,0.05]$. Uso $D_l$ para la restricción del salto de D a ambos arcos a distancia angular $0<y\le l=1.28\,10^{-19}$ del umbral inferior. Evalúo

$$
 -2 C\gamma h\sum_{n=N}^\infty\int_0^1
 \big((n+s)h-c\big)
 \Re\{\overline{D_{l,n,s}}\,(\delta_t A)_{n,s}\}\,ds .
$$

$N=900000$, $C=4\pi60^2\,40$, $\gamma=1/2$, $h=0.001$. El subíndice $s$ indica interpolación lineal de las muestras de cada factor, con la velocidad calculada antes de interpolar. Se conserva **todo** el perfil de A en las dos hojas. La primitiva de la identidad se contabiliza en el resto. Esta partición por frecuencia atraviesa todos los filtros temporales. No se puede añadir a las cifras de las rampas ni al total del continuo.

Sean $\omega_0=100\sqrt{1-0.0025}$, $\theta_0=2\arcsin(0.05)$, $\beta=0.8/\omega_0$, $\rho$ la raíz inferior, $b=\beta(1-\rho)^2/\rho$ y $Y=10^{-6}$. En el reloj de la portadora, en la hoja positiva,

$$
 D_+(y)=\sqrt y\,(Z+\varepsilon_y),\qquad
 A_+(x)=\frac{\mathcal A}{\rho}\,
 \frac{\sqrt x}{x+b}\,e^{-id_s x}\psi(x)
 \sqrt{u(x)(1-xu(x)/(4\beta))}\frac{x+b}{b+xu(x)},
$$

donde $u(x)=\sin(x)/x+\cot(\theta_0)(1-\cos x)/x$. Aquí $d_s=0,384000$ respectivamente. $\psi=1$ hasta $Y/2$ y después la rampa cúbica registrada hasta cero en Y. Se ha usado $4\sin^2(p/2)=xu/\beta$. Con la normalización por $2\pi i$, la hoja negativa de χ es la opuesta conjugada. El factor común $i$ al sintetizar se cancela en el producto. Se usan los datos $Z$, radio de Z y $\mathcal A$ individuales y de la resta pareada. El margen extra de $10^{-10}$ en Z cubre incluso $384000\,l\,0.61$ por la fase de la resta.

## Integral con signo

Sea $f(x)=\sqrt{x}/(x+b)$ y $\xi=y-x$. Desde cero, la suma de Abel es $K=\pi\delta+1/2+(i/2)\mathrm{PV}\cot(\xi/2)$. La suma con peso n es $-iK'$. La interpolación aporta $q=(1+ab')/3+(a+b')/6$ y $j=(1+a+b')/12+ab'/4$, con $a=e^{i(\theta_0+y)}$, $b'=e^{-i(\theta_0+x)}$. El momento usa $q(-iK')+(j-cq/h)K$ y se sustraen los $N$ índices iniciales. En el término principal tomo $q_0=1-0.005/3$, velocidad $-i\omega_0$, $x>0$ y $K_*=\pi\delta+i\,\mathrm{PV}(1/\xi)$.

La sustitución $x=t^2$ y las fracciones simples dan, para $y>0$,

$$
 \int_0^\infty K_*(y-x)f(x)\,dx
 =\pi\left(\frac{\sqrt y}{y+b}-i\frac{\sqrt b}{y+b}\right).
$$

En particular la parte de valor principal tiene signo negativo antes de derivar. La derivada en y del núcleo actúa dejando f fija. Se multiplica por $\sqrt y$ y se integra en $[0,l]$. Dividiendo por $\pi$, con $r=\sqrt{l/b}$ se obtiene

$$
 J=\frac{l}{l+b}-\frac12\log(1+l/b)+i\left(\arctan r-\frac r{1+r^2}\right).
$$

La orientación negativa iguala la parte real de la positiva. Los dos factores $-i$, el de la derivada y el de la velocidad, cancelan el signo menos de la interferencia. El valor principal del momento es por tanto

$$
 S\pi\Re(PJ),\qquad
 S=4C\gamma h^2\omega_0 q_0/\rho,\qquad
 P=\bar Z\mathcal A.
$$

Para el contraste uso $P=\overline{\Delta Z}\mathcal A_a+\bar Z_o\Delta \mathcal A$. El error por el radio del salto se acota con $S\pi(\log(1+l/b)/2+\pi/2)$ multiplicado por $e_Z|\mathcal A|$ o $e_{\Delta Z}|\mathcal A_a|+e_{Z_o}|\Delta\mathcal A|$ respectivamente. Se trata la incertidumbre de los coeficientes complejos por intervalos rectangulares.

## Resto del núcleo

Doy los detalles de los mayorantes usados en propio/masa.py. Se normalizan por $S(|Z|+e_Z)|\mathcal A|$, sumando ambos pulsos para el contraste. Para E se normaliza por la misma cantidad dividida por h. Defino $U=10^{-10}$, $s_l=2l^{3/2}/3$. La amplitud en x, tras quitar f, $\mathcal A/\rho$ y la frecuencia de la velocidad, incluye $\sin(\theta_0+x)/\sin\theta_0$. Con $q/q_0$ su módulo es menor que 2 en el soporte real. Lo mismo vale con $(j-cq/h)/(64000q_0)$.

* En $0<x<U$, al quitar 1 del factor completo que multiplica a f para el término con n, queda un error $B_y(x)-1$ de módulo a lo sumo $10^6(x+y)$. También vale con $|z|$ en vez de x en $|z-x|\le y/4$ si $y/2\le x\le 3y/2$. En efecto $|u-1|\le6|z|$, $|z/(b+z)|\le1$ en el semiplano derecho, $|(b+z)/(b+zu)-1|\le7|z|$ y la raíz difiere de uno en menos de $70|z|$. La razón de senos cuesta $11|z|$, la fase $384100|z|$ y el cociente de q cuesta menos de $3(y+|z|)$. Se toma la rama positiva de la raíz.
* En $[y/2,3y/2]$, $g=f(B_y-1)$ queda bajo $10^7\sqrt y$ en esos discos. Cauchy da $|g'|\le4\,10^7/\sqrt y$ y $|g''|\le32\,10^7/y^{3/2}$. En la parte finita de $1/(y-x)^2$ se resta el Taylor lineal de g en y. El término constante cuesta $4|g(y)|/y$, el lineal se anula por simetría y el resto cuesta $(y/2)\sup|g''|$. La delta derivada cuesta $\pi|g'(y)|$. Fuera de esa ventana se integra $10^6(x+y)/(\sqrt x(x-y)^2)$ en $(0,y/2)$ y $(3y/2,U)$, con cota conjunta $10^8/\sqrt y$ usando $|x-y|\ge y/2,x/3$ respectivamente. En total basta $10^9/\sqrt y$. Tras el peso $\sqrt y$ da $10^9l$.
* En $x>U$, la diferencia entre las integrales de la parte singular derivada, real y de referencia, se acota por $3\int_U^\infty dx/(\sqrt x(x-l)^2)$, que después de integrar en y cuesta menos de $10(l/U)^{3/2}$. En el arco del mismo signo $K-K_*$ y su derivada tienen módulo menor de 2 por desarrollo de la cotangente en $|\xi|\le10^{-6}$. Para signo opuesto la distancia angular es al menos $2\theta_0$ y las cotas 6 y 30 bastan para K y su derivada. El prefijo finito cuesta a lo sumo N y $N^2/2$ respectivamente.
* Para K sin derivar, la misma ventana centrada en y y los mismos discos dan un máximo $5/\sqrt y$ para f por el factor de interpolación normalizado, y $20/y^{3/2}$ para la derivada local. Se resta la constante en el valor principal. Los exteriores se integran con $2/(\sqrt x |x-y|)$. La suma de delta y valores principales es menor que $1000/\sqrt y$. Con $\int_0^Y f\le 2\sqrt Y$ quedan las dos cotas normalizadas

$$
 e_0=1000l+20(N+10)\sqrt Y\,s_l,\qquad
 e_1=10^9l+10(l/U)^{3/2}+40(N^2+200)\sqrt Y\,s_l+64000 e_0 .
$$

El signo de la hoja opuesta ya está cubierto en los términos regulares. Esta parte de χ no da carga.

## Límite ordinario

Para justificar la suma a infinito se puede restar en la densidad de velocidad a la salida de masa una combinación de $\sqrt{x}e^{-x}$ y $x^{3/2}e^{-x}$ que iguale sus dos primeros coeficientes. La transformada de esos términos es proporcional a $(1+in)^{-3/2}$ y $(1+in)^{-5/2}$. El resto es $C^1$ por tramos analíticos en el interior, con tercera derivada integrable por tramos y saltos finitos en su segunda derivada. En el origen es $O(x^{5/2})$. Su transformada es $O(n^{-3})$ por tres integraciones por partes. Tras multiplicar por n sólo queda una serie no absolutamente sumable del tipo $n^{-1/2}e^{iny}$. Separando en $1/y$ y usando la suma geométrica en la segunda parte se obtiene una cota uniforme de las sumas parciales $O(1+y^{-1/2})$. El producto con $|D_+|\le0.61\sqrt y$ es integrable. Con signos contrarios se conserva una separación positiva. Esto permite el paso al límite por convergencia dominada, también para las sumas de Abel. El dominio truncado del factor D no exige derivar su corte. No es una cota numérica para el máximo sobre todos los cortes finales.
