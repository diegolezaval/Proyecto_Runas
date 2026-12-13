# Historia de fuerza, medida temporal y controles

## 1. Alcance exacto de la réplica

El [prerregistro](../../carga_lenta_adelantada_20261205/PRERREGISTRO.md) exige los tres contrastes con incertidumbre. Se mantiene el dominio abierto del [protocolo](../PAR_PROTOCOLO.md). No se seleccionó una fase, ventana ni parámetro de señal a partir de los bloques reservados. Las retomas de esos bloques son datos de esta medición histórica. Siguen sin servir como justificación de una envolvente para el futuro.

[retomar.py](propio/retomar.py) carga el ZIP reconstruido por el [lector de ocho partes](../residuos_abiertos_20261208/reconstruir.py). Usa el paso de [crecer.c](../crecer.c), las dos geometrías de [par.py](../par.py) y los [acoplamientos del integrador](../separacion_ligado_real/correccion_fuerza/FUERZAS.json). En `record` elimina columnas sin uso y añade el escalar del tercer modo. La proyección se calcula por recurrencia con los centros de los intervalos de [modo 3](../tercer_modo_fisico_20261210/RESULTADO.json). No se altera el integrador. Las huellas de q y v son de los bytes C, con la celda 0 y hasta `top` inclusive. Se cotejan al inicio y cada 100 unidades. En la fila de empalme solo se corrige la posición auxiliar de la adelantada una vez. Se comprueban las caras y los coeficientes auxiliares de la unión en 600.

El reloj físico arranca en 0 o en −384. Sean $h=0.001$, $N=900000$, $c=63.209155810178025$, $C=4\pi60^2/0.025$ y $\gamma_\Phi=1$, $\gamma_\chi=1/2$. El lector toma las muestras proyectadas de las caras hasta 900. Para la derivada centrada del último índice, Verlet sincronizado da la identidad $q_{N+1}-q_{N-1}=2h v_N$ en aritmética exacta. También vale para cualquier proyección espacial fija. El término instantáneo del lector es $\operatorname{diag}(0,1)$ en el orden izquierda, derecha porque $K_1(0)=K_2(0)=0$. [prefijo.py](propio/prefijo.py) proporciona únicamente el término derecho de esa identidad al cálculo de la derivada y usa cero como entrada izquierda de relleno. No calcula una fuerza en un instante nuevo ni produce una retoma más allá de 900. El inverso discreto por FFT aproxima una convolución causal, con error de redondeo y de periodicidad pendiente. Se repite con los exponentes 18 y 21 del [lector](../leer_par.py). El balance mantiene la lectura archivada hasta 899,999 y añade el trapecio nuevo de orden 21. Las diferencias con la relectura por proyección registrada se entregan por separado.

## 2. Continuación desde dos cortes

Para $\varphi=\pm2\arcsin(h\sqrt{m^2+6400\sin^2(p/2)}/2)$ se usa $e^{-in\varphi}$ en síntesis. La densidad del corte $t$ se obtiene de la historia estricta con su propia fase, más la media muestra y el resolvente espacial proyectado de la retoma. En las dos caras, antes de formar el salto, el segundo sumando tiene la forma

$$
 e^{it\varphi/h}\left[\frac{q_t}{2}+
 G(\lambda)\frac{v_t-i(\sin\varphi/h)q_t}{h}\right].
$$

Se usa el [mismo Green abierto](../continuo_global_20261213/METODO.md) en ambas hojas. La integral empieza siempre en 900. El corte de 600 da $X$, la historia hasta 900 da $Y$. Ambos usan la misma corrección de los auxiliares del lector. La columna del tercer modo se quita en el intervalo estricto de 600 a 900 y en el término regular de la retoma en 900. El estado en 600 para $X$ ya traía la correspondiente parte regular. Se reportan las proyecciones reconstruidas, sin certificar aún el error de atribución física de esa separación.

Por linealidad, $F=Y-X$ mide en el modelo el efecto sobre la continuación del cambio de historia y estado entre cortes. Incluye los efectos de la fuerza hasta el instante de sincronización, las convenciones de media muestra y las diferencias numéricas de ambas reconstrucciones. No mide el trabajo de una fuente aislada. Por polarización,

$$
 \mathcal Q(Y)=\mathcal Q(X)+\mathcal Q(F)
       +\mathcal B(X,F)+\mathcal B(F,X).
$$

El término simétrico de la primitiva se distribuye por mitades. Las dos orientaciones del resto se conservan por separado. Las diferencias entre preparaciones se forman antes de reducir. La ventana alta B se retira de **ambas** densidades en la cuenta principal. El [balance de B de 600](../balance_B_corregido_20261212/evidencia/BALANCE.json) cubre su definición libre anterior. No se extiende automáticamente a la parte nueva inducida por $F$. El control `TRANSPUESTA` sí incluye B y suaviza las dos últimas bandas de cada punta hasta cero. El cambio incorpora ambas modificaciones.

## 3. La medida del tiempo

En [calibracion.py](../../calibracion_ciega_lector_20261207/calibracion.py), `face` forma los productos en las muestras y `integ` integra por trapecios los flujos y el momento. La integral previa de la cola interpolaba los campos y velocidades antes de formar productos. Se calculan las dos reglas. La cuenta principal reproduce la regla del prefijo. Sean $a=e^{i\varphi}$, $b'=e^{-i\psi}$, $z=ab'$ y $K=\pi\delta+1/2+(i/2)\mathrm{PV}\cot((\varphi-\psi)/2)$. En cada celda, los pesos del producto y de su parte proporcional a la fracción de paso son

$$
 (q,j)_{\rm interp}=\left((1+z)/3+(a+b')/6,\ (1+a+b')/12+z/4\right),
 \qquad (q,j)_{\rm trap}=\left((1+z)/2,\ z/2\right).
$$

Con $zK=K-1$ se obtiene $q_{\rm trap}K=K-1/2$. Al trasladar la derivada al primer factor, el resto $j-z\,dq/dz$ de la regla del trapecio se anula. La derivada se toma antes de multiplicar por la fase del corte. [cuenta.py](propio/cuenta.py) deshace la combinación de la regla interpolada en la salida del árbol usando sus mismas dos cuadraturas y su delta continua. [transponer.py](propio/transponer.py) mueve la derivada al otro factor e incluye la derivada del seno en la velocidad. El [método en la base](../continuo_global_20261213/METODO.md) especifica los observadores, la continuación exterior y el cálculo del valor principal.

Sean $S=L+R$, $d=L-\kappa R$, $\alpha=(1-\kappa)/(1+\kappa)$, $\beta_d=-2/(1+\kappa)$. Se tiene $R-L=\alpha S+\beta_d d$. Para la parte proporcional a S, sea $B_n=\Re\overline S_n S_{n+1}$, $T_n=nh-c$. Entonces $\Re\overline S_n\delta_t S_n=(B_n-B_{n-1})/(2h)$. En el continuo que decae, los dos términos de borde y el interior de la primitiva del momento son

$$
 -\frac{C\gamma\alpha}{4}
 \left[T_N B_{N-1}+T_{N+1}B_N+2h\sum_{n\ge N}' B_n\right].
$$

La prima da medio peso a N. Para E se usa $-C\gamma\alpha(B_{N-1}+B_N)/4$. La carga de Φ usa $2Ch\Im\sum'\overline d R$. Se comprueba la diferencia de colas contra 128 trapecios directos, incluida la velocidad centrada. La transposición y la variación de malla son pruebas numéricas de consistencia. Quedan sin cerrar los radios continuos entre muestras espectrales, la aritmética del Green y el centro de masa, las puntas omitidas y el límite temporal general. Los controles por intervalos de χ se describen [aparte](UMBRAL.md).
