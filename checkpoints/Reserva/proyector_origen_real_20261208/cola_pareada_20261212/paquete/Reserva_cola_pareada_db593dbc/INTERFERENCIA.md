# Interferencia con el perfil de χ

## 1. Identidad exacta

Se usa el perfil continuo de la sección 6 de la base, con su coeficiente exacto en la raíz y el ajuste regular del modo 3. La función $\psi$ es 1 hasta $Y/2$, después $1-3s^2+2s^3,\ s=2y/Y-1$, y se anula a partir de $Y=10^{-6}$. Antes del desplazamiento de reloj,
$$
 A_\sigma(\theta)=-\frac{\sigma\mathcal N_{*,\sigma}}{\pi D'_*}
 \frac{\sin p}{a^2+4\rho_*\sin^2(p/2)}\psi(y).
$$
Se distingue el coeficiente complejo $A_+=-e^{-id_s\theta_0}\mathcal N_{*,+}\sqrt\beta/(\pi D'_*)$ de la densidad y la traza. Al escribir $R=A+r,\ L=\kappa A+l,\ W_r=r+l,\ d=L-\kappa R$, la interferencia en energía, dividida por $C\gamma$, vale exactamente
$$
 (H_n-H_{n-1})/h-2d_n\cdot\delta_t A_n,\qquad
 H_n=\tfrac{1-\kappa}{2}(A_n\cdot W_{r,n+1}+W_{r,n}\cdot A_{n+1}).
$$
Aquí $x\cdot y=\Re(\bar x y)$, $\delta_t$ es la diferencia centrada dividida por $2h$. Para el autoaporte de A se usa la cota de la base para cualquier cola. Sirve también con W por monotonía, promediando cortes con los incrementos de W. El resto $r,l$ se trata en CONTORNO.md. Cada partida se incorpora una vez.

## 2. Integral de Laplace del perfil

Con $T_0=Y/2$, en la parte plana se deforma y desde 0 a $-iT_0$ para la frecuencia positiva. La negativa se obtiene por conjugación. Se usa
$$
 4\sin^2(p/2)=y u(y)/\beta,\quad
 u(y)=\sin(y)/y+\cot\theta_0(1-\cos y)/y,
\quad
 F(y)=\sqrt{u(y)(1-yu(y)/(4\beta))}\frac{\sin(\theta_0+y)}{\sin\theta_0}.
$$
La raíz es la que vale uno en cero. Para la primitiva se omite la razón de senos. En $0\le\Re y\le Y,\ -T_0\le\Im y\le0$, las series del seno y el coseno dan $|u-1|\le6|y|,\ |F-1|\le70|y|$. En particular $|\delta+\rho_* y u|$ se controla por $|\delta+y|-|y|(a+6|y|)$ y $|\delta+y|\ge\max(\delta,|y|)$. No se cruza el cero exterior.

Salvo los bordes, la velocidad del signo positivo se representa como
$$
 -i\omega_0 A_+ e^{-in\theta_0-i\pi/4}
 \int_0^{T_0} e^{-nt}t^{-1/2}e^{-d_s t}B(t)\,dt,\qquad
 B(t)=F(-it)\frac{-it}{\delta-i\rho_* t u(-it)} .
$$
Por las cotas anteriores,
$$
 |B(t)|\le1.001\min(1,t/\delta),\qquad
 |B(t)-(-it)/(\delta-it)|\le (3a+120t)\min(1,t/\delta).
$$
Para la extensión ideal más allá de $T_0$ sirve $2t/T_0$. La interpolación en esta vertical cambia el factor constante en a lo sumo t. Los cambios de reloj se acotan con $1-e^{-d_s t}\le d_s t$.

El resto del contorno se obtiene bajando también el polinomio cúbico. En las dos verticales en $Y/2,Y$ las diferencias de los polinomios contiguos están acotadas por $20(t/Y)^2$, por coincidencia de valor y primera derivada. Se usa $\int_0^\infty t^2e^{-nt}\,dt=2/n^3$. En el segmento inferior el tamaño absoluto integrado es menor que $50\sqrt Y e^{-nT_0}$ tras extraer $\omega_0 |A_+|$. Para esta última estimación se puede usar $|\psi|\le 1+3|\xi|^2+2|\xi|^3,\ |\xi|\le\sqrt2$, y $|y|^{-1/2}\le\sqrt{2/Y}$. Con $\max x^3e^{-x}=27e^{-3}$ ambos costes quedan bajo $1000 Y^{-5/2}n^{-3}$ por signo. La estimación de A sin velocidad suprime $\omega_0$.

## 3. Suma sobre n con fase

Se usan órdenes enteros $j=q+1$ y $j=q$. Para $\Re z>0$ se deriva la expansión en fracciones parciales de la cotangente,
$$
 K_j(z)=\sum_{n\ge1}n^j e^{-nz}=j!\sum_{m\in\mathbb Z}(z+2\pi i m)^{-j-1}\quad(j\ge1).
$$
En el producto $\bar d\,\delta_t A$, para signos coincidentes y $s_0=\ell+t$, la integral de la copia central con la parte principal de d usa
$$
 \int_0^\infty \sqrt y(s_0-iy)^{-j-1}dy
 =e^{3\pi i/4}\mathrm B(3/2,j-1/2)s_0^{1/2-j}.
$$
La fase compensa $-i e^{-i\pi/4}$ de la velocidad. Integrando $t^{-1/2}$ se obtiene el factor real
$$
 T_j=(\pi/2)(j-2)!\ell^{1-j}.
$$
El cociente entre la integral de módulos en y y el módulo del principal queda bajo
$$
 r_j=\frac{\sqrt{\mathrm B(1/2,j/2)/(2(j-1))}}{\mathrm B(3/2,j-1/2)}
$$
por Cauchy aplicado a las integrales con pesos 1 e y. Fuera del arco $y\le y_m$ la distancia a $\theta_0$ es al menos $y_m$, incluido el otro signo. Las copias no centrales suman menos de 4 antes del factorial por $|\varphi|<0.14$. Se carga
$$
 j!\left[0.002(y_m^{-j-1}+4)+|Z|y_m^{1/2-j}/(j-1/2)\right].
$$
El último término paga la extensión del monomio en y. Se multiplica por $2.002\sqrt{T_0}$ y se divide por $T_j$. Para los bordes de contorno se usan $1000 Y^{-5/2}\,0.002\sum n^{j-3}e^{-\ell n}/T_j$. La integral de una función positiva unimodal más su máximo domina la suma, dando holgadamente el factor 1.0001 de sum_power. En los programas los factores $A_+$ se incorporan después de la normalización.

Para la ventana única $e^q(\ell n/q)^q e^{-\ell n}$, sustituir $(-it)/(\delta-it)$ por 1 cuesta a lo sumo $4.04\sqrt{\delta/\ell}/\mathrm B(1/2,j-1)$ relativamente. Se integra $\min(1,\delta/t)$ a ambos lados de δ. Esta prueba y la de la constante K de VENTANAS.json son diagnósticos separados. En la segunda se aplica $K_q$ a d demodulado, se quitan el prefijo y las fugas, y se divide la cota inferior entre la suma mayorada de $n^{q-3/2}e^{-\ell n}$. Si $|d_n|\le K n^{-3/2}$ uniformemente, K debe ser mayor de 0.50. Esto invalida la meta suficiente del orden de 0.000097 por pulso de la auditoría previa.

## 4. Integración de las ventanas

La densidad normalizada de $u=t/\ell$, para $j=q+1$, es $u^{-1/2}(1+u)^{-q-1/2}/\mathrm B(1/2,q)$. Se conserva el factor $t/(t+i\delta)$ y se integra en $\ell$ con medida $d\ell/\ell$. La integral resultante es
$$
 \mathcal J=\mathbb E\log(1-i\Lambda u/\delta).
$$
El logaritmo principal tiene parte imaginaria negativa. La media de $\log u$ se obtiene por derivación de la beta. Así,
$$
 \mathcal J_0=\log(\Lambda/\delta)-2\log2-\sum_{j=1}^{q-1}1/j-i\pi/2 .
$$
Las dos partes del resto son positivas. Respectivamente se acotan por $2\pi$ y $\pi+2$ veces $\sqrt{\delta/\Lambda}/\mathrm B(1/2,q)$. Tras escalar la variable se integran $v^{-1/2}\log(1+1/v)$ y $v^{-1/2}\min(\pi/2,1/v)$ partiendo la segunda en 1. **Corrección incorporada** de la cota de fase inicial, que usaba 4. Se comprueba el nuevo intervalo con cuadratura independiente de las dos integrales complejas en CONTRASTE.json.

El término principal de M es
$$
 -2C\gamma h^2\pi\omega_0 |f_s(\theta_0)|^2\Re(P\mathcal J),\qquad P=\bar Z A_+ .
$$
En la diferencia se usa
$$
 P_\Delta=\overline{Z_a-Z_o}\,A_{+,a}+\bar Z_o(A_{+,a}-A_{+,o}).
$$
La diferencia lineal de las muestras de la retoma y de la historia da su propio radio. La forma del perfil y la fase a frecuencia cero relativa son comunes, salvo las amplitudes incluidas en P. Los términos $e^{-d_st}$ y las correcciones por fracción se conservan en los errores. Los radios se multiplican por $1.001r_{q+1}$ y por un máximo de $1+\log(\Lambda/\delta)$, pues la media de $\min(1,t/\delta)$ es menor que $\min(1,\ell/\delta)$. Para errores proporcionales a t se usa $\mathbb E u=1/(2(q-1))$. Los costes de fuga son potencias positivas de $\ell$, por lo que basta la cota en $\Lambda$ al integrar en $d\ell/\ell$. Para la corrección del peso centrado se aplica $T_q/T_{q+1}=\ell/(q-1)$ y $|s-c/h|\le448000$. El prefijo excluido queda por debajo de $10^{18}(N+2)^{q+4}\Lambda^q/(q-1)!$ usando las masas globales.

### Primitiva y límite

Para $g_n=(n+s-c/h)n^q e^{-\ell n}$ se suma $(g_n-g_{n+1})H_n$, manteniendo el extremo izquierdo y el derecho antes de pasar al límite. Al extender hasta 1 se paga el prefijo anterior. Extraído $e^{-\ell n}$, los coeficientes en módulo están mayorados por $\ell$ para $j=q+1$, $q+1+448000\ell$ para q y ${q+1\choose j}+448000{q\choose j}$ debajo. Para $j\ge q-2$ se usa la envolvente de $W_r$ y
$$
 \int_0^\infty \frac{x^{-1/2}dx}{(1+x^2)^{(j+1)/2}}
 \le\frac{\pi}{\sqrt2}((j+1)/2)^{-1/4}
$$
por Bernoulli. La integral de t produce $\mathrm B(1/2,j)\ell^{-j}$. Para grados inferiores se usa directamente la masa L¹ de cada factor. La rutina primitive incorpora los desplazamientos unitarios, las dos frecuencias, los bordes y el factor de la diferencia. Al integrar, los términos con potencia cero en $\ell$ llevan el mismo mínimo de masa y por tanto el factor $1+\log(\Lambda/\delta)$. Los de potencia positiva también quedan cubiertos por ese factor.

El término demodulado de A tiene tamaño $O(n^{-1/2})$ y, para $a>0$, $O(\delta^{-1}n^{-3/2})$ en el límite por la representación de Laplace. En particular el borde final ponderado de la interferencia tiende a cero. Para el producto con d, el argumento de CONTORNO.md da $d=O((1+\log n)/n)$ incluso con T constante, pues $d=l-\kappa r$. Esto basta para convergencia absoluta en el límite y permite la integración de las ventanas. También se puede usar sumación de Dirichlet después de demodular, por integrabilidad de $|d(\theta)|/y$ cerca de masa y variación total finita de la cola demodulada de $n\delta_t A_n$.

Si un límite uniforme para los prefijos firmados desde N fuera U, cualquier cola valdría a lo sumo $2U$. W creciente hasta uno es una combinación convexa de tales colas. Por tanto, un límite inferior positivo m de la suma con W implica $\sup|\mathrm{prefijo}|\ge m/2$. Esta inferencia se aplica por separado a cada pulso. No se aplica a su diferencia sustituyendo ambos por sus módulos.
