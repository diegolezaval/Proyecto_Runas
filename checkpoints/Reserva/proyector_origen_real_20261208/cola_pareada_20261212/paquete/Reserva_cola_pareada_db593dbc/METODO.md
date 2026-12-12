# Comparación de los pulsos en un mismo reloj

Esta es una propuesta de demostración para auditar. Se dan los mayorantes empleados en los programas y las convenciones necesarias para intentar refutarlos. Las pruebas numéricas examinan implementaciones concretas. La prolongación compleja del semieje y las estimaciones uniformes requieren revisión matemática aparte.

## 1. Cuenta y partición

Partimos de la [auditoría del flujo](https://github.com/diegolezaval/Proyecto_Runas/blob/db593dbc3483ec2ae288e7a568153dd2e893171b/checkpoints/Reserva/proyector_origen_real_20261208/complemento_flujo_20261212/INFORME.md), de las definiciones de [FLUJO.md](https://github.com/diegolezaval/Proyecto_Runas/blob/db593dbc3483ec2ae288e7a568153dd2e893171b/checkpoints/Reserva/proyector_origen_real_20261208/complemento_flujo_20261212/adjunto/FLUJO.md) y del [cálculo estático](https://github.com/diegolezaval/Proyecto_Runas/blob/db593dbc3483ec2ae288e7a568153dd2e893171b/checkpoints/Reserva/proyector_origen_real_20261208/complemento_flujo_20261212/adjunto/METODO.md). Se conservan las hipótesis aritméticas de esas entregas, los observadores binarios y la retoma libre proyectada de τ=600. Se trabaja con las dos caras del complemento de B, ya multiplicadas por $1-\eta_B$. Quedan fuera el autoaporte de B y todos sus cruces con el continuo libre, ya reunidos en el balance corregido. La proyección del tercer modo sigue aplicada a campo y velocidad. El cambio regular que produce en el continuo se incluye una vez.

Sean $h=10^{-3},\ C=4\pi60^2\,40,\ c=63.209155810178025,\ \gamma_\chi=1/2,\ \gamma_\Phi=1$. El índice $n$ es común desde τ=0, $N=900000$. Para cada $s\in[0,1]$ se interpola cada factor de la lectura antes del producto, multiplicando por $f_s(\varphi)=1-s+s e^{-i\varphi}$. Se usa $h(n+s)-c$ en M. Los resultados admiten integrar en s sobre el paso completo. Si la cuadratura de una retoma acaba una muestra antes, hay que tratar explícitamente el empalme. El factor temporal depende de n, incluso en la fracción s.

Se separa **en el tiempo y después del producto**
$$
 W(n)=1-e^{-\Lambda n}\sum_{j=0}^{q-1}(\Lambda n)^j/j!
 =\int_0^\Lambda \frac{(\ell n)^q e^{-\ell n}}{(q-1)!}\frac{d\ell}{\ell}.
$$
El primer cálculo usa $q=32,\ \Lambda=2\,10^{-21}$. El segundo usa $46,10^{-20}$ como alternativa. Cada uno requiere su propio complemento $1-W$. El cambio tiene lugar alrededor de $\tau=hq/\Lambda$. Es una descomposición exacta de todos los términos desde N. La cercanía de W a cero en tiempos ordinarios impide utilizar su cuenta como límite del flujo total. Se obtiene una suma infinita. Faltan los prefijos arbitrarios si se requieren además del límite.

## 2. Densidades y relojes

Usamos $p=\pi-k,\ \rho=e^{\pm ip},\ e=4\sin^2(p/2),\ \lambda=1600e,\ \theta=2\arcsin(h\sqrt{m^2+\lambda}/2),\ \omega=\sin\theta/h$. La frecuencia temporal es $\varphi=\sigma\theta$ con $\sigma=\pm1$ y factor $e^{-in\varphi}$. El subíndice 0 se refiere a p=0. Escribimos $y=\theta-\theta_0,\ \beta=0.8/\omega_0$. El cero inferior del lector es $\rho_*$, $a=1-\rho_*\simeq1.95096858\,10^{-12},\ \delta=\beta a^2,\ \kappa=K_1(\rho_*),\ b=K_2(\rho_*)$. En χ, $\delta$ es del orden de $3.05\,10^{-26}$ radianes por muestra.

Para $\mathcal N=Z_R-K_2Z_L,\ D=1-K_1K_2$, las dos componentes $R,L$ son el salto entre hojas de $(1,K_1)\mathcal N/D$ multiplicado por $\sigma/(2\pi i)$, por unidad de ángulo. Antes del salto se forma también $d=L-TR$. En la interferencia con el perfil se elige $T=\kappa$. Para acotar el resto de χ se emplea el T de tres muestras del documento FLUJO. Las dos versiones incluidas en COLA.json son controles alternativos del producto. Solo la versión constante contiene la primitiva de la interferencia que se usa en BALANCE.json.

Los sumandos históricos de las caras se evalúan en $0,\ldots,n_s-1$ con $n_s=600000$ o 984000. Se añade una vez la corrección de empalme en 384000. La retoma incluye $q_{\rm inicial}/2+1000(Gv-i\sigma\omega Gq)$, multiplicada por $e^{i\sigma n_s\theta}$, con la corrección regular del modo 3. El reloj común requiere multiplicar cada densidad por $e^{-i\sigma d_s\theta}$, $d_s=n_s-600000$. Así se conserva el prefijo real de cada ejecución. En la diferencia, las retomas se combinan con fase de 600000 y las dos historias se restan ya alineadas. El reloj común es el mismo para la observación de los dos pulsos.

## 3. Coeficiente de masa de χ con fase

Los detalles computables están en salto.py. Se hace la eliminación del collar de 160 y 80 celdas, con los coeficientes de Taylor de orden 0, 1 y 2 en la raíz. Los pivotes se comprueban positivos. Sea
$$
 H=(K_1-T)/D,\quad F_2=H(K_2-b).
$$
El residuo por hoja es $H(Z_R-bZ_L)-F_2 Z_L$. Se cancelan los ceros comunes antes de acotar. Para T de tres muestras, su variación es la de $0.0016v(\rho+\rho^{-1})$. Si los coeficientes de D son $0,D_1,D_2,\ldots$, entonces $H_*=(K_{1,1}-T_1)/D_1,\ H'_*=(K_{1,2}-T_2-H_*D_2)/D_1,\ F'_{2*}=H_*K'_{2*}$.

Se usan radios $R_0=0.001,\ r_0=0.00025$ y las variaciones $M_1,M_2,M_D$ de la rutina rk del cálculo estático. En el disco menor, con $t=r_0/R_0$, el módulo de $D/(\rho-\rho_*)$ es al menos $|D_1|-M_D t/[R_0(1-t)]$. Se divide el mayorante del cociente análogo del numerador por este mínimo. Para una función real en el eje y acotada por M en el disco menor, $z=(a+P)/r_0$, su cambio está acotado por $|H'_*|(a+P)+Mz^2/(1-z)$. El error de su parte impar dividida por p frente a $H'_*$ es a lo sumo
$$
 |H'_*|P^2/6+(M/r_0)((1-z)^{-2}-1).
$$
Se obtiene por diferencia de potencias en hojas conjugadas. Se repite para $F_2$. Se toma $P=4\,10^{-9}$.

### Parte impar del resolvente físico

Las celdas tienen $x_j=j+1/2,\ w_j=x_j^2+1/12$. Sea $u_0=1$ la solución regular en q y $F_j\sim e^{ipj}$ la saliente en $x_jq_j$. Por flujo, hasta $j\le1/p$,
$$
 1-ej(j+1)/6\le u_j\le1,\qquad |u_{j+1}-u_j|\le e(j+1)/3 .
$$
Con $A_j=j^2/(j^2-1/4)$, $\mathcal W=A_{J+1}[(x_J+1)u_{J+1}F_J-x_Ju_JF_{J+1}]$. La diferencia de los Green de las dos hojas, usando el Wronskiano de $F,\bar F$, da para una fuente real f
$$
 \frac{\Im (Gf)_i}{p}=\frac{\sin p}{p}\,\frac{u_i}{|\mathcal W|^2}\sum_j w_j f_j u_j/1600.
$$
El signo se obtiene con el Wronskiano indicado y la hoja $e^{ip}$. El contraste numérico independiente evalúa las caras antes de tomar la diferencia.

En $J=60000,\ G_J=\exp(1.086/J)$, el mayorante real de Volterra da $|F_J-e^{ipJ}|\le G_J-1$ y $|F_{J+1}-e^{ip}F_J|\le G_J(P^2/(6J)+1/(2J^2))$. Se compara $\mathcal W$ con $e^{ipJ}[1+x_J(1-e^{ip})]$. El módulo del segundo difiere de 1 en a lo sumo $x_J(x_J+1)P^2/2$. La suma de errores figura en ew, menor que $10^{-4}$. Más allá de $1/p$, la combinación de F y su conjugada da $|u_j|\le|\mathcal W|G_j/(x_j\sin p)<1.001$.

Para la proyección, los pesos $b_j^m$ son los del cálculo estático, incluida la imagen impar. La suma finita de pesos tiene módulo inferior a $10^{-10}$ y la suma de módulos de sufijos es menor que 30. En la cota de la parte impar se usa por suma de Abel $10^{-10}+30P^2(M+1)/3$ y se incorpora la cola en módulo. Si $t_M=\sum_{j>M}|b_j^m|/x_j$ y z es la razón geométrica, esa cola en pesos enteros vale $t_M(M+1.5+|z|/(1-|z|))$. En la observación conjunta se multiplica por $|v_R^m-bv_L^m|$ después de formar la diferencia. El cambio directo de $u_R-bu_L$ se acota por $|1-b|P^2\,2400^2/6+P^2\,2400/3$.

Para la parte par se usan la solución armónica $q^0$, la fórmula de empalme y los mayorantes Q y E del cálculo estático, recalculados con P. En la diferencia de las retomas se vuelven a medir las sumas $\sum w_j|f_{a,j}-f_{o,j}|/1600$ con ceros fuera de cada soporte. Son menores que $1.4\,10^{-5}$ para q y $8.3\,10^{-4}$ para v. La suma individual es inferior a 2. El suplemento $10^{-11}$ excede la pérdida por 63000 operaciones de suma y productos en precisión extendida con significando de 64 bits. El máximo de $x_j|q^0_j|$ también queda bajo esa suma absoluta de fuentes.

### Valor en el polo y salto normalizado

En la raíz, $\epsilon=a^2/\rho_*$, el operador $A+1600\epsilon$ es positivo con inversa que preserva positividad. Para una fuente de masa absoluta S la dominación por el Green armónico da $x_j|q_j|\le S$, por $\sum_{l\ge j}(l+1)^{-2}\le1/x_j$. Sumando la ecuación con pesos w se tiene $\epsilon\sum w_j|q_j|\le S$. La diferencia con la solución estática es el potencial armónico de la fuente $-\epsilon q$ en la ecuación dividida por 1600. Partiendo en $J=5\,10^{11}$, su módulo queda bajo $S(4\epsilon J/3+1/J)$, y la diferencia entre celdas vecinas bajo $4\epsilon S/3$. Se transportan ambos errores por los mismos pesos. El cambio de ángulo se acota por $0.801 a^2/(\rho_*\omega_0)$. Se incluyen el prefijo, la media fila, el cambio de velocidad y el término regular del modo 3. Los intervalos de los numeradores originales más anchos se usan como control de consistencia.

Denótese por $N_0,L_0$ la parte estática de $Z_R-bZ_L,Z_L$, incluida la historia. Con $S_f=\sum w_jf_j/1600$, la parte impar principal de la primera combinación es $S_N=1000(1-b)e^{in_s\theta_0}(S_v-i\omega_0 S_q)$. La constante de la hoja temporal positiva es
$$
 Z=\frac{e^{-id_s\theta_0}}{\pi\sqrt\beta}
 (H'_*N_0+H_*S_N-F'_{2*}L_0).
$$
El programa computa un radio E tal que $d_+(\theta_0+y)=\sqrt y(Z+\varepsilon_y),\ |\varepsilon_y|\le E$ hasta $y_m=0.9999\beta P^2$. Multiplica los errores de las partes pares e impares antes de sumarlos. Se deja $10^{-10}$ relativo para $p\sqrt{\beta/y}$, la traslación residual y el cambio en la interpolación dentro del arco. En la resta se aplican los mismos pasos a la diferencia de los datos. En χ la otra frecuencia temporal da el producto conjugado. El radio relativo por pulso es del orden de $0.000313$. En la resta se conserva el radio de la diferencia.

Los archivos LEJANO_4, VECINOS, PROPIO y TERMINAL de la base dan una masa L¹ espectral menor de 0.002 para d y para $W_r$ de la sección siguiente en χ. En el lejano, usar $g\le2$, $J_V<0.001,\ J_U<0.0001$, $|R|,|L|\le(|U|+|V|/99)/2$, $U=R-L,\ V=\delta_t(R+L)$. Los vecinos se convierten con la constante 32 del control estático. Se añaden la parte interior y la terminal corregidas, y el perfil, cuya integral por signo es inferior a $2.1\,10^{-3}|A_+|$. En el arco de masa se comprueba $|W_r|\le5\,10^{-6}/\sqrt y$. Los valores y los radios usados se exportan en COLA.json.

La continuación de la demostración está en [INTERFERENCIA.md](INTERFERENCIA.md). El control del resto y de Φ figura en [CONTORNO.md](CONTORNO.md).
