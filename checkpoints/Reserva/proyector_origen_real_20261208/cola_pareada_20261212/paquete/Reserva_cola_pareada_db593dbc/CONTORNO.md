# Control propuesto del resto del continuo libre

Esta es la parte que más conviene auditar antes de trasladar cifras al relevo. Se detallan las hipótesis y las desigualdades que unen las comprobaciones escalares de resto.py y phi.py. Las pruebas de reproducción comprueban los datos, los cálculos de intervalos y varios contrastes numéricos. No verifican automáticamente los argumentos de continuación analítica.

## 1. Región de integración

Para $n\ge N_0=10^{20}$, se parte del salto completo en las dos hojas. Se deforma el arco temporal positivo de p hacia abajo y el negativo por reflexión, incluyendo la continuación de las densidades, la fase del prefijo y el jacobiano $d\theta$. A bajas frecuencias se sigue $p=u-iu$ hasta $u_0=5\,10^{-7}$. Conectar verticalmente, para el tramo central, con
$$
 p=u-i\eta(u),\quad \eta(u)=\min(5\,10^{-8},0.0005\sin u),\quad
 u_0\le u\le\pi-k_0.
$$
Al final subir hasta el eje real y conservar el arco real hasta π. Usar $k_0=9\,10^{-7}$ para χ y $7\,10^{-7}$ para Φ. Un empalme entre dos polinomios distintos se trata por dos verticales opuestas. Para un tramo analítico continuo las integrales de esas verticales se cancelan. Los polos aislados no se vuelven a introducir en el salto.

## 2. Continuación de la columna exterior

Partimos de la identidad de la [base corregida, secciones 3 a 5](https://github.com/diegolezaval/Proyecto_Runas/blob/db593dbc3483ec2ae288e7a568153dd2e893171b/checkpoints/Reserva/proyector_origen_real_20261208/balance_B_corregido_20261212/METODO.md). En coordenada $x_j q_j$, para $z=e^{\pm ip}$, la solución exterior F normalizada por $z^j$ satisface
$$
 F_{j-1}-2\cos p\, F_j+F_{j+1}=A_j F_j+D_jF_{j+1},\quad
 A_j=e/(6j^2)-(2-e/3)/(4j^2 x_j),\quad D_j=1/[j^2(2j+3)] .
$$
Escribir $F_j=z^j(1+\int_0^\infty e^{-jt}g(t)dt)$. Con $A_j,D_j$ transformadas de $a(t),d(t)$, la ecuación para g es
$$
 g=K\,[a*(\delta_0+g)+z\,d*(\delta_0+e^{-t}g)],\qquad
 K(t)=\frac{z e^{-t}}{(1-e^{-t})(1-z^2 e^{-t})}.
$$
Aquí * indica convolución en $[0,\infty)$, y $\delta_0$ es el átomo unitario. Basta sustituir en la recurrencia y dividir por $z^{-1}e^t-z-z^{-1}+ze^{-t}$. El argumento se construye primero en el eje real, donde coincide con la solución normalizada de Volterra, y sigue por unicidad local en los discos de contracción. Así se evita imponer una terminación plana sobre la hoja creciente.

Con $s'=|\sin\Re p|$, la distancia $|1-z^2e^{-t}|\ge2|z|e^{-t/2}s'$ da $|K|\le1/(2s't)$. Por convolución de las transformadas de $1/j,1/(j+1/2),1/(j+3/2)$,
$$
 |a(t)|\le |e|t/6+(2+|e|/3)t^2/8,\qquad |d(t)|\le t^2/4 .
$$
En la norma $\int e^{-Jt}|g|dt$, si $|a|+|zd|\le b_0t+b_1t^2$, la parte lineal y el término independiente tienen cota $m=(b_0+b_1/J)/(2s'J)$. Se usa $1/(t+v)\le1/t$ en la convolución. Para la diferencia de índices se gana $1-e^{-t}\le t$ y la cota pasa a $d_J=(b_0+2b_1/J)/(2s'J^2)$. Por tanto
$$
 |F_J/z^J-1|\le m/(1-m),\qquad
 |F_{J+1}/F_J-z|\le |z|d_J/(1-2m).
$$

Para $s=\sin u,\ J=\max(64000,\lceil10/s\rceil)$, en el disco $|p-u|\le s/8$ valen $s'\ge0.87s,\ |e|\le4.04,\ |z|<1.14$. Con $b_0=4.04/6,b_1=0.72$, se obtiene $m<0.044$, diferencia del cociente inferior a $0.0061s$ y por Cauchy derivada del cociente inferior a 1.3 en $|p-u|\le\min(6.5\,10^{-8},0.0007s)$. En el eje real se utiliza además $|F_J|^2\le(1-m)^{-2}<1.10$.

### Control del Green en la parte finita

En el eje real, $|G_{ij}|\le F_i^* F_j^*/s$ por el Wronskiano de las dos soluciones salientes conjugadas, siendo $F_i^*$ una envolvente de $|F_i|$. Para $u\le2.5$ sirven 28 en cero y $\exp(2.005/j)$ para $j\ge1$. Cerca del extremo alto se mejora la envolvente. En la coordenada $v_j=(-1)^j\sqrt{\mu_j}F_j,\ \mu_j=1+1/(12x_j^2)$, sean
$$
 a_j=(1-1/(3j^2)+1/(9j^4))^{-1/2},\qquad
 c_j=\cos k-1/(2(3j^2+3j+1)).
$$
La transferencia de $(X,Y)=(v_j,a_{j+1}v_{j+1})$ a $((2c_j X-Y)/a_j,a_j X)$ preserva
$$
 |X|^2+|Y-c_j X|^2/(a_j^2-c_j^2).
$$
Al pasar de $j+1$ a j, $a_j$ aumenta y $c_j$ disminuye, quedando positivo para $j\ge1$. El coste en la norma es como máximo $1+(c_{j+1}-c_j)/\sqrt{1-c_j^2}$. Su producto queda bajo $\exp(\arcsin c_\infty-\arcsin c_1)\le\exp(\arccos(13/14))$. En infinito la norma es $\sqrt2$, por tanto $F_j^*\le2.1$, también al salir de la fila 1. El límite exacto calculado es menor que 2.069.

En ambas regiones $\sum_{j\le J}\mu_j(F_j^*)^2\le5(J+1)$. Para el extremo alto se usa $\sum_{j\ge0}(\mu_j-1)=\pi^2/24$. En el resto se separan las primeras once celdas. El soporte incluso tras el filtro de orden 10 termina antes de J. Sea $r=\min(6.5\,10^{-8},0.0007s)$. La perturbación de la matriz simétrica de la base en la variable $x_jq_j$ es diagonal, de módulo ≤$2.01sr\mu_j$ y con término de borde adicional ≤$1.31r$ por el cociente de salida. La serie del resolvente, usando los pesos $F_j^*$, tiene razón a lo sumo
$$
 2.01\cdot5\cdot0.0071+1.31\cdot0.0007\cdot1.10<0.073
$$
porque $r(J+1)\le0.0071$. En el término del borde se usa el mayorante menor en J. Se obtiene $1.08F_i^*F_j^*/s$, inferior a $5/s$ en el extremo alto con la cota 2.069.

Los pesos exteriores, para cada razón congelada $\rho_m$, se prolongan después de juntar la imagen con la rama directa. A partir de J se suma el factor geométrico $\rho_m z e^{-t}/(1-\rho_m z e^{-t})$ dentro de la representación de Laplace, incluido el átomo. Si $|\Im p|$ es pequeño frente a $1-|\rho_m|$, se usa la distancia radial. En los demás casos la distancia es al menos $|\sin\Re p|$. En el tramo central el cociente frente a la suma real de módulos, antes de los factores de Volterra, se acota por 1.01 usando $|\Im p|\le0.0007s$. Para verlo, comparar el denominador con $1-\rho_m e^{\pm i\Re p-t}$, de módulo al menos $\max(1-|\rho_m|,s)$. El factor adicional $(1+\|g\|)/(1-\|g\|)\le1/(1-2m)$ queda cubierto por 1.2 en conjunto. En el arco bajo, si $u\le(1-|\rho_m|)/2$ sirve la distancia radial. En el otro caso sirve el seno. Allí se reserva 4 en conjunto.

### Lector y tramos amortiguados

Sobre un disco de radio $10^{-4}$ alrededor de cada u, las dos propagaciones del collar tienen perturbación ≤$0.669/2240^2$ por fila. Al dividir por la potencia libre, las sumas geométricas de hasta 160 términos crecen a lo sumo por $\exp(320\cdot10^{-4})<1.04$. La prueba de Volterra de la base da diferencia de razón menor de 0.000024 antes de la geometría. Así $|K_i-z|\le0.0005$ y por Cauchy $|K_i'|<7$ en el disco de trabajo. La base real da $|1/D|\le0.505/s$. Su continuación queda bajo $0.52/s$ al pagar $15r$ en D.

Por la fórmula de Verlet, $-\Im\theta(u-i\eta)\ge0.012\sin u\,\eta$, usando $\sin(\Re\theta)\sinh(-\Im\theta)=0.0016\sin u\sinh\eta$ y $\sin(\Re\theta)<0.13$. En el camino central es ≥$1.49\,10^{-18}$. Entre el arco bajo estimado y el empalme, la diagonal tiene amortiguación aún mayor. Para prolongar el tramo bajo hasta $u_0$ en la cota gruesa se usa $J=\lceil0.05/u\rceil$ en ambos campos. Allí $x_J\eta_J<0.072$, se mantiene la fórmula de borde de la sección 3 y los pesos más allá de J se suman por la misma serie geométrica.

La reserva $10^{21}\exp(-1.4\,10^{-18}n)$ por traza absorbe estos segmentos lejos de las verticales. Por ejemplo en el centro las normas de fuente de orden cero son menores de 6 en coordenada simétrica, se puede usar $1.08\cdot28^2/(1600s)$ para el Green, pesos combinados menores de 10, multiplicador de retoma menor de $2\,10^5$, $0.52/s$ para el lector y $s\ge4.99\,10^{-7}$. Para mantener la holgura se cancela un factor $1/s$ con $|d\theta/dp|\le 2s$, antes de sumar las hojas y los signos. El factor temporal por las historias es ≤$\exp(10^6|\Im\theta|)$ y se descuenta del exponente n. La reserva de $0.09\,10^{-18}n$ a partir de $N_0$ permite además absorber factores de interpolación y diferenciación. Para la unión baja basta $|D|\ge1.99|\rho-\rho_*|$ y el empalme estático con $Q<2$. Para la diagonal recortada en $u\ge1.6\,10^{-9}$ de Φ o $u\ge1.9\,10^{-8}$ de χ se usan los mismos límites gruesos. En $n=N_0$, $n^{3/2}10^{21}e^{-1.4\,10^{-18}n}<10^{-8}$.

## 3. Arco de masa

Para χ se toma $U=1.9\,10^{-8},\ J=\lceil0.05/u\rceil$, para Φ $U=1.6\,10^{-9},\ J=\lceil0.005/u\rceil$. En ambos casos $J\ge M$ para $u\le U$. Sea $p=u-iv,\ 0\le v\le u$. La estimación exterior de la sección 2 con $b_0=3u^2/6,\ b_1=1$ da $|F_{J+1}/F_J-1|\le\eta_J$, con $\eta_J/u<1.421$ o 1.43. En esta sección e es complejo y $|e|\le2.001u^2$. La identidad del flujo para el valor en J es
$$
 x_J q^p_J=(1-1/(4(J+1)^2))
 \frac{S+e\sum_{j\le J} w_jq^p_j}{1-x_J(F_{J+1}/F_J-1)} .
$$
Por diferencia con el potencial armónico, con $m_0=\max x_j|q_j^0|,\ Q=\max_{j\le J}x_j|q_j^p|$, se tiene $Q\le(m_0+c_0|S|)/(1-c_1)$, $\max|q^p-q^0|/u\le(c_0|S|+c_1Q)/(Ju)$, donde
$$
 c_0=(x_J\eta_J+1/(4(J+1)^2))/(1-x_J\eta_J)+1/J,\quad
 c_1=2.001(x_Ju)^2(1+1/(1-x_J\eta_J)).
$$
En la contribución exterior de la suma se puede usar $\sum_{j\le J}w_j/x_j\le x_J^2$ para estos J. La variación entre celdas de $q^p-q^0$ está acotada por $2.001u^2Q$. En χ normalizar cada cota por el máximo admitido de S y $m_0$, 0.009 para q y 0.73 para v. En Φ usar $m_0\le0.14$ y $|S|\le0.001$ por componente.

En la parte proyectada hasta M se usan los pesos con suma de sufijos inferior a 30. Desde M hasta J se usa el supremo de la diferencia. Más allá de J se usa $1/x_J\le u/(Ju)$ con la continuación geométrica. La masa absoluta de los pesos después de M es menor que $4\,10^{-11}$ y $2.7\,10^{-5}$ respectivamente. Se combina primero $v_R^m-bv_L^m$. De ahí las expresiones left y W de umbral y common. El resto temporal usa $|\theta-\theta_0|\le0.0161u^2$ en χ o $1.61u^2$ en Φ. Los términos regulares de la línea 3 varían por el mismo cambio de frecuencia y la brecha es mayor de 6399. Se incluye la variación de $K_2$ multiplicando la cara izquierda completa y se usa $|K'_2|<1.001$ en esos discos pequeños.

Los resultados necesarios para χ son $|\mathcal N-\mathcal N(1)|\le2.5u,\ |\mathcal N(1)-\mathcal N_*|\le2a$. El segundo usa el control positivo del polo de METODO.md. Para Φ, $|\mathcal N-\mathcal N(1)|\le0.025u$ por signo y la suma de los dos máximos es ≤$2.61\,10^{-7}$. En la diagonal, $|\rho-\rho_*|\ge0.44(a+u)$, por $\sqrt{(a-u)^2+u^2}\ge(a+u)/\sqrt5$ y el resto cuadrático. El disco del lector da $|D/(\rho-\rho_*)|>1.99$, derivada de su inverso menor de 1, $|H|<0.51,\ |H'|<3$. Para $T=\kappa$ se suprime la parte de tres muestras en esos mayorantes.

En χ se resta $A$ **en cada hoja** con $\psi=1$. El término singular que queda está controlado por $3.5(a+u)/[1.99\cdot0.44(a+u)]$. El término con la variación del cociente regular se paga por $|\mathcal N_*|$. Así $|r(\theta)|\le1.28$ tras el salto, y la cara l tiene la misma cota con holgura de 1 %. En $d_T=l-Tr$ se resta también $(\kappa-T)A$. Como $\kappa-T$ es proporcional a $a^2+\rho_*e$, su denominador se cancela. Las constantes comunes de H y $\mathcal N(1)$ desaparecen en el salto. Se obtiene $|d_T(\theta)|\le0.41u$. El jacobiano en la diagonal es ≤$0.0321u$, la amortiguación ≥$0.01599u^2$. Las integrales gaussianas de ambos signos dan $|r_n|\le2.6/n,\ |d_{T,n}|\le6n^{-3/2}$ para este arco.

En Φ se conserva la traza completa en masa y se usa $d_\kappa=L-\kappa R$. El jacobiano es ≤$3.21u$ y la amortiguación ≥$1.59u^2$. La integral de $u/(a+u)$ se mayora por separado mediante 1 y $u/a$. Las constantes que se emplean para las dos frecuencias juntas son
$$
 |R_n|\le A\min(n^{-1/2},1/(an)),\quad |d_{\kappa,n}|\le D n^{-3/2},\quad
 A=2.3\,10^{-7},\quad D=0.0065 .
$$
Para la velocidad en el arco bajo de Φ se multiplica la envolvente de R por 1.01.

## 4. Extremo alto, uniones y bordes

En las verticales del extremo alto se usa el numerador filtrado de orden diez de FUENTES_LEJANAS.json. Se retienen las diez correcciones de la identidad del resolvente y la media fila. Se usan $1/|\lambda|\le1/6399,\ |6400/\lambda|^{10}<1.001$, la cota $5/s$ del Green, y 0.401 por observador incluyendo la prolongación geométrica. Los bordes de las diferencias temporales del prefijo entran en cada orden, con divisor 0.12 en χ y 0.079 en Φ. Los factores 1.01 o 1.05 cubren la prolongación de las fases, pues $10^6|\Im\theta|\ll0.001$ en esos discos. El denominador regular del tercer modo es mayor de $7\,10^{-7}$, y el límite real de $1/D$ de 34710 pasa a 36000 por variación. Se obtienen los máximos siguientes para el salto por signo, con $d=L-TR$ en χ y $d=L-K_1(-1)R$ en Φ.

| Campo | Radio de Cauchy en p | Mínimo de descenso angular por unidad de altura | R en módulo | d en módulo |
|---|---:|---:|---:|---:|
| χ | $10^{-10}$ | $1.07\,10^{-8}$ | 0.00046 | $5.1\,10^{-10}$ |
| Φ | $8\,10^{-11}$ | $1.35\,10^{-8}$ | 4 | $3\,10^{-6}$ |

En el arco terminal real, $x=\theta_{\rm superior}-\theta\le6\,10^{-15}$. Usar los máximos de TERMINAL.json y $x\partial_x\le0.501 k\partial_k$ en valor absoluto por la dispersión. Incluir el modo regular con $|e_L|,|e_R|<0.01$, $1/D\le34710$ en módulo, $|K_1-K_1(-1)|\le1.037k$ y la brecha publicada. Para R, la parte de modo regular común a las hojas multiplica la parte imaginaria del cociente del lector. El control de BANDA_COTAS.json es $1.898\,10^{-4}$ para dicha parte y 0.002906 para su módulo. Para d se gana un factor k. Al derivar, la variación del denominador es ≤$15k\cdot34710$ relativa, y al diferenciar el inverso de la brecha se paga $3200 k^2/(7\,10^{-7})$. El término $T-K_1(-1)$ en χ es de orden $k^2$. Los máximos usados, con holgura para la fase y la fracción de paso, son
$$
 |R|,|xR'|\le B_R,\qquad |d|,|xd'|\le B_d\sqrt x .
$$
Se toma $(B_R,B_d)=(10^{-7},10^{-4})$ en χ y $(5\,10^{-5},0.01)$ en Φ. Para Φ se usa además $|R|<2\,10^{-5}$ en los términos sin derivar. La variable de derivación del archivo terminal y la corrección regular son puntos a cotejar al auditar estas holguras.

Integrar por partes sobre la vertical y la porción terminal real. El borde en la unión se cancela. Para d el borde en $x=0$ vale cero. El coste de la derivada en la vertical, por ambos signos, es ≤$2\sup|d|/(r_{\rm Cauchy}\,\theta'_{\min} n^2)$, más el borde amortiguado. Para el intervalo temporal $M\le n<2M$, separar $x\le1/M$ en la integral de $d'$ y aplicar Parseval al resto. La norma de la contribución real a la traza en el bloque es ≤
$$
 \frac{2B_d}{M}\left(2+\sqrt{2\pi\log(6\,10^{-15}M)}\right).
$$
Para R se parte en $1/n$. La integral de la derivada en el resto cuesta $B_R\log(6\,10^{-15}n)/n$ por signo. En Φ se integra por partes también la vertical de R, con coste ≤$8\,10^{18}/n^2$. En χ para R basta el límite directo de la vertical en $1/n$.

En B hay cuatro uniones por signo en la coordenada angular normalizada $0,1/4,3/4,1$, con anchura total mayor de $10^{-11}$ radianes. El salto de polinomio entre tramos, al continuar a la vertical, está bajo $1000(t/10^{-11})^2$, siendo t el descenso angular. Se usa $2/n^3$ para la integral con $t^2$. El control de $1/D$ es aquí el del centro en $k\ge2.49\,10^{-5}$. Las dos uniones del perfil auxiliar se controlan como en INTERFERENCIA.md. Estas verticales corresponden al complemento. No generan una nueva cuenta del autoaporte de B.

## 5. Sumación

Para χ se dispone de $|r_n|,|l_n|,|\delta_t r_n|/130\le B(n)/n$, $B(n)=5+10^{-5}\log(n/N_0)$. Para $d_T$ se usan $8n^{-3/2}$ y el término por bloques de la sección 4. La identidad de tres muestras de FLUJO incluye la primitiva
$$
 (1-g)r_n\cdot r_{n+1}-(r-l)_n\cdot(r-l)_{n+1}/2-v|\Delta r_n|^2 .
$$
Su módulo es inferior a $1500 B(n)^2/n^2$. Se retienen ambos bordes y la variación del peso. En la suma por partes, usar $\sum\Delta W\le1$, los máximos de $B(n)^2/n$ desde $N_0-1$ y la integral de $B(n)^2/n^2$. La reserva de $10^6 C\gamma h/N_0$ los cubre.

Para Φ se aplica la identidad constante por separado en masa y en el extremo alto. En masa se corta la suma de $1/n$ en $a^{-2}$, después se usa $1/(an)$ para R. La suma del producto ponderado se acota por $2Ch^2\cdot1.01 AD(\log(1/(N_0a^2))+2.01)$. La primitiva conserva el factor pequeño de $|1-\kappa|$. Para el extremo alto se obtiene $(0.09+0.001\log(n/N_0))/n$ para R, y 81 veces esa envolvente para su velocidad. La vertical de d aporta $6.2\,10^{12}/n^2$, además del control por bloques del intervalo real.

En los cruces bajo–alto de Φ las partes reales de las frecuencias difieren más de 0.07. Los factores temporales tienen módulo ≤1. Al aplicar dos diferencias a $W(n)(n+s-c/h)$ desde $N_0$, la suma de módulos se controla por la integral de $2W'+|n+s-c/h||W''|$ más los dos términos de corte. La densidad gamma da $W''=((q-1)/n-\Lambda)W'$. El coste después de dividir por $|1-\exp(i\mu)|^2$ es menor de $10^8$. En los dos arcos pequeños se usan masas integradas ≤$10^{-12}$ y ≤$10^{-13}$ respectivamente, por las cotas de las secciones 3 y 4 multiplicadas por sus anchuras. Las verticales de B llevan el factor cuadrático de unión. Las conexiones interiores amortiguadas se pueden pagar directamente con su exponencial. El factor 1000 cubre las velocidades, las sumas de caras y ambas disposiciones del cruce. En los cruces entre arcos con portadoras distintas, la suma con separación es válida también antes del límite. La convergencia independiente se sigue de las cotas de $1/(an)$ y del producto oscilante.

Para las sumas positivas se escribe $W(n)=\Pr(X\le n)$ con X gamma de forma q y tasa Λ. Así $\mathbb E X^{-1}=\Lambda/(q-1),\ \mathbb E X^{-2}=\Lambda^2/[(q-1)(q-2)]$. La suma de una potencia decreciente empieza en $\lceil X\rceil$ y se domina por la integral desde X más el valor en X. El logaritmo en la suma de $n^{-3/2}$ se paga con $6/\sqrt{N_0}$, y en la de $n^{-2}$ con $\log t\le1.5 t^{1/4}$ para $t\ge1$. Las 240 escalas diádicas de cada programa se prolongan con una serie de razón menor de 0.72 a esa altura. Para $N\le n<N_0$, $W(n)\le(\Lambda N_0)^q/q!$ y bastan las masas L¹ globales.

En el cálculo de E y Q se vuelve a las caras totales y a $T=\kappa$. Desde $N_0$ se emplean $10^{-5}/\sqrt n$ para cada cara, $0.0015/\sqrt n$ para $\delta_t R$, $(12+0.01\log(n/N_0))/n$ para $d_\kappa$. En χ el perfil cancela exactamente en d. En Φ, para d en el extremo alto se suma $(K_1(-1)-\kappa)R$ a la cara residual del extremo. El borde de la primitiva de energía y el prefijo excluido quedan bajo $10^{-19}$ en conjunto. La carga solo usa Φ. En el escenario parcial el cambio de centroide de cada pulso es $(\delta M_i-(C_i-c)\delta E_i)/(E_i+\delta E_i)$. Se toman los valores nominales de la serie abierta de orden 21 en la última muestra archivada. Para la corrección de la diferencia se mantiene la resta de momentos por separado de la diferencia de denominadores. No se certifica el error de esa serie ni se sustituye el centroide completo por el efecto parcial.
