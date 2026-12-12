# Cruces del corte suave con el continuo exterior en r = 60

El código de esta revisión usa los datos de τ=600 y las ecuaciones de la revisión científica [9d16ff43](https://github.com/diegolezaval/Proyecto_Runas/tree/9d16ff43590e7c67893ce01ea43e835ff11546c6/checkpoints/Reserva/proyector_origen_real_20261208). Las huellas de las dependencias se comprueban antes del cálculo. No se propaga ningún estado en el tiempo.

## 1. Alcance

Escribimos \(I=[2.5\,10^{-5},5\,10^{-5}]\), \(B=\eta G\), con el corte cúbico publicado y el salto continuo libre proyectado \(G\). El paso temporal es \(h=0.001\), \(\Delta r=1/40\). Para cada campo y los dos signos del ángulo,
\[
\theta_f(k)=2\arcsin\big(h\sqrt{m_f^2+6400\cos^2(k/2)}/2\big),\quad
x=\theta_f(0)-\theta_f(k),\quad m_\Phi=1,\quad m_\chi=100.
\]
Se usa el ángulo positivo para las anchuras. La integración incluye por separado el arco de signo contrario. El término mixto que falta en la tabla de 9d16ff43 se divide aquí en dos porciones nuevas y una pendiente.

| Parte | Soporte de la otra señal del producto con B | Tratamiento |
|---|---|---|
| Izquierda | \(x>5.99\,10^{-15}\), \(k<2.5\,10^{-5}\) | Normas y cruces nuevos |
| Derecha cercana | \(5\,10^{-5}<k\le10^{-4}\) | Normas y cruces nuevos |
| Derecha lejana | \(10^{-4}<k\le\pi\) | Desigualdad y coeficientes, sin asignar normas |

Los puntos aislados de unión tienen medida angular cero en el continuo. El corte terminal se aplica al **otro factor de los productos con B**. Para los términos propios del resto se mantiene el complemento suave completo. Aplicar el cálculo del momento propio a trozos cortados con indicadores duros introduciría bordes artificiales. El autoaporte, el cruce interior y el exterior terminal publicados no se incluyen en las cifras nuevas. No se asigna nada adicional a la línea 3.

## 2. Salida del semieje y controles

Se utiliza la condición abierta de la revisión de banda, con discos directos en lugar de derivar \(m\). En \(y_j=(-1)^jq_j\), la recurrencia FV para la columna regular o su compañera se escribe
\[
P_{j+1}=P_j-[2/3+e(j^2+j+1/3)]y_j,\quad
y_{j+1}=y_j+P_{j+1}/(j+1)^2,\quad e=4\sin^2(k/2).
\]
Las semillas \((y_0,P_0)\) son \((1,0),(0,1)\). Para \(Y(z)=\sum y_jz^j\), \(t=\exp(ik)\), \(u=z/t\), \(s=t^{-2}\) y \(b=(1+s-t^{-1})/3\),
\[
L Y=(P Y')'+(u-b)Y,\qquad P=u(1-u)(s-u).
\]
La columna \(R(0)=1\) satisface \(LR=0\), y \(S(0)=0\) satisface \(LS=1/t\). La solución saliente proporcional a \(e^{ikj}\) en la coordenada simétrica alternada se selecciona eliminando la singularidad logarítmica entrante en \(u=1\). Para la columna regular allí \(H(v)\), \(v=1-u\), \(H(0)=1\), queda
\[
W_Y=P(HY_u+YH_v),\qquad
m=-\frac{W_S+t^{-1}\int_0^v H}{4800 W_R}.
\]
Se aplica la conjugación en la hoja espacial según acotar.py, antes de la combinación temporal del campo complejo.

El archivo salida.cc adapta el cálculo de la revisión independiente de la banda abierta. En la expansión de Frobenius derecha, la primera longitud es \(2^{\lfloor \log_2|1-s_c|\rfloor-4}\), con \(1-s_c\) en el centro del disco. Se evita empezar fuera del radio local cuando k disminuye. El tamaño inicial solo propone un paso. Se exigen en cada avance los controles de cola geométrica de razón 0,6 y de división por discos separados de cero. El orden es 48. La propagación desde la raíz usa una base transportada con el error de cambio de coordenadas. El argumento máximo en la expansión de la exponencial en el centro es 0,0002. El resto de orden diez cabe en el ensanchamiento \(10^{-39}\). Se conserva el margen aritmético de 128 veces el épsilon extendido del código de partida. La salida se ensancha en la conversión a doble precisión.

En cada subintervalo \([a,b]\) se evalúan al menos \(\lceil650(b-a)/a\rceil\) discos contiguos. El radio incluye la desviación del centro decimal y la conversión. La unión queda dentro del rectángulo que se pasa al lector. Se cotejan nueve puntos con dos empalmes, 1/2 y 7/16, y se verifican las intersecciones con los cinco recintos Jost existentes en el rango. La cobertura se obtiene de los discos, independientemente del acuerdo puntual.

## 3. Reconstrucción y prolongaciones

Se emplea la [prueba de la banda](https://github.com/diegolezaval/Proyecto_Runas/blob/9d16ff43590e7c67893ce01ea43e835ff11546c6/checkpoints/Reserva/proyector_origen_real_20261208/banda_abierta_20261211/PRUEBA.md) para el núcleo de Green y el lector. Se repite el cálculo de las fuentes filtradas, la parte analítica y los residuos de las columnas. Se usa el enlace corregido \(1600/\sqrt{1-1/(3j^2)+1/(9j^4)}\) y la condición saliente, sin pared en el extremo de la suma. El brazo corto se calcula hasta \(J=1\,250\,000\) y el resto se encierra con \(\exp(3/((J-1)\sin k))\) y los pesos geométricos, evaluados para cada intervalo real. Cada panel comprueba el parámetro de error de la recurrencia \(\eta_{\rm rec}<0.1\) y el dominio del polinomio en \(\lambda\). Se conservan los errores del filtro y la parte regular de la proyección del modo 3.

El brazo largo de la izquierda usa la estimación original. Para la derecha se amplía el radio de Cauchy en \(e\) a \(4\,10^{-8}\). En ese disco el coeficiente que multiplica a \(y_j\) en la recurrencia de P tiene módulo inferior a 1 hasta \(j=2479\). Resulta \(|y_j|\le j+1\). En efecto, \(|P_1|\le1\) para cada semilla y para \(j\ge1\), \(1+(j+1)(j+2)/2\le(j+1)^2\). La suma de \((j+1/2)(j+1)\) para los primeros 2480 índices queda por debajo de \(5.1\,10^9\). El resto se obtiene sustrayendo ese prefijo de la función generadora completa. En la variable \(t'=z/(z-1)\) usada por larga.py, \(|t'|<0.5001\), los coeficientes de la serie transformada satisfacen \(|c_n|\le4(1+4R)^n\) para \(R=4\,10^{-8}\) por la misma inducción de su recurrencia. Así, el módulo del total \(zY'+Y/2\) es menor que 100. Basta el mayorante \(10^{10}\) para ambas sumas. Los recintos ya calculados de los coeficientes hasta el grado 30 siguen siendo válidos, pues encierran los coeficientes en el origen. Se sustituye el **resto** usando \(|e|/R\le1/4\), con cota \(10^{10}(1/4)^{31}/(1-1/4)\).

La historia comienza en 0 y −384. Se excluye la fila de la retoma al formar el prefijo y se incorpora exactamente una vez el salto de la preparación adelantada en τ=0. Las dos caras, el collar y las dos prolongaciones conservan la fase. La línea 3 libre se proyecta fuera de posición y velocidad antes de la lectura y se conserva su historia. Los valores del salto ya incluyen la normalización \(1/(2\pi i)\). Se consumen únicamente los componentes de valor de la aritmética dual. La tangente nula de entrada para m evita solicitar otra derivada. **Ninguna salida de derivada de ese cálculo es una cota**. Los dos extremos comunes con la banda se cotejan en posición compleja para X y d, con ambas frecuencias, campos y pulsos.

## 4. Cálculo de los dos cruces vecinos

En la notación del informe de Dot, \(X=Y_R\), \(d=Y_L-\kappa Y_R\), \(\kappa=K_1(-1)\). Usamos
\[
U=(1-\kappa)X-d,\qquad
V=-i\,{\sin\theta\over h}\big((1+\kappa)X+d\big).
\]
El valor real de \(\kappa\) permite controlar las dos combinaciones con \(2.000436625 |X|+|d|\) y \((|\sin\theta|/h)(0.000436625|X|+|d|)\). Para \(F\) igual a uno de esos factores se cumple
\[
L_T(F)\le L_{\mathbb Z}(F)
=\left(2\pi h\int |F(\theta)|^2\,d\theta\right)^{1/2}
\le\left(2\pi h\sum_{i,\pm}\Delta\theta_i\,\sup_{i,\pm}|F|^2\right)^{1/2}.
\]
El primer intervalo de la izquierda empieza en \(7.5\,10^{-7}\), antes del umbral en ambos campos. La anchura se recorta en \(x=5.99\,10^{-15}\) por campo y se verifica que la suma cubra exactamente los dos arcos salvo redondeo dirigido. La comprobación racional independiente permite el intervalo inicial completo para acotar ese mismo término, sin cargar otra vez el tramo ya computado. Usa \(\Delta\theta\le0.8(b^2-a^2)/\omega_{\min}\), obtenida de \(|\theta'|=1.6\sin k/\omega\), \(\omega=|\sin\theta|/h\). Las dos comprobaciones comparten los recintos del salto.

Para cada pulso y campo, \(C=4\pi60^2\cdot40\), \(\gamma_\Phi=1\), \(\gamma_\chi=1/2\). Con \(c=63.209155810178025\), reloj inicial \(t_0\) y \(N(F)=\|F\|_{L^2(d\theta)}\), se define
\[
H(F)=(|t_0-c|+2h)N(F)+hN(F'),\quad
(\alpha,\beta)=C\gamma\sqrt{2\pi h}(H(U_B),H(V_B)).
\]
Se toman los coeficientes hacia arriba de la tabla reproducida de 9d16ff43. Para cada tramo exterior R se acota el primer momento de los dos cruces con B por \(\alpha L_{\mathbb Z}(V_R)+\beta L_{\mathbb Z}(U_R)\). El peso recae íntegramente en B. Para energía se usa \(C\gamma[L_{\mathbb Z}(U_B)L_{\mathbb Z}(V_R)+L_{\mathbb Z}(V_B)L_{\mathbb Z}(U_R)]\). Para carga se usa \(2C\) con \(d,X\) solo en Φ. El cálculo sin peso se permite \(\eta\le1\) dentro de I. La desigualdad de Cauchy–Schwarz cubre ambas orientaciones incluso sin cancelación y para cualquier subintervalo posterior a τ=900. La fórmula también cubre la interpolación lineal descrita en el apartado siguiente.

### Control racional del redondeo conjunto

En CONTRASTE.json se usaron los máximos sencillos 80,01 y 128,07 para el factor de velocidad en V exterior. La suma bruta de las dos cotas racionales da 1,598209×10⁻¹² E·τ redondeada hacia arriba. Se puede apretar únicamente la primera orientación de ese control. En efecto, \(\omega^2=z(1-z/4000000)\) crece hasta los respectivos máximos de \(z=m_f^2+\lambda\), 6401 y 16400. Por tanto bastan 79,943 y 127,8. Multiplicar M_B_R del contraste por el mayor de los dos cocientes de velocidades conserva la cota, pues cada sumando es homogéneo de grado uno en esa velocidad máxima antes de los redondeos hacia arriba. M_R_B queda igual. El contraste así ajustado da **≤1,597538×10⁻¹² E·τ**, que también cabe en la cifra comunicada. Esta corrección solo sirve para comprobar el redondeo. La integración principal ya usa la velocidad de cada intervalo.

```python
from fractions import Fraction as F
import json
from pathlib import Path

datos = json.loads(Path('evidencia/CONTRASTE.json').read_text())
for z, tope in ((6401, '79.943'), (16400, '127.8')):
    assert F(tope)**2 > z*(1-F(z,4000000))
factor = max(F('79.943')/F('80.01'), F('127.8')/F('128.07'))
total = sum(factor*F(t['M_B_R']) + F(t['M_R_B']) for t in datos.values())
assert total < F('1.597538e-12')
```

## 5. Atajo para la parte que sigue abierta

La magnitud de interés es el valor absoluto de un **momento integrado con signo**. En un tramo lejano, aplicar Parseval en todo el reloj sin aprovechar la separación puede contar el enorme pulso inicial como si siempre interfiriera coherentemente con B. Proponemos la siguiente estimación uniforme, que no requiere derivar el espectro lejano.

Sea \(F\) uno de los factores de B, sobre dos arcos de anchura \(W=\theta_f(2.5\,10^{-5})-\theta_f(5\,10^{-5})\) cada uno. Sea \(Z\) el otro factor sobre las dos imágenes de un tramo \(a\le k\le b\), \(a>5\,10^{-5}\). Para una frecuencia exterior \(\varphi\), definimos
\[
g(\varphi)=2\sin\big((\theta_f(5\,10^{-5})-|\varphi|)/2\big).
\]
Los arcos de signos opuestos están más separados y la distancia angular es menor que π. Para todo \(\theta\) del soporte de F, y cualesquiera índices enteros de principio y fin, la suma geométrica finita cumple
\[
\left|\sum_{n=n_0}^{n_1}e^{in(\theta-\varphi)}\right|
\le 2/|1-e^{i(\theta-\varphi)}|\le2/g(\varphi).
\]
En el producto temporal \(\overline{F_n}Z_n\) se pasa el factor \(nh\) a la densidad de F por integración por partes en \(\theta\). La extensión por cero del factor suave se anula en los bordes. El nuevo integrando del primer factor tiene norma 2 a lo sumo H(F) y norma 1 a lo sumo \(\sqrt{2W}H(F)\). Para cortes fraccionarios, integrar primero a fracción de paso fija \(r\in[0,1)\). Los índices que entran forman un intervalo de enteros consecutivos. Cada interpolación lineal se descompone en combinaciones convexas de productos en índices \(n+j,n+l\), con \(j,l\in\{0,1\}\). Se pasa \(h(n+j)\) al factor suave y queda el desplazamiento \(h(r-j)\), cubierto por H. La misma prueba vale si se interpola directamente el flujo. La integral sobre r conserva la cota y el factor h.

Así se obtiene, para el término que llevaba el coeficiente \(\alpha\), el límite
\[
2h C\gamma\sqrt{2W}\,H(F)\int {|Z(\varphi)|\over g(\varphi)}\,d\varphi
=2\sqrt{hW/\pi}\,\alpha\int {|Z|\over g}\,d\varphi .
\]
La otra orientación usa \(\beta\) e intercambia los factores. Si solo se dispone de la norma cuadrática de todo el reloj, Cauchy–Schwarz en la última integral da la regla
\[
|M_{B,R}|\le r_{ab}\,[\alpha L_{\mathbb Z}(V_R)+\beta L_{\mathbb Z}(U_R)],\qquad
r_{ab}=\min\left(1,{\sqrt{2W G_{ab}}\over\pi}\right),
\]
\[
G_{ab}=\int_R g^{-2}\,d\varphi
=\cot((\theta_b^*-\theta_f(a))/2)-\cot((\theta_b^*-\theta_f(b))/2),
\qquad\theta_b^*=\theta_f(5\,10^{-5}).
\]
El factor dos de los signos ya está incluido en la integral. El mínimo con 1 conserva la alternativa sin separación. No se puede aplicar el multiplicador \(r_{ab}\) a una norma restringida solo al futuro. Tampoco acota la suma de los valores absolutos en cada instante. Si se necesita esa suma para otra partida se debe volver a la cota sin separación.

SEPARACION.json tabula coeficientes por pulso y campo para ocho intervalos que cubren el tramo restante. Incluye la variante de integral ponderada para usarla si el extremo de masa dificulta la norma 2. El código comprueba la diferencia de cotangentes con la identidad en senos. Para Φ en \(3\le k\le\pi\) se obtiene \(r_{ab}<2.481\,10^{-6}\). Este número reduce un **coeficiente de estimación**. Falta obtener las normas o integrales que multiplica. La técnica vale para este cruce libre con B. No estima el autoaporte del complemento, la fuerza futura, sus cruces ni el error del lector.
