# Umbral inferior de χ con la historia hasta 900

Se distinguen el continuo, el perfil que se resta y se repone dentro del continuo y el polo del lector. Las cajas que siguen se refieren a los estados y observaciones discretos congelados. Usan la misma raíz, la geometría abierta y las hipótesis de cálculo estático de [la deducción de los saltos](../cola_pareada_20261212/paquete/Reserva_cola_pareada_db593dbc/METODO.md) y [el acotamiento del cruce](../continuo_global_20261213/MASA.md). No dan por verificado el error del lector físico ni el de la continuación forzada. Los dos radios exteriores sirven de control mutuo. Se toma la envolvente, sin dividir una diferencia entre dos cálculos para producir un radio.

## Datos estáticos y salto firmado

[fijo.py](propio/fijo.py) recompila [estatico.c](../complemento_flujo_20261212/adjunto/estatico.c) ampliando la comprobación de longitud de 63000 a 80000. Rellena con ceros hasta esa longitud. Las cuatro columnas reales son posición y velocidad de χ en cada preparación, con sus SHA verificados. La cota del momento absoluto de la resta se calcula antes de aplicar el Green con un suplemento de $10^{-11}$. La suma de las masas absolutas individuales por pareja es menor de 4. Con significando de 64 bits, el error relativo de 80000 sumas consecutivas en esa escala queda por debajo del suplemento. El cálculo en binary128 mantiene las [hipótesis y márgenes originales](../complemento_flujo_20261212/adjunto/METODO.md). Las dos columnas de historia incluyen estrictamente 900000 y 1284000 filas. La suma absoluta observada de χ con sus auxiliares es menor de 0,001 por pulso. Aun con 1,3 millones de rotaciones el resguardo de $4\times10^{-16}$ de las caras combinadas supera el error de la acumulación y conversión descritas allí. Los estados numéricos y las ponderaciones de registro se tratan como entradas, sin redondeo dirigido paso a paso de la simulación.

En [salto900.py](propio/salto900.py) se conserva la recurrencia del collar. La cota de variación de la solución regular sobre la fuente emplea $P^2\,80000^2/6$. Se separan el polo del lector $\rho_*$ y el tercer modo físico. Para el tercer modo se incluyen la suma de módulos de su proyección registrada entre 600 y 899,999 y la contribución de la retoma. Como el módulo de cada cara proyectada es menor de $10^{-3}$ y $|K_2(\rho_*)|<1.01$, basta multiplicar la suma por 0,003. Los términos de esta proyección son regulares e iguales en las dos hojas antes de aplicar el lector. La parte impar del Green se controla por su wronskiano. El factor $e^{-i384000\theta_0}$ se aplica a la historia adelantada antes de la resta. Las dos retomas usan $e^{i900000\theta_0}$. Se incluyen los cambios de fase sobre la franja y en el polo.

Se usa $\theta_0=2\arcsin(0.05)$, $\omega_0=\sin(\theta_0)/h$, $\beta=0.8/\omega_0$, $b=\beta(1-\rho_*)^2/\rho_*$. En la hoja positiva, a distancia angular y de masa, $d_+(y)=\sqrt y(Z+\varepsilon_y)$. La fórmula del numerador para el perfil es $\mathcal A=-\sqrt\beta\,\mathcal N_*/(\pi D'(\rho_*))$ en reloj común. Se encierra con la desviación de la observación estática al polo. Se vuelven a calcular las columnas de la diferencia con su propia suma absoluta. Los datos por franja están en [SALTO.json](evidencia/SALTO.json).

## Cruce de d con la velocidad del perfil

El perfil A tiene la forma de [MASA.md](../continuo_global_20261213/MASA.md), con desplazamiento de envolvente $d_s=0,384000$ y amplitud $\mathcal A$. En la otra hoja se toma el opuesto conjugado en densidades, con factor i común en síntesis. Para $S=(1+\kappa)A+W$ el término calculado es $-2C\gamma h \sum_{n\ge N}'(nh-c)\Re\overline{d_{\ell,n}}\,\delta_t A_n$. Sólo d está restringido a la franja. La velocidad del perfil se mantiene completa en ambas hojas. No se supone que el término con W sea pequeño.

En [umbral.py](propio/umbral.py) los extremos son $L_j=1.28\,10^{-19}4^j$ y se incluyen todos los intervalos consecutivos de la lista de índices desde cero hasta $L_4=3.2768\,10^{-17}$. Para el trapecio se tiene $q_0=1$ y $j_{\rm trap}=z/2$. Las cotas de [MASA.md](../continuo_global_20261213/MASA.md) se mantienen. En particular $|q_{\rm trap}-1|\le 2(y+|x|)$ en los discos allí usados, $|j_{\rm trap}|<1$ y $|j_{\rm trap}-cq_{\rm trap}/h|/64000<1$ en el soporte real. Se conserva la contribución de signos opuestos y la sustracción del prefijo. Para cada extremo, con $r=\sqrt{L/b}$,

$$
 J(L)=\frac{L}{L+b}-\tfrac12\log(1+L/b)+i\left(\arctan r-\frac r{1+r^2}\right).
$$

Se integra la diferencia de J en cada franja, multiplicada por $4\pi C\gamma h^2\omega_0/\rho_*$ y por $\bar Z\mathcal A$, tomando la parte real. Para la resta se usa $\overline{\Delta Z}\mathcal A_a+\bar Z_o\Delta\mathcal A$. La integral de los módulos de las derivadas de las partes real e imaginaria de J queda bajo el incremento de $\log(1+L/b)/2+\Im J(L)$, por derivación directa. Cada error de núcleo se paga con la cota completa hasta el extremo mayor de la franja. La comprobación [por cuadratura logarítmica](evidencia/CONTRASTE.json) usa los nodos del cálculo global, sin intervenir en los radios. La suma ordinaria a infinito de este cruce, con un perfil que decae, se justifica como en MASA.md. Una cota uniforme del máximo sobre cortes finales arbitrarios requeriría otro argumento.

## Autoaporte de las dos caras del perfil

[primitiva.py](propio/primitiva.py) trata las caras $(\kappa A,A)$. Aquí $d=0$ para ese par aislado. En la [identidad de borde](METODO.md) se sustituye $S=(1+\kappa)A$, lo que cambia $\alpha$ a $1-\kappa^2$ al usar $B_n=A_n A_{n+1}$. Se evalúan ambos productos de borde y la suma interior. La carga de χ es cero.

Sea $f(x)=\sqrt{x}/(x+b)$, $Y=10^{-6}$, $G=f\psi g$, con la rampa cúbica $\psi=1$ hasta $Y/2$ y $-4+24t-36t^2+16t^3$ en la segunda mitad, $t=x/Y$. La corrección g es la raíz y el cociente de la fórmula del perfil. De $|u-1|\le6x$, $|(x+b)/(xu+b)-1|\le7x$ y el radical se obtiene $|g-1|\le80x$. Para $a_j=\int_0^Y G(x)e^{-ijx}dx$ se emplea

$$
 A_n=-2\,\Im\left[\mathcal A e^{-in\theta_0} a_{n+d_s}/\rho_*\right].
$$

En los índices hasta $N+d_s+1$ se sustituye f por $x^{-1/2}$ y se expande la exponencial a grado 24. La diferencia de las dos funciones reales tiene integral menor que $\pi\sqrt b$. Los otros dos errores están acotados por $(160/3)Y^{3/2}$ y $2\sqrt Y\,1.285^{25}/25!$. Las integrales de los monomios de la rampa son elementales. Los productos del prefijo se reducen con sumas enteras exactas de potencias.

Por Parseval y simetría bajo $j\mapsto-j-1$, la suma sobre $j\ge0$ de $\Re(e^{-i\theta_0}\bar a_j a_{j+1})$ es $\pi\int_0^Y G^2\cos(\theta_0+x)dx$. Se resta el prefijo y media muestra. Para $\int G^2$ se integra $x/(x+b)^2$ en la primera mitad y $\psi^2/x$ en la segunda, con error $161Y+4b/Y$ por el factor g y la sustitución de denominador. El cruce de los arcos opuestos en la suma recibe una cota $(1/2+1/\sin\theta_0)\|G\|_1^2$ por la serie geométrica. Se repone el factor $2|\mathcal A/\rho_*|^2$. El resultado comprende exclusivamente el autoaporte de este perfil. Faltan los demás sumandos de la primitiva con W.

## Polo inferior del lector

[polo.py](propio/polo.py) evalúa el residuo de la celda derecha de la respuesta libre tras 900. En $\lambda_*=-1600(1-\rho_*)^2/\rho_*$, $\lambda'_* =1600(1/\rho_*^2-1)$, $\theta_*=2\arcsin(h\sqrt{10000+\lambda_*}/2)$, $\omega_*=\sin\theta_*/h$. Para el coeficiente de $e^{-in\theta_*}$,

$$
 P=-i\,\frac{\mathcal N_* \lambda'_*}{D'(\rho_*)\,2\omega_*/h}
   =i\pi\,\frac{\mathcal A\lambda'_*}{\sqrt\beta\,2\omega_*/h}.
$$

Se comprueba el solape de ambas evaluaciones. Sea $K_p=C\gamma(1-\kappa^2)/2$, $u=P^2$ o, para el contraste, $u=(P_a-P_o)(P_a+P_o)$. El producto de muestras del polo tiene una parte constante que desaparece de la diferencia y un armónico $2\Re(u e^{-i(2n+1)\theta_*})$. Por suma por partes con dos medios pesos, para un corte final M el coeficiente de la oscilación multiplicada por $Mh-c$ tiene módulo $2|K_p u|\cos\theta_*$. El resto está limitado por $|K_pu|\,[2|Nh-c|+h(4+2/\sin\theta_*)]$ y la energía por $4|K_pu|$. Se reporta ese borde explícitamente. No se atribuye al momento sin separación un límite ordinario.

La última comprobación del archivo usa **sólo la regularización de Abel** para el cruce de $-2d$ con la velocidad de este polo. La brecha positiva es $\delta=\theta_0-\theta_*$. El núcleo temporal a distancia $s=y+\delta$ es

$$
 e^{iNs}\left[(Nh-c)\frac{1+e^{is}}{2(1-e^{is})}
                  -\frac{h}{4\sin^2(s/2)}\right].
$$

En $s<4\,10^{-17}$ su diferencia frente a $-h/s^2$ cuesta a lo sumo $2000/s$, usando $|e^{iNs}-1|\le Ns$. El signo opuesto queda separado por al menos $2\theta_*$ y cabe en esa misma cota conjunta. Se usa $\int_0^L\sqrt y/(y+\delta)\,dy\le2\sqrt L$. Para la parte principal se multiplican $-4 C\gamma h^2\omega_*$ y $\Re(\bar Z P)$ por los incrementos de $(\arctan r-r/(1+r^2))/\sqrt\delta$, $r=\sqrt{L/\delta}$. Esta regularización controla una operación matemática distinta de los cortes temporales del experimento. No se añade a la lectura física.
