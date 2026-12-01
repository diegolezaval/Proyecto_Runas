# Referencia variable corta para el contacto con χ preparado

Se apoya en el [diagnóstico del balance congelado](../balance_chi_congelado_20261201/README.md). Aquí se permite que cambien el fondo y sus coeficientes de reacción. Se conserva el mismo estado de arranque, la perturbación por preparación de χ, donante cargada y gemela, fases opuestas, ambas superficies y el contaje independiente de cada máscara. Se examinan las separaciones 80, 100 y 120 con malla 0,5, además de malla 1 para separación 80. No se integra M2 ni se extiende la pantalla a s=4.

## Cálculo

Con posición canónica $B$ y velocidad $U$, se define $F(B)=LB-G(B)$ y $J(B)=L-H(B)$. El fondo cúbico parte de $(B_0,U_0,F(B_0),J(B_0)U_0)$; la tangente cúbica, de $(x_0,v_0,J(B_0)x_0,J(B_0)v_0-\dot H_0x_0)$. Se compara con un fondo de deriva lineal que parte con la misma velocidad y una tangente cúbica que omite $\dot H_0$. Este control no es el resultado congelado de s=4.

Se forman ambos residuos completos en coeficientes polinómicos: $R=B''-LB+G(B)$ y $r=x''-Lx+H(B)x$. Se valida la reacción por evaluación directa y diferencia finita y se comprueba la cancelación de sus coeficientes constante y lineal para la referencia cúbica. En cada intervalo se usa la suma por coeficientes $\sum_i\|c_i\|(s_{\max}/0.04)^i$ celda a celda, luego se obtienen norma máxima y L2 del volumen. Esta envolvente describe el residual de los polinomios en la malla; no usa redondeo dirigido y **no es una cota de error de la evolución**.

Se proyectan sobre cada volumen las fuentes de energía $x'\cdot R+B'\cdot r$ y carga $[x,R]+[B,r]$. En las superficies se calculan por separado los flujos tangentes salientes de los polinomios con 512 nodos angulares y el interpolante cúbico anterior. En el tiempo se usa Gauss de orden 7; capta el grado de los polinomios integrados. La fuente proyectada es un defecto firmado de balance: no es flujo ni cota de su error. La cuadratura e interpolación de superficie no quedan certificadas.

## Resultado

Los máximos de fuente y flujo se calculan sobre ambas superficies y los contrastes impares en fase de cargada menos gemela. Los máximos de residual L2 se toman sobre los casos individuales. No se compara un flujo de la ventana corta con el de otra duración como si fueran la misma misión.

| Ventana s | Modelo | Residuales L2 base / tangente | Fuente proyectada E / Q | Flujo de esfera E / Q |
|---:|---|---:|---:|---:|
| 0.005 | deriva_lineal | 6.452325e+01 / 2.664011e-02 | 1.144055e-07 / 9.777792e-07 | 1.246415e-16 / 2.121741e-20 |
| 0.005 | local_cubica | 2.659722e-02 / 2.652847e-02 | 1.196726e-09 / 1.072201e-09 | 1.246415e-16 / 1.414450e-20 |
| 0.01 | deriva_lineal | 6.764362e+01 / 1.066130e-01 | 1.818388e-06 / 3.915377e-06 | 4.318746e-16 / 3.394310e-19 |
| 0.01 | local_cubica | 1.067210e-01 / 1.063901e-01 | 1.151217e-08 / 8.630477e-09 | 4.320309e-16 / 2.262644e-19 |
| 0.02 | deriva_lineal | 7.965136e+01 / 4.282272e-01 | 2.911728e-05 / 1.569559e-05 | 1.595596e-15 / 5.429584e-18 |
| 0.02 | local_cubica | 4.297377e-01 / 4.277856e-01 | 1.237590e-07 / 6.988967e-08 | 1.598713e-15 / 3.618918e-18 |
| 0.04 | deriva_lineal | 1.273366e+02 / 1.730014e+00 | 4.672876e-04 / 6.305506e-05 | 6.130419e-15 / 8.683308e-17 |
| 0.04 | local_cubica | 1.744913e+00 / 1.729195e+00 | 1.533872e-06 / 5.726511e-07 | 6.182518e-15 / 5.786244e-17 |

El soporte local de la comparación no acredita entrega de energía y carga. La fuente de defecto y la convergencia del residual de un polinomio no indican por sí solas cuánto error mide una esfera: falta una ganancia que lleve las dos fuerzas de residuo a la traza de ambas superficies, con una cota adicional para el truncamiento de la tangente frente a la perturbación finita. No se autoriza ampliar la ventana ni abrir piloto.

Siguiente comprobación: presupuestar el efecto acumulado del residuo con una prueba corta de propagación sobre la misma malla (separar base y tangente, y validar un control de traza), antes de intentar un intervalo mayor. Si la cota global no es informativa, probar si una descomposición local alrededor de las superficies permite justificarla, sin usar los valores firmados como cota.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/referencia_variable_chi_20261201/medir.py
```

Dos clones limpios dieron el mismo resultado. SHA-256 de `resultado.json` sin comprimir: `4b002ef12bf71848941ebd9f09ff61986761c587e2c69272768546dae0c1872a`.
