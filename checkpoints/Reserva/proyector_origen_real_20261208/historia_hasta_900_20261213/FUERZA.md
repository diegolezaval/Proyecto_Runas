# Sensibilidad a la fuerza en 900

Esta prueba algebraica usa exclusivamente q y v en 900. No calcula otra trayectoria. El propósito es valorar cuánto pesa la parte conocida en el instante de corte. El contraste de interés sigue siendo el de la señal física completa.

En la retoma, denote $a+ib=\Phi$, $z_\chi=\chi$ y $r=a^2+b^2$. De los [acoplamientos registrados](../separacion_ligado_real/correccion_fuerza/FUERZAS.json) se obtiene

$$
 k=2Br+Gz_\chi+\tfrac12 Mz_\chi^2,\qquad
 S_0=(-ka,-kb,-(G+Mz_\chi)r).
$$

Se evalúa $T_0=DS(q)v$ en ese mismo estado. No se reemplaza $S_1-S_0$ por $hT_0$ en la señal física. Sea $U$ la suma de 50 enteros entre 0 y 5999 con el mismo peso para cada tupla. La notación de esperanza es sólo una forma de escribir una suma finita. Definimos la referencia

$$
 V_j=(S_0+jhT_0)\,\Pr(U\ge j).
$$

Tiene $V_0=S_0$, soporte máximo 299950 y se calcula por fórmula cerrada. En la serie de la fuerza el índice cero pesa la mitad. La identidad exacta es $S=V+(S-V)$. La última parte contiene el primer incremento real y toda desviación posterior, además de los cruces. No hay observaciones nuevas de esa parte.

## Polinomio sin polo auxiliar

Para $z=e^{i\varphi}$, $D=6000$, $n=50$, $u=(1-z^D)/(D(1-z))$, $v=zu'(z)$, se tiene $\mathbb E z^U=u^n$ y $\mathbb E(Uz^U)=nv u^{n-1}$. Sumando los términos omitidos por el corte en cada tupla,

$$
 \tfrac12 V_0+\sum_{j\ge1}z^j V_j
 =\frac{1+z}{2(1-z)}S_0+\frac{hz}{(1-z)^2}T_0
 - z\left[\frac{u^n S_0}{1-z}
 +hT_0\left(\frac{nv u^{n-1}}{1-z}+\frac{u^n}{(1-z)^2}\right)\right].
$$

El lado izquierdo es un polinomio, incluso en $z=1$. Los dos primeros términos del derecho sobre la banda son $(i\sin(\varphi) S_0/h-T_0)/(h(m^2+\lambda))$, la combinación de frontera empleada antes en 600. El último corchete está incluido en el cálculo. Como $|1-z|\ge hm$, $|u|\le1/(3m)$ y $n|v|\le299950$, [ventana.py](propio/ventana.py) da mayorantes racionales de los dos coeficientes del corchete y comprueba 96 identidades exactas en sumas más pequeñas. La elección de ancho fija sólo una referencia con corrección pequeña en las bandas. No se ajusta al resultado de los pulsos. Los mayorantes del corchete no son cotas de $S-V$ ni del error del resolvente.

Se aplica el resolvente abierto y la proyección regular a las seis componentes, con la fase de la retoma de 900, en la malla fina. Se calculan el aporte propio, las dos interferencias y la forma conjunta por la misma regla de trapecios. [VENTANA.json](evidencia/VENTANA.json) recoge los controles y [SENSIBILIDAD.json](evidencia/SENSIBILIDAD.json) contiene la forma cuadrática. En ese archivo `base` ya es la continuación libre desde 900 y `conjunto` la incluye una vez. No se añade su subtotal al escenario principal. No hay permiso implícito para un paso M2 posterior.

## Control en los dos cortes intermedios

[cortes.py](propio/cortes.py) vuelve a formar el prefijo hasta cada retoma de 600, 700, 800 y 900. El inicio de la cola se mantiene fijo en 900. Con la geometría estática a 2 200 000 se evalúan las observaciones de q, v, $S_0/m^2$ y $T_0/m^2$ por separado. En masa se sustituye q por $q-S_0/m^2$ y v por $v-T_0/m^2$ sólo en el término con Green. La media muestra y el prefijo se conservan. Se emplea la parte algebraica de frontera, sin el pequeño corchete de la referencia finita. La tabla incluye los centros del salto y del perfil, con proyección numérica del tercer modo. Se calcula el término principal de la integral de masa para los mismos dos cortes en frecuencia del informe. Los cuatro valores son diagnósticos de una componente. No se usa la amplitud entre retomas como error del futuro.
