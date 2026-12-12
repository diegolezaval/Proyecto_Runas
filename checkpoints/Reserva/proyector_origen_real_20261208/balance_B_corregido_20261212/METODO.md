# Dos cruces de la banda suave con el continuo libre exterior

Revisión para contraste con [09f7c92c](https://github.com/diegolezaval/Proyecto_Runas/tree/09f7c92c7a0c27944dcbdff633f5e84a7eb0b419/checkpoints/Reserva/proyector_origen_real_20261208). Los cálculos conservan la definición del lector y las historias de lanzamiento. No usan evolución temporal adicional. No se estima aquí el momento propio del continuo complementario.

## 1. Corrección y recálculo en la banda conocida

En **banda_abierta_20261211/compacto.c**, la salida de compact guarda en data[0] el parámetro de transporte global, en data[1+r] los cuatro residuos de proyección y en data[5] el error final de transporte. Cada residuo de proyección suma la envolvente de las dos columnas fundamentales. Es el mismo para p y s. **acotar.py**, en evaluate_native, usa U[r] y recibe como U el arreglo completo. En consecuencia la cuarta fila no recibe data[4] y la tercera, que corresponde al proyector corto, recibe el error de la segunda cara. Por ejemplo, en el primer panel de I el segundo radio de cara es del orden de \(3,18\,10^{-8}\), frente a \(6,68\,10^{-5}\) para el proyector corto. Que algunos otros radios sean mayores no certifica esta sustitución. Las coincidencias entre réplicas con el mismo código tampoco lo garantizan.

La corrección mínima para ambas columnas es usar U[1+r]. Los residuos del término particular ya se leen con el desplazamiento correcto. El script calcular.py ensaya ambas columnas con radios sintéticos crecientes y distintos. Para evitar depender de las cifras anteriores se regeneran los recintos de la banda, el autoaporte, los cruces interiores, el cruce terminal y los dos tramos contiguos. El método del exterior lejano usa los coeficientes **nuevos** de BANDA_COTAS.json. Conservar la referencia anterior únicamente para la comparación histórica.

### Combinación de las caras

Se trabaja con \(Z_L\) y \(S=Z_R+t Z_L\), donde \(t=-1/v_{1,L}\), usando las componentes binarias congeladas de la primera columna auxiliar del lector. Se comprueba que \(v_{1,R}=1\). La proyección corta se anula exactamente en S. El numerador pasa a \(S-(K_2+t)Z_L\). En la segunda proyección la combinación es \(v_{2,R}+t v_{2,L}\). Se forma S en los coeficientes de los polinomios antes de Horner. En cada radio se suman los dos errores con valores absolutos. En la historia, en la media fila de la retoma, en el término analítico del filtro y en la sustracción de la línea 3 se usa la misma base. El cambio es constante respecto a la frecuencia y por ello también vale para las derivadas. Solo se conjugan las ganancias espaciales al cambiar de hoja.

Se conservan el jet largo, la cola abierta del brazo corto, el Wronskiano, las cotas de Cauchy y el cálculo en cuádruple de historia y fuente de [PRUEBA.md](https://github.com/diegolezaval/Proyecto_Runas/blob/09f7c92c7a0c27944dcbdff633f5e84a7eb0b419/checkpoints/Reserva/proyector_origen_real_20261208/banda_abierta_20261211/PRUEBA.md). WEYL.json tiene la huella registrada en el recibo de esa prueba. Para la extensión de la derecha se conserva el radio de Cauchy ampliado y el mayorante del [método del adjunto anterior](https://github.com/diegolezaval/Proyecto_Runas/blob/09f7c92c7a0c27944dcbdff633f5e84a7eb0b419/checkpoints/Reserva/proyector_origen_real_20261208/cruces_exteriores_20261212/METODO.md). Solo se usan valores en los tramos adyacentes. En I se usan los recintos de m y de su derivada. Se comprueban los 128 componentes de ambos extremos y, para los valores, su compatibilidad conjunta con los nuevos tramos vecinos.

### Error del término analítico

Se usa una cota por potencia. Sean \(u_i=(A/6400)^i u_0\) en coordenada simétrica alternada, \(e_0=64\epsilon\|u_0\|_2\), \(e_{i+1}=1,1(e_i+128\epsilon\|u_i\|_2)\). La norma de la matriz tridiagonal escalada está por debajo de 1,1 por suma absoluta de filas. Para un peso w se reserva
\[
1,01\left(\|w_*\|_2 e_i+4\,10^{-11}\sum_j w_{*,j}|u_{i,j}|\right)+10^{-48}.
\]
Aquí \(w_*=|w|\) y se añade \(2\,10^{-12}\) por celda en la fila larga, cubriendo ambos términos antes de su cancelación. La suma tiene menos de 63 000 componentes y el épsilon de long double es \(2^{-63}\). El margen de producto escalar incluye conversión, pesos y suma secuencial. Los enteros de celda y las semillas binarias de los modos se usan sin redondeos decimales intermedios. Para las potencias geométricas se presupone la aritmética extendida de GNU/Linux indicada en LEEME.md. El coeficiente de la parte analítica de orden i es \(-(6400/\lambda)^i/\lambda\). En esta parte local \(\lambda\) está cerca de 6400.

## 2. Qué se integra en el tramo lejano

Sea \(p=\pi-k\), \(0\le p<\pi-10^{-4}\). Se usan
\[
s=2\sin(p/2),\quad c_p=2\cos(p/2),\quad e=s^2,\quad \lambda=1600e,\quad h=10^{-3},
\quad \theta=2\arcsin(h\sqrt{m^2+\lambda}/2),\quad \omega=\sin\theta/h.
\]
Las masas son 1 y 100. La banda \(I=[2,5\,10^{-5},5\,10^{-5}]\) sigue expresada en k. Sean \(\theta_b=\theta(\pi-5\,10^{-5})\), \(W=\theta(\pi-2,5\,10^{-5})-\theta_b\) y \(g=2\sin((\theta_b-|\varphi|)/2)\) para \(\varphi=\pm\theta(p)\). Los dos arcos se incluyen en
\[
J(Z)=\int |Z(\varphi)|\,g^{-1}\,d\varphi .
\]
El denominador es estrictamente positivo en el dominio lejano. Usando la diferencia de cosenos y la suma de ángulos medios,
\[
g^{-1}\le \frac{1000(\sqrt{m^2+6400}+\sqrt{m^2+\lambda})}{1600 c_p^2-4\,10^{-6}},
\qquad \frac{d\theta}{dp}=\frac{1,6\sin p}{\omega}.
\]

Se acota el **módulo del momento integrado con signo** en cualquier intervalo finito posterior a τ=900, incluidos los extremos entre muestras. Para cualquier par de frecuencias la suma geométrica de índices consecutivos tiene módulo a lo sumo \(2/g\). Se transfiere \(hn\) a la densidad de la banda por integración por partes, sin término de borde porque se anula el corte. Con \(N=\|\cdot\|_{L^2(d\theta)}\), \(c_0=63,209155810178025\) y \(t_0=0,-384\),
\[
H(F)=(|t_0-c_0|+2h)N(F)+hN(F'),\qquad
|M|\le 2h C\gamma\sqrt{2W}\,[H(U_B)J(V)+H(V_B)J(U)] .
\]
Aquí \(C=4\pi60^2\,40\) y \(\gamma=1,1/2\) para Φ y χ respectivamente. A fracción de paso fija, los índices que entran son consecutivos. Interpolar linealmente ambos factores da cuatro productos desplazados con coeficientes convexos. El desplazamiento de la fase es unitario y el desplazamiento del peso cabe en \(2h\). Integrar después en esa fracción conserva la desigualdad. No se concluye sumabilidad absoluta del momento temporal. Una cota uniforme en los cortes no prueba por sí sola la existencia de un límite.

Para energía se cambia \(\sqrt{2W}H(F)\) por \(2W\sup|F|\). Para carga se usa \(2C\) en Φ con d y X, y \(|d_{\rm ext}|\le2,002\) veces la envolvente usada para X, por la cota de \(K_1\) y de \(\kappa\). La cota se aplica a cada hoja antes de la resta. No se ha supuesto que d sea el producto de una ganancia por el salto ya restado.

## 3. Núcleo de Green sin división por la masa espacial

El cálculo lejano no extrapola el filtro de orden 24. Usamos \(x_j=j+1/2\), \(r_j=x_j q_j/\sqrt{64000}\), \(\mu_j=1+1/(12x_j^2)\) y \(a_j=j^2/(j^2-1/4)\), con \(a_0=0\). La ecuación FV de la retoma para \((A-\lambda)q=b\), multiplicada por \(\mu_j x_j/(1600\sqrt{64000})\), tiene la forma
\[
 -a_j r_{j-1}+[2+1/(2x_j^2)-e\mu_j]r_j-a_{j+1}r_{j+1}
 =\mu_j x_j b_j/(1600\sqrt{64000}).
\]
Se mantiene la condición regular en j=0. La forma simétrica anterior se recupera multiplicando r por \(\sqrt{\mu_j}\). En particular el origen da \(q_1=(1-e/3)q_0\) para la solución homogénea.

### Columna saliente y ambas hojas

Para \(z=\exp(ip)\), sea f la solución saliente con \(f_j\sim z^j\). Al despejar hacia atrás para \(j\ge1\) se obtiene exactamente
\[
 f_{j-1}-2\cos p\,f_j+f_{j+1}=A_j f_j+D_j f_{j+1},
\quad A_j=\frac{e}{6j^2}-\frac{2-e/3}{4j^2 x_j},\quad D_j=\frac{1}{j^2(2j+3)} .
\]
Por tanto \(|A_j|+|D_j|\le b_j=e/(6j^2)+1/j^3\). La fórmula de Volterra hacia atrás usa el núcleo \(\sin((l-j)p)/\sin p\) para \(l>j\), de módulo a lo sumo \(\min(l-j,1/\sin p)\). Iterar ordenando índices estrictamente crecientes da la serie exponencial mayorante
\[
 |f_j|\le F_j,\quad |f_j-z^j|\le F_j-1,\qquad
 F_j\ge\exp\left(\sum_{l>j}\min(l-j,1/\sin p)b_l\right).
\]
Esto construye la solución por convergencia de la serie y también controla su conjugada. Al restar \(z f_j\) de \(f_{j+1}\) el núcleo de la diferencia es una potencia de módulo uno. Para j positivo resulta
\[
 |f_{j+1}-f_j|\le F_j\left(s+\frac{e}{6j}+\frac{1}{2j^2}\right)
\]
usando una sucesión de mayorantes decreciente.

En \(0<p\le0,5\) y \(0,5\le p\le2,5\), \(e/(6\sin p)=\tan(p/2)/3\) está acotado por 0,086 y 1,005. Se usa \(F_j=\exp(1,086/j)\) o \(\exp(2,005/j)\) para \(j\ge1\). En \(2,5\le p\le\pi-10^{-4}\), se toma \(M=10002>1/\sin p\), con exponente
\[
 j^{-1}+(2/3)\begin{cases}1+\log(M/j),&j\le M,\\ M/j,&j>M.\end{cases}
\]
Esto sale de dividir la suma en M y acotar las series decrecientes por integrales. Para j=0, las tres cotas son 6, 28 y 9200. Se usa \(\sum l^{-2}<1,645\) y en la última región \(\sum\min(l,M)/l^2\le2+\log M\).

La columna regular real es combinación de f y su conjugada con coeficientes conjugados. El Wronskiano de esas dos soluciones tiene módulo \(2\sin p\) por normalización en infinito. El tamaño de los coeficientes de la regular se cancela con el de su Wronskiano con f. Para el núcleo de la izquierda de la ecuación simétrica resulta
\[
 |G_{jl}|\le F_jF_l/\sin p,\qquad
 |G_{j+1,l}-G_{jl}|\le F_j F_l(s+e/(6j)+1/(2j^2))/\sin p .
\]
Dos nodos vecinos siempre están en un mismo lado del índice fuente, permitiendo la igualdad en el extremo. Tampoco hace falta una condición artificial a distancia finita.

### Límite de masa

Para \(0\le p\le10^{-8}\) se usa otra cota. La columna regular con \(q_0=1\) satisface
\[
 q_{j+1}-q_j=-\frac{e}{(j+1)^2}\sum_{l=0}^j(l^2+l+1/3)q_l .
\]
Hasta 63 000 se obtiene por inducción \(1-ej(j+1)/6\le q_j\le1\). Para esta normalización se toma \(u_j=x_j q_j\). En j=1000, \(|u_{j+1}-u_j|>0,99999\), \(|f_j|\ge2-F_j>0,998\) y \(|f_{j+1}-f_j|<5,2\,10^{-7}\). Por la desigualdad triangular inversa \(|a_{j+1}(u_{j+1}f_j-u_j f_{j+1})|>0,99\). El índice menor de la fórmula de Green nunca supera la longitud de la fuente. Así basta \(130000\,F_{\max(j,l)}\), incluso en el límite de masa. La proyección exterior infinita no exige soporte compacto del observador. En este tramo el código toma \(F_{\max}\le6\). El límite de los productos con el lector se trata con la medida angular de la sección siguiente.

## 4. Collar de lectura

Use \(L=2399,\ R=2400,\ \nu=x_L/x_R=4799/4801\). Las razones en coordenada r son \(k_1=\nu K_1,\ k_2=K_2/\nu\). La condición de cada extremo en r es la razón libre z entre el punto virtual y el borde. Se siembran una columna izquierda u y una derecha v con valor unitario en el borde propio y z en el punto virtual. Entonces \(k_1=u_L/u_R,\ k_2=v_R/v_L\).

Hacia la derecha el análogo de la ecuación de f tiene coeficientes \(e/[6(j+1)^2]+(2-e/3)/[4(j+1)^2x_j]\) y \(-1/[(j+1)^2(2j-1)]\). En las dos direcciones del collar la suma de módulos está por debajo de \(\mu=(4/6+0,00045)/2240^2\). Para n pasos se usa \(B_n=\exp(\mu n(n+1)/2)\) por la misma serie finita de Volterra. El módulo está entre \(2-B_n\) y \(B_n\). La diferencia con la razón libre es a lo sumo \(n\mu B_n/(2-B_n)\) por la identidad de primera diferencia. Para 160 y 80 pasos se obtiene
\[
 |K_1-z|<0,00044,\qquad |k_2-z|<0,000011,\qquad |K_2|\le\nu\,1,000011<1 .
\]
En particular \(|1-K_1|\le s+0,00044\) y \(|1+K_1|\le c_p+0,00044\).

Para el denominador no se resta una caja alrededor de uno. Las corrientes de u y v tienen signos opuestos. Por conservación del Wronskiano, las partes imaginarias de \(u_R/u_L\) y \(v_R/v_L\) tienen módulos \(a_{2240}\sin p/(a_{2400}|u_L|^2)\) y \(a_{2480}\sin p/(a_{2400}|v_L|^2)\). Multiplicando su suma por \(|u_Lv_L|\) y aplicando la media geométrica se obtiene
\[
 |u_R v_L-u_L v_R|\ge 2\sqrt{a_{2240}a_{2480}}\sin p/a_{2400},\qquad
 |1/(1-K_1K_2)|\le 0,505/\sin p .
\]
El factor \(\sin p\) de la medida angular cancela este denominador **antes** de integrar. Las desigualdades son uniformes en ambas hojas. No se incorpora ningún polo aislado al continuo.

## 5. Acotación del numerador completo

Sea \(Z_R-K_2Z_L\) el numerador antes del denominador del lector. En cada celda se calcula una envolvente N para su módulo válida para las dos hojas y los dos signos. Se forman tres contribuciones.

### Historia causal

Se cargan 600 000 y 984 000 filas previas, sin la fila de τ=600. La proyección del empalme adelantado se ajusta una vez en la fila 384 000. Los dos modos auxiliares forman parte de los pesos de lectura registrados. Se manejan las caras y su diferencia \(Y_R-\nu Y_L\) antes de tomar módulos. Para una serie finita y y cualquiera de los dos signos, el polinomio P de su transformada unilateral cumple
\[
 |P(y)|\le \min\left(\|y\|_1,\frac{|y_0|+|y_{\rm fin}|+|P(\Delta y)|}{h\sqrt{m^2+\lambda}}\right).
\]
La identidad se obtiene multiplicando por \(1-\exp(\pm i\theta)\). Se repite hasta la cuarta diferencia, conservando ambos extremos en cada orden. Se toma el menor entre la suma de las dos caras ponderadas y el límite que usa la diferencia más \(\nu |1-k_2||P(Y_L)|\). No se cambia el reloj, no se aproxima el prefijo por una exponencial centrada en el borde y no se usa un truncamiento de historia.

### Retoma FV

En el término directo del resolvente, cada cara física es \(\sqrt{64000}\,r_j/x_j\). Para la combinación de las dos caras en el numerador se usa el menor entre la suma absoluta y
\[
 ( \sqrt{64000}/x_R )F_L\,[s+e/(6L)+1/(2L^2)+|1-k_2|].
\]
El factor común pendiente es \(F_l/\sin p\) y se emplea \(\sqrt{64000}/x_R<0,1054\). Para el modo corto se usan sus pesos reales \(b_j\) en r, incluyendo la imagen impar. Además de la suma absoluta se evalúa la suma por pares comenzando en j=2. Los índices 0 y 1 se tratan directamente. Para j par la pareja se acota por
\[
 F_j\left[|b_j+b_{j+1}|+|b_{j+1}|\left(s+e/(6j)+1/(2j^2)\right)\right].
\]
En ambas caras la contribución de cada proyección usa \(|v_R|+|K_2 v_L|\le2,002\). Se toman 1 500 000 índices para el peso corto y la serie geométrica restante se verifica por intervalos. El peso largo se suma en módulo hasta j=2479. A partir de 2480 se juntan primero ambas series geométricas, de coeficientes \(c_L,c_R\) y razón \(\rho\) congelados en geometry. La suma de módulos queda exactamente en \(\sqrt{64000}|c_R\rho-c_L\rho^{4721}|/(1-\rho)\) antes de multiplicar por \(F_{2480}\). El código comprueba \(<10^{-10}\). La reserva del cálculo es mayor. En el tramo de masa se sustituye todo el núcleo por la cota regular de la sección 3 y se usa la suma absoluta de los pesos.

Para \(b=q,v\) se miden las normas de fuente \(S_i=\sum_l\sqrt{\mu_l}\,F_l|b^{(i)}_l|\) en la coordenada simétrica, \(b^{(i)}=(A/6400)^i b\), y las sumas absolutas de las dos observaciones proyectadas \(P_i\) de esa potencia. El dato es complejo en Φ. Conservamos la prolongación del soporte de una celda por potencia. Para cualquier n entre 0 y 10, con \(r=6400/\lambda\),
\[
 T_b\le r^n\,S_n\,G_{\rm obs}+\sum_{j=0}^{n-1} r^{j+1} P_j/6400 .
\]
Es la identidad del resolvente con **todos** los términos polinómicos. \(G_{\rm obs}\) contiene los pesos anteriores y \(1/(1600\sin p)\), o la cota en el límite de masa. Se toma el menor de los límites por celda. El orden cero siempre está disponible y es el único que se usa para el intervalo que contiene la masa. Así se evita deshacer un prefiltro fijo en ese extremo.

La transformada unilateral de la continuación física entra con módulo acotado por
\[
 P_0(q)/2+1000(\omega T_q+T_v).
\]
El término de la media fila no se repite en la historia. La fase de la retoma tiene módulo uno en su propio reloj. La desigualdad triangular entre historia y retoma permite todas las fases y no presupone cancelación temporal.

### Corrección regular de la línea 3

Se usan las dos proyecciones firmadas de posición y velocidad y las caras proyectadas \(e_L,e_R\) ya acotadas en el repositorio. El programa comprueba \(|e_i|<0,01\). Se incluye en N el límite
\[
 0,02001\left[ |q_3|/2+
 \frac{1000(\omega |q_3|+|v_3|)}{6400-\lambda+7,32486\,10^{-7}}\right].
\]
Este término acota el cambio regular al aplicar la proyección antes del lector. Su polo está fuera del intervalo. Se deja intacta la historia y no se añade ninguna línea libre persistente.

## 6. Integración, márgenes aritméticos y contraste

Al pasar de las dos hojas al salto se divide por \(2\pi i\), de modo que queda \(1/\pi\) con un mayorante común para ambas. La suma de los dos signos de frecuencia aporta el factor 2. Por lo anterior,
\[
 (J(V),J(U),J(X))
 \le\frac{2\cdot0,505\cdot1,6}{\pi}
 \int_0^{\pi-10^{-4}}\frac{N(p)}{g(p)}
 \left(c_p+0,00044,\frac{s+0,00044}{\omega},\frac{1}{\omega}\right)dp .
\]
El integrando mayorante tiene límite acotado por la derecha en cero. En los 153 o 609 paneles, integral.py encierra todas las magnitudes con mpmath.iv y multiplica el ancho por el extremo superior de cada producto. Ambos mallados cubren el dominio, con un panel cerrado en \(0\le p\le10^{-8}\). Se verifican las uniones y la anchura total. Las dos evaluaciones son límites con el mismo fundamento, sin extrapolación por diferencias.

Las normas de datos se calculan con significando extendido de 64 bits. En el prefijo se forma primero la traza proyectada con los coeficientes binarios registrados y se añade \(10^{-16}2^n\) por la suma de los módulos de los términos de origen antes de cancelar, tanto a los bordes como al total. En el filtro espacial la cota inicial de error en norma uno es \(2\,10^{-17}\) veces la norma uno por componentes. Se actualiza con \(1,1(E_i+3\,10^{-17}\|b^{(i)}\|_1)\) y se usa \(2F_0 E_i\) en S. Las sumas no negativas y sus conversiones se ensanchan en \(2\,10^{-9}\) relativo y \(10^{-49}\) absoluto. La longitud máxima de una reducción previa de datos es menor de 4 millones y la de pesos es de 1,5 millones. Con el épsilon extendido, el producto de esas longitudes por el épsilon es menor de \(4,4\,10^{-13}\). Las cotas exponenciales F reciben \(10^{-8}\) relativo adicional. Las sumas emparejadas y la prolongación corta incorporan \(10^{-8}\) absoluto. En los pesos largos se protege también la diferencia entre dos series casi iguales. Son márgenes de cálculo para el entorno especificado y los datos congelados. No sustituyen la incertidumbre física del lector.

El contraste de contraste.py comparte los datos y los recintos corregidos de B. Usa valores máximos, variación total 2 del corte, \(\int_I dk/k=\log2\), \(W<2\,10^{-11}\) y \(\sup_I|k\,d\omega/dk|<10^{-6}\). En vez de la norma 2 usa directamente para cada factor el límite
\[
 2h C\gamma\cdot 2[448W\sup|F|+h(2\sup|F|+\log(2)\sup|k\,dF/dk|)]
\]
como coeficiente de J para el otro factor, donde F es el factor de la banda antes del corte. También usa una partición distinta, las caras en módulo por separado, el peso corto sin emparejar y solo los órdenes 0, 2 y 6 del filtro. No se suman los resultados de los distintos controles.

La estimación no resuelve el autoaporte del complemento, las demás interacciones con modos, la fuerza futura ni el error de atribución. La separación angular usada en esta prueba no se aplica a dos factores con soportes coincidentes.
