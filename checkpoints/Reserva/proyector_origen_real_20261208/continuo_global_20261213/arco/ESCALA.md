# Cómo ampliar la integral sin perder los términos que se cancelan

Esta es una propuesta para el siguiente cálculo. Los números del bloque ya evaluado se encuentran en el informe. Las fórmulas de esta página no añaden resultados al balance.

## 1. Una sola partición

Para la forma bilineal real del pulso, sea $F(B)=B_*(B,B)$ y $C(B,G)=B_*(B,G)+B_*(G,B)$. El contraste de pulsos se aplica por separado a cada expresión. Con las ventanas de VALOR_PRINCIPAL.md,

$$
 F(X)=\underbrace{F(A)+C(A,Z)}_{\text{CONTINUO.json, bloque}}+C(A,D)+F(Z+D).
$$

Si se usa esa igualdad, $D$ es el exterior de I **dentro del complemento libre de B**. Mantener juntos los bordes de $Z+D$ evita introducir dos saltos artificiales, cuyo primer momento por separado podría ni siquiera converger. Puede ser más eficiente evaluar la forma global de una vez y verificarla por diferencias. En ese caso el bloque sirve de prueba de implementación.

## 2. Las dos esquinas de A con D

En una esquina de I, sean x e y distancias en p al mismo extremo hacia dentro y hacia fuera. Para signos iguales $g=|1-e^{i(\varphi-\psi)}|\ge b(x+y)$, donde b se obtiene de la dispersión en el **pequeño vecindario** elegido. La máscara cumple $w\le(64x/0.04)^2$ y, para el extremo temporal de τ=900,

$$
 |w K_M|\le (64/0.04)^2\big(838x/b+0.001/b^2\big).
$$

Por tanto en un cuadrado de lado r pueden integrarse los factores físicos con sus supremos, los dos jacobianos y un área $r^2$. En vez de una cota global, medir los supremos en cada borde y reducir r hasta alcanzar el radio requerido. Los rectángulos vecinos se pueden agrupar por distancias en progresión geométrica. Fuera de la esquina se conserva el signo con la regla de los dos extremos. Para todo corte final arbitrario no se puede sustituir ese corte por 900 en el numerador. Trasladar el peso al factor A mediante la derivada y usar Parseval en el solape. Para signos opuestos ya existe una separación estricta.

El signo de los cruces interiores justifica empezar por el extremo inferior del bloque. El signo del cruce con el exterior aún se desconoce. Los datos Q100 de este adjunto valen en [0,01, 0,05]. Para ampliar hay que adaptar el radio de Weyl, el grado, los centros del reloj y el control del residuo. En particular, el límite de fase local de la expansión de la historia no vale automáticamente en todo el espectro.

## 3. Escalar el valor principal

El código de referencia calcula las interacciones de dos mallas por bloques de memoria. Para todo el espectro conviene mantener el cálculo directo cerca de la diagonal y comprimir los grupos separados. Con $u=\tan(\varphi/2)$ y $v=\tan(\psi/2)$ el núcleo real es $(1+uv)/(2(u-v))$. Si un grupo en u está centrado en $u_0$ y $|(u-u_0)/(u_0-v)|\le\eta<1$, usar

$$
 \frac1{u-v}=\frac1{u_0-v}\sum_{j=0}^{d-1}
   \left(-\frac{u-u_0}{u_0-v}\right)^j+
 \frac1{u-v}\left(-\frac{u-u_0}{u_0-v}\right)^d.
$$

La última expresión da el error relativo $\le\eta^d$ antes de tomar módulos. Por ejemplo, $d=56$ y $\eta\le1/2$ dan menos de $1.4\,10^{-17}$ por entrada. Propagar con la suma absoluta de cada bloque y añadir el redondeo de sus contracciones. Mantener la misma matriz y su traspuesta con signo opuesto en las dos orientaciones de las mallas. Conservar la integral de Dirac aparte. Verificar primero la compresión contra el cálculo directo de este adjunto. No se ha medido el ahorro de esta variante.

## 4. Qué decide

Cada cola se suma al prefijo del mismo pulso respetando el centro c. La comparación de centroides es la diferencia de $c+M_a/E_a$ y $c+M_o/E_o$ con intervalos de energías totales positivas. Los E de una interferencia pueden ser negativos y no son denominadores. El cierre del continuo libre por sí solo no acredita la ausencia de entrada tardía causada por la fuerza. Las tres desigualdades del prerregistro exigen margen frente a todas las incertidumbres.
