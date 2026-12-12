# Diagnóstico del producto de normas y control del perfil de masa

Base científica [8a123e1c](https://github.com/diegolezaval/Proyecto_Runas/tree/8a123e1c04d47cd89350eec616afdb0740dd0eb6/checkpoints/Reserva/proyector_origen_real_20261208). Se mantienen los datos FV, el lector causal, los observadores binarios y los relojes registrados. Este documento presenta una derivación para revisión independiente. La reproducción de los números verifica la implementación bajo las hipótesis indicadas.

## 1. Pregunta y convención

En las dos caras proyectadas del continuo libre, excluir las líneas puntuales y multiplicar las densidades por \(1-\eta_B\). Se denotan por R y L las trazas restantes, \(U=R-L,\ V=\delta_t(R+L)\). Se evalúa si puede servir la desigualdad concreta
\[
 |M|\ \le\ C\sum_{i,f}\gamma_f\|U_{if}\|_w\|V_{if}\|_w,\qquad
 \|Z\|_w^2=h\sum_{n\ge n_0}(t_0+nh-c)|Z_n|^2.
\]
\(C=4\pi\,60^2\,40,\ h=10^{-3},\ \gamma=1,1/2\) para Φ, χ, \(c=63,209155810178025\). El original tiene \(t_0=0,\ n_0=900000\), la adelantada \(t_0=-384,\ n_0=1284000\). La prueba da un **mínimo del lado derecho** de la estimación por normas tardías separadas a paso nativo. Añadir los márgenes de dos pasos para interpolación conserva el descarte. Nada se concluye aquí sobre otros productos de normas, un corte finito particular o el tamaño real de M.

Usamos \(p=\pi-k,\ \rho=e^{\pm ip},\ e=4\sin^2(p/2),\ \lambda=1600e\),
\[
 \theta=2\arcsin(h\sqrt{m^2+\lambda}/2),\quad
 \omega=\sin(\theta)/h,\quad \omega_0=m\sqrt{1-h^2m^2/4},
 \quad b=0,8/\omega_0,\quad y=\theta-\theta_0 .
\]
La masa m es 1 o 100 y \(\theta_0=\theta(0)\). Cada signo temporal \(\sigma=\pm1\) aporta en \(\varphi=\sigma\theta\). Las dos hojas espaciales se restan a signo temporal fijo, según el convenio de salto del lector. Escribimos \(Z_n=\int Z(\varphi)e^{-in\varphi}\,d\varphi\) incluyendo la normalización \(1/(2\pi i)\) en el salto. Una fase de módulo uno común en la inversión no afecta a las cotas.

## 2. Lector inferior

Con \(D=1-K_1K_2\), \(\rho_*\) es el cero **inferior** exacto y \(a=1-\rho_*\approx1,95096858037809\,10^{-12}\). Esta raíz se distingue de la base geométrica redondeada usada para los pesos del observador. Definir \(\kappa=K_1(\rho_*)\), \(B_*=K_2(\rho_*)\). Se toma \(P=1,57\,10^{-11}>8a,\ r=2\,10^{-5}\).

masa.py comprueba los signos en los extremos del intervalo publicado ampliado en \(10^{-64}\) y la derivada negativa. Repite la eliminación de coeficientes.py sobre las celdas FV. Para \(s=1600(\rho+\rho^{-1}-2)\), en el disco de radio r centrado en la raíz,
\[
 |\Delta s|\le1600r\left(|1-\rho_*^{-2}|+\frac r{\rho_*^2(\rho_*-r)}\right).
\]
En el primer pivote añadir la variación lineal de la condición radiativa. Si el pivote central es q positivo y su cambio ≤E, al invertirlo el cambio es ≤\(E/[q(q-E)]\). Todos los \(q-E\) son positivos. Se obtienen los radios \(M_1,M_2,M_D\) de variación en el disco y \(D'_*\) por derivación de la recurrencia.

Con \(u=(a+P)/r\), Cauchy da \(|K_j-K_{j*}|\le M_j u/(1-u)\). Como \(\rho-\rho_*=a\pm ip+O(p^2/2)\) con error ≤\(p^2/2\), \(|a\pm ip|\ge(a+p)/\sqrt2\), se obtiene
\[
 \left|\frac{D(e^{\pm ip})}{D'_*(a\pm ip)}-1\right|
 \le P/2+\frac{\sqrt2 M_D u}{(1-u)r|D'_*|}=:\epsilon_D
 <1,255\,10^{-6}.
\]
El radio de variación de cada K resulta inferior a \(1,78\,10^{-11}\). Véase la sección «lector» de MASA_2200000.json. FLUJO.md aprovecha esta misma estimación **antes** de restar las hojas.

## 3. Resolvente físico a partir de la retoma de τ=600

Se trabaja con cada una de las seis columnas reales de q y velocidad como fuente f, sin la celda fantasma. Las celdas reales empiezan en j=0. Para \(x_j=j+1/2,\ w_j=j^2+j+1/3\), el flujo radial integrado da
\[
 S_j=\sum_{i\le j}w_i f_i/1600,\qquad
 q^0_j=\sum_{\ell\ge j} S_\ell/(\ell+1)^2.
\]
Es la solución estática sin pared. Fuera de la fuente \(S_j=S\). En M=2 200 000 y M=2 600 000 se evalúa la cola con \(1/M-1/(2M^2)+1/(6M^3)\). El error absoluto es ≤\(1/(30M^5)\) antes de multiplicar por \(|S|\), por Euler–Maclaurin para la serie de cuadrados inversos.

### Observadores

Para cada uno de los dos modos auxiliares congelados, con base binaria z, norma N y vector fᵐ, usar \(c_L=\mathrm{tip}_L f^m_0/(2240,5 N)\), \(c_R=\mathrm{tip}_R f^m_{239}/(2479,5 N)\). Antes de la imagen impar, los pesos son \(x_j c_L z^{2240-j}\) a la izquierda, \(w^m_i f^m_i/N\) en el collar \(i=j-2240\in[0,239]\), y \(x_j c_R z^{j-2479}\) a la derecha. Restar \(x_j c_L z^{2241+j}\) en todos los índices. Llamar \(b_j\) a estos pesos. La cola a partir de M+1 satisface
\[
 \sum_{j>M}|b_j|/x_j=
 |c_R z-c_L z^{4721}|\, |z|^{M-2479}/(1-|z|).
\]
Se combinan las dos potencias **antes** de tomar módulos. Las dos colas juntas son inferiores a \(10^{-15}\). En la parte finita, para cada modo se comprueba
\[
 \sum |b_j|<59,\quad |\sum b_j|<10^{-10},\quad
 \sum_{\ell=0}^{M-1}|\sum_{j=\ell+1}^M b_j|<30 .
\]
Se descuenta en las caras 2399 y 2400 el producto de cada proyección por su componente de cara.

### Variación física, uniforme en \(0\le p\le P\)

Sea \(q^p\) la solución de \((A-\lambda)q^p=f\) en una hoja, \(u_j=q^p_j-q^0_j\), \(Q=\max_{j\le M}x_j|q^p_j|\). La conservación discreta de flujo y \(\sum_{i\le j} w_i/x_i\le(j+1)^2\) dan \(|u_{j+1}-u_j|\le P^2Q\).
Para la columna saliente F en coordenadas \(x_jq_j\), el mayorante de Volterra de la sección 3 del [método corregido](https://github.com/diegolezaval/Proyecto_Runas/blob/8a123e1c04d47cd89350eec616afdb0740dd0eb6/checkpoints/Reserva/proyector_origen_real_20261208/balance_B_corregido_20261212/METODO.md) da, con \(G=\exp(1,086/M)\),
\[
 |F_M|\ge 2-G,\quad |F_j|\le G\ (j\ge M),\qquad
 |F_{M+1}/F_M-1|\le P+\left(\frac{P^2}{6M}+\frac1{2M^2}\right)\frac{G}{2-G}=:\eta .
\]
En la diferencia \(F_{M+1}-e^{ip}F_M\) el núcleo tiene módulo uno. La misma cota sirve a la conjugada. Con \(x=x_M\) se despeja
\[
 xq^p_M=\left(1-\frac1{4(M+1)^2}\right)
 \frac{S+e\sum_{j\le M}w_j q^p_j}{1-x(F_{M+1}/F_M-1)}.
\]
Poniendo \(m_0=\max_{j\le M}x_j|q^0_j|\),
\[
 c_0=\frac{x\eta+1/[4(M+1)^2]}{1-x\eta}+1/M,\quad
 c_1=P^2\left(\frac{(M+1)^2}{1-x\eta}+xM\right),
 \quad Q\le\frac{m_0+c_0|S|}{1-c_1},
 \quad \max_{j\le M}|u_j|\le E=\frac{c_0|S|+c_1 Q}{x}.
\]
Se usa \(|x q^0_M-S|\le |S|/M\) y se retrocede con la diferencia anterior. Fuera de M, \(x_j|q^p_j|\le QG/(2-G)\). La cara estática central se calcula truncando el observador a M, por lo que basta agregar la cola dinámica. El código deja además un margen proporcional a \(m_0\) en esa cola.

Al sumar por partes los pesos del observador, la variación finita de cada proyección es ≤\(10^{-10}E+30P^2 Q\). La variación de la combinación de caras físicas \(q_R-B_*q_L\) es ≤\(|1-B_*|E+P^2Q\) antes de las proyecciones. Agregar ambas proyecciones, la cola y \(|K_2-B_*|\) por el mayorante de la cara izquierda. Formar esta combinación antes de tomar módulos conserva la cancelación del desplazamiento común en las dos caras.

## 4. Numerador y errores

La historia Y de cada cara se proyecta con los dos observadores, se ajusta una sola vez el empalme de la adelantada en 384000 y se usan los índices \(0\le j<n_s\), con \(n_s=600000,984000\). El índice \(n_s\) pertenece a la retoma. Si \(H=\sum(Y_R-B_*Y_L)e^{i\sigma j\theta_0}\) y [ ] denota la combinación de caras proyectadas con \(B_*\), el centro es
\[
 N_0=H+e^{i\sigma n_s\theta_0}
 \left([q_{\rm ini}]/2 +1000\,([q^0(v_{\rm ini})]-i\sigma\omega_0[q^0(q_{\rm ini})])\right).
\]
El reloj arranca en cada lanzamiento. Combinar las columnas reales de Φ **después** de aplicar la fase de cada signo. La separación de los polos meromorfos temporales no altera el salto. La corrección regular del tercer modo de la retoma sí interviene, aun cuando su balance independiente ya se haya tratado.

Para el radio \(\epsilon_N |N_0|\) se suman las incertidumbres anteriores, \(\Delta\theta\le0,801 P^2/\omega_0,\ \Delta\omega\le\Delta\theta/h\), el error de prefijo \(n_s\Delta\theta\sum(|Y_L|+|Y_R|)+|\Delta K_2||H_L|\), y las variaciones de la fase y el factor de velocidad de la retoma. FUENTES_LEJANAS.json da las sumas absolutas y las amplitudes proyectadas \(q_3,v_3\). El radio incluye la corrección regular de la línea 3 mediante
\[
 0,02001\left(q_3/2+1000((\omega_0+\Delta\omega)q_3+v_3)/6399\right).
\]
El coeficiente de caras y el hueco se toman del balance corregido. El centro omite ese término y el radio lo cubre. La comparación con el numerador histórico en el polo se limita a verificar compatibilidad. En los dos radios las ocho comprobaciones de compatibilidad de cajas pasan. El numerador de la prueba de normas se calcula desde los datos sin ajustarlo al valor histórico.

### Hipótesis aritméticas

Los datos y pesos de entrada son los binarios registrados. Estático e historia usan operaciones básicas y raíz cuadrada en binary128 GNU con redondeo al más próximo. Se acumulan las potencias enteras por multiplicación y se exporta a long double de al menos 64 bits de significando. Las envolventes posteriores usan mpmath.iv a 112 dígitos y extremos decimales hacia fuera. Se presupone el comportamiento de estas bibliotecas en la plataforma descrita en LEEME.md. El núcleo C es aritmética de alta precisión con resguardos analíticos, sin redondeo dirigido operación por operación.

Para ver las escalas de esos resguardos, en los dos M hay menos de \(10^8\) operaciones encadenadas en cualquier término del cálculo estático, con error unitario menor que \(10^{-34}\). La suma de masas absolutas es inferior a 8000 por columna y la de las fuentes a 10. El mayorante absoluto del Green estático es \(8000\pi^2/6\). Incluso \(10^{-25}\) por este último número y por 130, cubriendo las dos filas de pesos, es inferior a \(2\,10^{-19}\). Para los pesos casi cancelados del modo largo, se debe contar el error de los dos sumandos antes de restar. En los dos modos la suma de módulos por separado en la zona finita es menor que 60 por modo, usando \(|z|\le1\) en el largo y la serie geométrica en el corto. Las tolerancias de los pesos incluyen margen para sumar los sufijos hasta M. El error de la serie armónica inicial se propaga como constante y queda dentro del mismo resguardo.

Se comprueban \(|S|<1,\ m_0<1\) y magnitudes exportadas de cara e historia menores de 0,01. Se añaden \(2\,10^{-16}\) a \(|S|\), \(2\,10^{-15}\) a \(m_0\), \(10^{-17}\) a las caras y \(8\,10^{-17}\) al prefijo combinado. Para las fases, \(\sin\theta_0>0,00099\), así que la raíz de \(1-\cos^2\theta_0\) amplifica el error absoluto inicial en menos de 1100. Menos de un millón de rotaciones de módulo uno y una suma de datos absolutos inferior a 19 dejan un error menor que \(10^{-21}\) antes de la conversión. Las constantes dejan holgura para la conversión y la lectura decimal. La misma base de la retoma y las mismas hipótesis de la proyección siguen siendo necesarias para la interpretación física.

## 5. Una sonda causal para descartar la estimación por normas

Poner \(\delta=b a^2\), \(d=\beta\delta\) para \(\beta=0,1\) y \(0,05\). Aquí d es el parámetro de la sonda. En FLUJO.md la letra d denota otra cantidad. Para un signo dado,
\[
 T_Z=\sum_{j=0}^\infty w_j e^{i\sigma j\theta_0} Z_{n_0+j},\qquad
 w_j=d^{12}{j+11\choose11}(1-d)^j .
\]
La convolución de doce distribuciones geométricas tiene suma 1 y \(\sup w_j\le d\). Integrar la función generatriz de 0 a 1 da \(\sum w_j/(j+1)=(d-d^{12})/[11(1-d)]\). El peso de la norma tardía es al menos \(h^2(j+1)\), incluso con media muestra inicial. Por Cauchy–Schwarz,
\[
 \|Z\|_w\ \ge\ h\sqrt{11(1-d)}\,|T_Z|/d .
\]
Si la norma fuese infinita la misma prueba de descarte sería inmediata. La sonda usa únicamente índices posteriores al corte y se evalúa sin generar la serie temporal.

En frecuencia el núcleo es
\[
 e^{-in_0\varphi}\left[\frac d{1-(1-d)e^{-i(\varphi-\sigma\theta_0)}}\right]^{12}.
\]
Fuera del signo elegido y \(p\le 8a\), su módulo es ≤\((\beta/(64\cdot0,99999))^{12}\). Esto sigue de \(d^2+4(1-d)\sin^2((\varphi-\sigma\theta_0)/2)\) en el denominador cuadrático y del mínimo de la separación angular a partir de \(p=8a\). El otro signo dista al menos \(2\theta_0\). Todos los arcos están muy por debajo de π en valor absoluto.

Se usa 100 como cota holgada de la integral absoluta de cada densidad en el complemento. En el tramo lejano \(g\le2,\ J<10\) de LEJANO_4.json. En los dos vecinos se usa \(\sqrt{2\pi}/\sqrt{2\pi h}<32\) por las normas temporales de VECINOS.json. En I el factor \(1-\eta_B\) está entre 0 y 1 y se comprueban los máximos de PROPIO.json. En el extremo \(x\le5,99\,10^{-15}\) se usan las cotas independientes X y \(d_{\rm superior}/\sqrt{x}\) de TERMINAL.json, corregidas por el modo 3 con los máximos de BANDA_COTAS.json y la brecha publicada. En cada signo se integra la envolvente \(130(3X+\sqrt{x}\,d_{\rm sup})\). Las particiones sólo se usan para acotar la fuga de la sonda. No se recupera ningún coeficiente retirado del balance de B.

### Contribución seleccionada

En \(0\le p\le8a\), el salto dominante de la cara derecha, con el orden de hojas elegido, es
\[
 -\frac{\sigma N_0}{\pi D'_*}\frac p{a^2+p^2}.
\]
El error de las dos hojas queda bajo
\[
 \frac{|N_0|}{\pi |D'_*|\sqrt{a^2+p^2}}\,
 e_N,\qquad e_N=(\epsilon_N+\epsilon_D)/(1-\epsilon_D).
\]
Con \(e_K=|\Delta K_1|(1+\epsilon_N)/(1-\epsilon_D)\), los módulos de los factores principales y los errores correspondientes de la envolvente son
\[
 F_U=|1-\kappa|,\quad E_U=F_U e_N+e_K,\qquad
 F_V=\omega_0|1+\kappa|,\quad
 E_V=F_V e_N+\omega_0 e_K+3\,10^{-14}(1+e_N).
\]
En V se incluye el cambio de velocidad centrada. Las fases de los dos signos se tratan por separado.

Con \(x=p/a\), \(y=bp^2(1+\epsilon)\) y \(d\theta/dp=(1,6p/\omega_0)(1+\epsilon')\) se tiene \(|\epsilon|,|\epsilon'|<10^{-18}\) por la cota del seno y \(\omega\). Tras extraer la fase constante del reloj, reemplazar el núcleo por \((1+i\sigma x^2/\beta)^{-12}\) y el jacobiano por el principal cuesta menos de \(10^{-11}\) en error relativo conjunto. En efecto \(n_0 y<10^{-14}\), la sustitución de \(1-(1-d)e^{-i\sigma y}\) por \(d+i\sigma y\) tiene error absoluto ≤\(dy+y^2/2\) y \(|d+i\sigma y|\ge\max(d,y)\). El código verifica las holguras de estas expansiones en ambos campos.

Sea \(H=1,6a|N_0|/(\pi|D'_*|\omega_0)\). Al reemplazar \(x^2/(1+x^2)\) por \(x^2\) y extender a infinito, el módulo de la integral principal es \(H F L\), con
\[
 L=\frac{\beta^{3/2}}2\,\mathrm B(3/2,21/2).
\]
La fase de la integral transformada es \(-3\pi\sigma/4\) por la integral beta con continuación desde el semiplano derecho. control.py contrasta numéricamente esta fórmula con cuatro cuadraturas complejas a 70 dígitos.

Para \(z=x/\sqrt\beta\), \(z^4\le(z^3+z^5)/2\). Los errores se controlan con
\[
 E_4=\frac{\beta^{5/2}}2\left(\frac1{20}+\frac{\mathrm B(3/2,9/2)}4\right),\qquad
 E_1=\frac\beta4\mathrm B(1/2,11/2).
\]
El primero domina la integral de \(x^4\) por el módulo del núcleo y el segundo integra \(x\) por ese módulo. La cola de \(x^2\) a partir de 8 se acota por \(\beta^{12}/(21\cdot8^{21})\). Así, al principal se le resta
\[
 H\left[F\left(E_4+\frac{\beta^{12}}{21\cdot8^{21}}\right)
 + E_1(E+(E+F)10^{-11})\right]+100\left(\frac\beta{64\cdot0,99999}\right)^{12}.
\]
Todos los resultados son positivos. Para cada fila se toma el mejor producto inferior entre cuatro pruebas. No se suman las sondas ni los dos radios. Sí se suman las cuatro filas que aparecen en el lado derecho de la desigualdad de la sección 1.

## 6. Control con signo del perfil auxiliar de masa

Para medir qué se pierde al tomar módulos, extraer **sólo** el siguiente término del continuo en la variable espacial \(\rho\). No reintroducir la línea temporal aislada. Si \(\psi(y)=1\) hasta \(Y/2\), luego \(1-3s^2+2s^3,\ s=2y/Y-1\) hasta \(Y=10^{-6}\) y cero después, definir
\[
 A_\sigma(\theta)=-\frac{\sigma N_{*,\sigma}}{\pi D'_*}
 \frac{\sin p}{a^2+4\rho_*\sin^2(p/2)}\,\psi(y).
\]
Es el salto del perfil \(N_{*,\sigma}/(D'_*(\rho-\rho_*))\) bajo la convención elegida. \(N_{*,\sigma}\) es el valor en la raíz del numerador histórico de residuos_abiertos_20261208 menos la corrección regular de la línea 3, con el mismo reloj. Se encierra su módulo por el intervalo de origen y la corrección de la sección 4 con \(\omega_0+10^{-10}\). En cualquier convención de fase usar el mismo cambio unitario en ambas caras. Este perfil se define con los coeficientes exactos, su soporte es disjunto de B y el resto se define por resta. La cercanía de un numerador al otro en el extremo no se extrapola a todo el soporte de \(\psi\).

Tomar \(R=A,\ L=\kappa A\) en el tiempo, incluyendo ambos signos. En el soporte \(p<0,012\), \(0,998 b p^2\le y\le b p^2\). Se comprueba por integración de \(1,6\sin p/\omega\), usando que \(\omega\le\omega_0+Y/h\). Resulta
\[
 |A_\sigma|\le T_\sigma\frac{\sqrt y}{y+\delta},\qquad
 T_\sigma=1,02\sqrt b\frac{|N_{*,\sigma}|}{\pi|D'_*|}.
\]
La razón trigonométrica crece y luego decrece. Su derivada tiene el signo de \((a^2+2\rho_*)\cos p-2\rho_*\), con máximo de la razón antes del comienzo del corte suave. La amplitud con el corte sigue siendo unimodal y de fase constante en cada arco. Parseval da
\[
 \sum_{n\in\mathbb Z}|A_n|^2\le L_2=2\pi\sum_\sigma T_\sigma^2\log(1+Y/\delta).
\]
Hasta \(1/n\) se integra \(T_\sigma/\sqrt y\). De \(1/n\) al extremo, la integración por partes cuesta a lo sumo dos veces el máximo en ese intervalo dividido por n, por unimodalidad y el valor nulo al final. Así \(|A_n|\le4\sum T_\sigma/\sqrt n\) y \(n|A_n|^2\le L_\infty=16(\sum T_\sigma)^2\). Si \(1/n\ge Y\) basta la primera integral. La variación total finita del perfil para \(a>0\) da también \(A_n=O(1/n)\) con una constante mayor. En particular el borde final ponderado tiende a cero para este perfil aislado.

La carga propia se anula y la energía es una diferencia de
\(C\gamma(1-\kappa^2)\,\mathrm{Re}(\bar A_n A_{n+1})/2\) dividida por h. Para una fracción fija de paso, la interpolación es convexa, conserva el control \(n|A_n|^2\) y no aumenta la suma de cuadrados. Al sumar por partes desde cualquier instante posterior a τ=900, el menor índice necesario para los bordes es ≥899998. El cociente del peso temporal de cada borde y su índice está acotado por \(1,00001h\). El peso interior en valor absoluto es h. Por tanto, con \(F=C\gamma|1-\kappa^2|/2\),
\[
 |M_A|\le F(2\cdot1,00001\,h L_\infty+h L_2),\qquad
 |E_A|\le2F L_\infty/899998,\qquad Q_A=0.
\]
Al integrar en la fracción de paso se conserva el mismo límite. Para dos pulsos y ambos campos, sumando hacia fuera **después** de acumular, resulta
\[
 |M_A|\le5,382\,10^{-10}\ E\cdot\tau,\qquad
 |E_A|\le1,105\,10^{-13}\ E.
\]
Los dos bordes juntos quedan bajo \(9,944\,10^{-11}\ E\cdot\tau\) y el interior bajo \(4,388\,10^{-10}\ E\cdot\tau\).

## 7. Límite de esta entrega

El perfil anterior es un control parcial. Faltan el autoaporte del resto y su interferencia con A. Si se aplica la identidad de FLUJO.md al complemento íntegro, ambos se incorporan automáticamente a la expresión por acotar. En esa ruta **no sumar** aparte el control de A. Tampoco repetir B, sus cruces ni el cargo de la línea 3. La fuerza futura, los modos restantes y la incertidumbre del lector físico son cuestiones independientes. Una cota uniforme en cortes finitos para un término no acredita la existencia del límite para los demás.

La decisión física final conserva los umbrales \(2\,10^{-8}\) E, \(2\,10^{-8}\) Q y \(2\,10^{-5}\) en centroide. Cada pulso usa su propio denominador. Con centroide al corte \(C_i\), energía \(E_i\) y momento centrado en c, la corrección es \((\delta M_i-(C_i-c)\delta E_i)/(E_i+\delta E_i)\) antes de formar el contraste.
