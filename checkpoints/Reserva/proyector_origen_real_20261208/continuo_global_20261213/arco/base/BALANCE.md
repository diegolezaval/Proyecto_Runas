# Qué mide EFECTO.json

Sea X el continuo libre complementario de B del lector archivado, en ambas hojas y con la proyección y el reloj de METODO.md. Se consideran los dos paneles de semiancho $H=1.2\,10^{-5}$ en p en torno a $0.02$ y $\pi-0.02$. Hay dos copias angulares de cada panel en $\varphi=\sigma\theta$. En cada uno, $t=(p-p_c)/H$. Definir w igual a 1 si $|t|\le1/2$, igual a cero desde $3/4$ y en medio usar $1-3v^2+2v^3$ con $v=4|t|-2$. Se tiene $|w'|\le6$.

Sean $P_R,P_L$ los interpolantes de los centros de los rectángulos complejos de grado 64. El experimento de sustitución usa

$$
 \widetilde X=X+\epsilon,\qquad
 \epsilon=\sum_{\rm paneles} w(P-X).
$$

Por consiguiente fuera de las dos transiciones y sus interiores sigue el X verdadero. El objetivo es encerrar $F(\widetilde X)-F(X)$ para E, Q y primer momento centrado, para cada pulso y para el contraste. No se calcula aquí el valor de $F(X)$. No se cambia el pulso. Si se usara otra malla habría que recalcular la cota de sustitución correspondiente.

## Supremos, fases y error de evaluación

Se evalúa la DCT-I con intervalos, incluidos los extremos con sus medios pesos. La suma de módulos de coeficientes y la suma ponderada por $j^2$ dan supremos de valor y derivada para el polinomio central. Si cada muestra dista del valor verdadero a lo sumo e en módulo, se añaden $2n e$ y $2e\sum_{j=1}^n j^2$, más los restos u y $u_1$ de la elipse. La fase se encierra por discos centrados en cada muestra de partida con radio igual al error inicial más el límite de derivada por el ancho de la subcelda. Se subdivide si el radio supera un tercio del módulo central. El mínimo del módulo da una cota de fase por el arcoseno del cociente error sobre mínimo. Una entrada nula en fase_max_desde_centro_rad indica que un disco central único no alcanzó. Se usa en ese caso la cadena de discos. Se comprueban las dos caras, d y las diferencias complejas alineadas entre pulsos. Las diferencias entre longitudes J y los controles intermedios no se usan para deducir una cota entre nodos.

## Norma del error en cada unión

Para el polinomio P de perturbación nodal de grado n, la ortogonalidad discreta de Lobatto da

$$
 \int_{-1}^1\frac{|P|^2}{\sqrt{1-t^2}}dt\le\pi e^2,\quad
 \int_{-1}^1\sqrt{1-t^2}|P'|^2 dt\le n^2\pi e^2 .
$$

La regla discreta duplica el peso cuadrático de la última componente de coseno y domina la integral. Además $w/(1-t^2)^{1/4}\le1.1$ separando en $|t|=0.56$. Con $0<A\le|d\varphi/dt|\le B_0$, para una copia de una cara quedan

$$
 N(\epsilon)\le\sqrt{\pi B_0}(e+u),\qquad
 N(\epsilon')\le\sqrt{\pi/A}[(6+1.1n)e+6u+u_1].
$$

La prima de la izquierda es angular y N es la norma cuadrática sin normalizar. Para los dos signos multiplicar por $\sqrt 2$. Para las caras verdaderas restringidas al panel usar sus supremos por $2\sqrt{B_0}$. La transformación del flujo es $U=R-L$, $V=-i\sin(\varphi)(R+L)/h$. Para V se conserva también la derivada del multiplicador, de módulo $\le1000$. La carga usa L y R.

## Los dos sentidos de cada cruce

El coeficiente es $C=4\pi60^2\cdot40$, con $\gamma=1$ para Φ y $1/2$ para χ en energía y momento. Para carga se usa $2C$ y solo Φ. Sean $c=63.209155810178025$, $h=0.001$. Para un error f usar $T(f)=N(f)$ en E y Q, o $T(f)=(c+2h)N(f)+hN(f')$ en M. En cada fracción del paso los índices que entran son consecutivos y la interpolación temporal produce una combinación convexa de desplazamientos 0 y 1. Se mueve el factor n al error por integración por partes. La ventana anula sus extremos y el desplazamiento junto con la fracción de paso cuestan a lo sumo $2h$. Esto evita perder un borde temporal. Si se vuelve a la identidad por primitivas se deben mantener los dos bordes por separado.

Para el término $\overline{\epsilon_F}G$ usar Parseval con la parte de G del mismo panel, aun si se corta abruptamente ese segundo factor. El límite es $2\pi h C\gamma T(\epsilon_F)N(G_{\rm panel})$. En la otra orientación el peso se traslada otra vez al error, ahora del segundo factor. Para las dos perturbaciones juntas se usan las normas globales acumuladas en cuadratura por soportes disjuntos y la orientación más favorable. El término cuadrático se añade una vez.

Para el cruce con el exterior del panel no se sustituye la diagonal por puntos. Sea $g=2|\sin((\varphi-\psi)/2)|$. La suma geométrica en cualquier intervalo finito es $\le2/g$. En la parte del exterior con $k=\pi-p\ge10^{-4}$ se reutiliza LEJANO_4.json, que encierra integrales de módulo divididas por $g_b=2\sin((\theta_b-|\psi|)/2)$ con $\theta_b=\theta(\pi-5\,10^{-5})$. Como quedan al menos $1/4$ de semiancho entre el soporte del error y el exterior, $g\ge0.249 A$. Por desigualdad triangular en la circunferencia

$$
 g_b/g\le 1+(\theta_b-\theta(p_c-H))/(0.249 A).
$$

Se conserva la misma cota si los signos son opuestos. En J se usan V, U, X para R, y $1.001 J(X)$ para L, pues el mayorante de la base actúa en cada hoja antes de restar y $|K_1|<1.001$.

En el extremo $k<10^{-4}$, VECINOS.json da en cada uno de los dos intervalos adyacentes $L_X,L_d,L_U,L_V<5\,10^{-15}$ con normalización $\sqrt{2\pi h}$. La banda intermedia usa los supremos previos a la ventana de PROPIO.json, menores que $10^{-6}$. El terminal usa TERMINAL.json, BANDA_COTAS.json y la cota de la corrección regular en terminal() de verificar.py. Se usan $|X|<5\,10^{-6}$, $|d_{\rm alto}|\le0.02\sqrt{x}$ en $x\le5.99\,10^{-15}$ y $|\kappa_{\rm alto}|<1.001$. La longitud conjunta de los dos signos es < $2.1\,10^{-10}$. Cauchy y las relaciones entre las caras dan masa $L^1<10^{-12}$ por factor, incluido V. Se divide por la distancia en cuerda entre el panel y este extremo. El cálculo usa el dato de B para mayorar el complemento allí, sin añadir el autoaporte ni las partidas cruzadas de B.

Llamando $J_*$ a la suma de los dos límites exteriores, el coste del cruce lejano es a lo sumo $2h C\gamma\sqrt{4B_0}\,T(\epsilon_F)J_*(G)$. Se conserva igualmente para cualquier promedio de intervalos de peso total a lo sumo uno. Incluye los cortes entre muestras. La cota es uniforme en los cortes. Por sí sola no acredita convergencia de otras partidas en el límite infinito. Para la sustitución, el producto ponderado con el error suave es sumable por Cauchy y Parseval.

## Resultado propuesto para auditar

| Magnitud | Cambio máximo del contraste al interpolar | Autoaporte aislado de las dos ventanas juntas |
|---|---:|---:|
| E | 3,586 × 10⁻¹⁶ | 3,511 × 10⁻¹⁴ |
| Q | 2,079 × 10⁻¹⁶ | 1,369 × 10⁻¹⁴ |
| Momento centrado E·τ | 2,808 × 10⁻¹⁰ | 7,748 × 10⁻¹⁰ |

Son dos controles distintos y no se suman. La primera columna incluye los cruces de la **diferencia de representación** con el complemento entero. La segunda solo considera el producto de las dos ventanas reales agrupadas entre sí. Sigue sin evaluarse el cruce físico completo de esas ventanas con el resto ni el autoaporte completo del resto. Ninguna de estas cifras por sí sola reduce el margen disponible ni decide el centroide.
