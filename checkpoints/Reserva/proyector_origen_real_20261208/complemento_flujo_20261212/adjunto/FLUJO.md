# Cómo probar el flujo con signo del complemento completo

## 1. Una sola identidad para los dos extremos

Aquí \(R\) y \(L\) son las caras derecha e izquierda del **continuo libre proyectado** después de multiplicar el salto por \(1-\eta_B\). El multiplicador se aplica en las dos caras. Tomar \(h=0,001\), \(C=4\pi\,60^2\,40\), \(\gamma_\Phi=1\), \(\gamma_\chi=1/2\), \(U=R-L\), \(W=R+L\). Denoto \(x\cdot y=\mathrm{Re}(\bar x y)\), \(\delta x_n=(x_{n+1}-x_{n-1})/(2h)\), \(\Delta x_n=x_{n+1}-x_n\).

Para cualesquiera constantes reales \(g,v\), definir un operador de tres muestras
\[
 (TR)_n=gR_n+v(R_{n+1}-2R_n+R_{n-1}),\qquad d=L-TR .
\]
En este documento \(v\) es un coeficiente fijo. La velocidad se escribe con \(\delta\). El residuo \(d\) cambia al cambiar T.

Se obtienen las identidades
\[
 \begin{split}
 P_n &=(1-g) R_n\cdot R_{n+1}
       -\tfrac12 U_n\cdot U_{n+1}-v|\Delta R_n|^2,\\
 E_n/(C\gamma)&=U_n\cdot\delta W_n
          =(P_n-P_{n-1})/h-2 d_n\cdot\delta R_n,\\
 J_n&=v\,\mathrm{Im}(\overline{R_{n+1}}R_n),\\
 Q_n/(2C)&=\mathrm{Im}(\bar L_n R_n)
       =J_n-J_{n-1}+\mathrm{Im}(\bar d_n R_n)\quad(\Phi).
 \end{split}
\]
χ es real y no aporta carga. En Q la diferencia de J aparece **sin** dividir por h.

Para demostrarlo, escribir \(W=2R-U\) y
\(U=(1-g)R-v(\Delta R_n-\Delta R_{n-1})-d\).
En \(2U\cdot\delta R-U\cdot\delta U\) usar
\(2h x_n\cdot\delta x_n=x_n\cdot x_{n+1}-x_{n-1}\cdot x_n\)
y \(2h(\Delta R_n-\Delta R_{n-1})\cdot\delta R_n=|\Delta R_n|^2-|\Delta R_{n-1}|^2\).
Para Q basta conjugar el término atrasado.

Para cada bloque consecutivo \(a\ldots b\) y pesos reales \(\ell_n\),
\[
 h\sum_{a}^b\ell_n E_n/(C\gamma)=
 \ell_b P_b-\ell_a P_{a-1}
 -\sum_{n=a}^{b-1}(\ell_{n+1}-\ell_n)P_n
 -2h\sum_{n=a}^b\ell_n d_n\cdot\delta R_n.
\]
El primer momento usa \(\ell_n=t_0+h(n+s)-c\), \(c=63,209155810178025\), o los pesos de la cuadratura registrada. La misma suma por partes se aplica a hJ en carga. Para integrar factores interpolados, fijar \(s\in[0,1]\) y usar \((1-s)R_n+sR_{n+1}\) y la correspondiente L en **toda** la fórmula. T y la diferencia centrada conmutan con esta interpolación. A fracción fija quedan índices consecutivos. Integrar luego en s incluyendo los tramos fraccionarios. Hacen falta las muestras vecinas a ambos lados. Interpolar primero el producto corresponde a otra cuadratura.

## 2. Elección de T que evita amplificar el polo inferior

La frecuencia de Verlet cumple
\(2\cos\theta-2=-h^2(m^2+6400t)\),
\(t=\sin^2(p/2)=(2-\rho-\rho^{-1})/4\), \(p=\pi-k\).
Sean \(\rho_*\) el cero inferior de \(D=1-K_1K_2\),
\(t_* = -(1-\rho_*)^2/(4\rho_*)\),
\(\kappa_*=K_1(\rho_*)\) y \(\kappa_u=K_1(-1)\). Elegir
\[
 v=\frac{\kappa_*-\kappa_u}{0,0064(1-t_*)},
 \qquad g_m=\kappa_*+vh^2(m^2+6400t_*).
\]
Entonces \(T(t)=\kappa_*-0,0064v(t-t_*)\). En la parte espectral conviene usar directamente esta última expresión. El cero inferior queda interpolado exactamente en su posición real, ligeramente fuera del continuo. El otro punto de interpolación es el **borde** superior. Los números siguientes sirven para auditar la implementación.

| Cantidad | Aproximación |
|---|---:|
| \(\kappa_*\) | 1,0004167534911323 |
| \(\kappa_u\) | −1,0004366249905068 |
| v | 312,6333403877561 |
| \(g_1\) | 1,0007293868315200 |
| \(g_{100}\) | 4,1267501573686934 |

Para el salto hay que formar la diferencia entre las dos hojas del producto
\[
 (1-\eta_B)\,\frac{K_1(\rho)-T(t)}{D(\rho)}
           [Z_R-K_2(\rho)Z_L].
\]
El numerador incluye el prefijo y la retoma con sus fases. Multiplicar el salto de R ya restado por una ganancia de una sola hoja pierde un término. El operador T es una descomposición algebraica de las trazas. No cambia el lector, el reloj ni el proyector.

### Control en masa

En el disco de radio \(r=2\,10^{-5}\) de METODO.md, usar los radios \(M_1,M_D\) de variación de \(K_1,D\), y \(t_r=(1-\rho_*+p_{\max})/r\). Por Cauchy y cancelando \(\rho-\rho_*\) antes de tomar módulos, en las dos hojas
\[
 \left|\frac{K_1-T}{D}\right|\le
 \frac{M_1/[r(1-t_r)]+0,0016|v|(1-\rho_*+p_{\max})/\rho_*}
 {|D'(\rho_*)|-M_D t_r/[r(1-t_r)]}.
\]
Se usó \(|1-1/(\rho\rho_*)|\le(1-\rho_*+p_{\max})/\rho_*\). El denominador inferior es positivo. El resultado es **≤0,50343** en \(p\le1,57\,10^{-11}\) y **≤0,55951** hasta \(p=10^{-6}\). El control del numerador en METODO.md cubre solamente el primero de estos dos intervalos.

### Control en el extremo superior

En \(k\le10^{-6}\), \(|K_1-\kappa_u|\le1,037 k\) por el disco publicado y \(|T-\kappa_u|\le0,0016 |v| k^2\).
Con el máximo de \(1/|D|\) de BANDA_COTAS.json se obtiene
\[
 |(K_1-T)/D|\le 35994\,k\le0,035994 .
\]
La estimación vale **por hoja**. En ambos extremos aún se necesita el salto completo, su regularidad y el control del tiempo tardío. Los dos coeficientes anteriores por sí solos no acotan el flujo.

## 3. Decisión de bajo coste

Probar primero Φ adelantada conservando la fase. Para \(M\) hay tres objetos concretos que medir con el mismo corte.

1. Los dos bordes de P.
2. La suma de P del interior. Su peso ya no crece con el tiempo.
3. El producto con signo \(d\cdot\delta R\) con el peso original. Registrar la regularidad del salto tras cancelar el polo, los dos extremos y una zona interior.

Una comprobación barata puede contrastar el cálculo directo y la identidad con la misma reconstrucción de prueba y repetir a doble resolución. Una discrepancia de implementación, una pérdida de sumabilidad en los extremos o una cota demasiado holgada justifican detener ese método. Comparar en la misma unidad con la referencia compartida. Si la cota resulta grande, identificar qué desigualdad perdió la cancelación. No convertirla en una medida física. El espectro de d y el de R pueden coincidir. No aplicar separación angular a ese producto. Las normas en todo el reloj pueden sobredimensionar también el término de P. Separar o restar justificadamente el prefijo en cualquier estimación que necesite esa precisión.

Si se trabaja directamente con las dos caras completas del complemento, ya se incluyeron el perfil de masa y sus cruces. La prueba separada del perfil en METODO.md sirve para control. En una descomposición explícita \(R=A+r,L=\kappa_* A+l\), sea \(d_r=l-\kappa_*r,\ W_r=r+l\). La interferencia en E dividida por \(C\gamma\) es exactamente
\[
 \frac{H_n-H_{n-1}}h-2d_{r,n}\cdot\delta A_n,\qquad
 H_n=\frac{1-\kappa_*}{2}(A_n\cdot W_{r,n+1}+W_{r,n}\cdot A_{n+1}).
\]
En Q dividida por \(2C\) es \(\mathrm{Im}(\bar d_{r,n} A_n)\). Estas dos fórmulas se obtienen expandiendo la identidad con \(g=\kappa_*, v=0\). Son una opción para separar el cálculo si hace falta.

## 4. Pruebas ejecutadas

control.py verifica con fracciones racionales la identidad de flujo, la de carga y los dos bordes en 60 ventanas sintéticas de 20 posiciones, con dos masas, cinco fracciones de paso, dos elecciones de T y tres pares de trazas. También contrasta 200 términos de interferencia. Recalcula \(K_1(-1)\) por eliminación racional sobre 160 celdas y acota las ganancias con intervalos. Las ventanas sintéticas verifican el álgebra. La validación de la señal física sigue pendiente.
