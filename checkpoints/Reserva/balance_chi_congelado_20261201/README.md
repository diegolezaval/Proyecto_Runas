# Balance del contacto con χ preparado: referencia congelada

Diagnóstico del descuadre en la pantalla tangente anterior, no evolución M2. Se fijaron los mismos estados de donante cargada, gemela y receptora, la misma caja, la preparación, las fases ±π/2 y la ventana s≤4. Se reprodujeron los inventarios archivados bit por bit en 16 trayectorias: separaciones 80, 100 y 120 con malla 0,5 y una comparación de malla 1 para d=80, paso de marcha 0,005. Cuatro trayectorias d=80 en malla fina se volvieron a ejecutar con muestreo del balance reducido de 0,08 a 0,04. Se comparan las dos esferas con el flujo saliente en las caras de las correspondientes máscaras de celdas. El solapamiento se conserva como inventario separado; se incluye en cada balance independiente y no se suma como entrega doble.

## Identidades del volumen finito

Usamos el vector canónico $B=(\sqrt{2}\Re\Phi,\sqrt{2}\Im\Phi,\chi)$ y la velocidad de archivo $U$. La perturbación canónica es $x$, con velocidad $v$ y aceleración $a$. El laplaciano discreto es $L$, el gradiente del potencial es $G$ y su Hessiano es $H$. La forma $[X,Y]=2\Im(\overline{X_\Phi}Y_\Phi)$ define el canal de carga. $D(X,Y)$ es la densidad bilineal de gradientes, asignada mitad a cada celda vecina y con el término completo apropiado en pared Dirichlet. Las densidades tangentes son $\delta e=U\cdot v+G\cdot x+D(B,x)$ y $\delta q=[x,U]+[B,v]$.

Para cada cara se multiplica la media de las dos celdas por la derivada en dirección hacia el índice superior. En E se usa $-v_f\cdot\nabla_n B-U_f\cdot\nabla_n x$; en Q, $-[x_f,\nabla_n B]-[B_f,\nabla_n x]$. Se orienta el flujo hacia fuera de la máscara. Las fuentes esperadas con B y U fijos son:

$$
S_E=U\cdot(a-Lx)+(G-LB)\cdot v-D(U,x), \qquad
S_Q=[v,U]-[x,LB]+[B,a-Lx].
$$

Se comprueba con una vía independiente: diferenciar el inventario con la base fija y sumar el flujo por caras, sin usar esas expresiones para calcular ni el inventario ni las caras. En cada muestra también se restituyen los términos que faltan si se impone en esa instantánea $B'=U$, $U'=LB-G$ y $a-Lx=-Hx$. Su suma cancela la fuente instantánea a redondeo. Esto **no** construye una trayectoria de fondo real ni acota el error al utilizar una tangente congelada.

La identidad integrada es $\Delta I+F_{\rm esfera}=\int S\,ds+(F_{\rm esfera}-F_{\rm caras})+\epsilon_{\rm trapecio}$. La diferencia esfera–caras también incluye que representan fronteras distintas; no es una cota validada de cuadratura para la esfera. Se conservan tanto el máximo de $|\dot H(0)|$ evaluado en la dirección U como el de $|LB-G|$. Son diagnósticos instantáneos sin pretensión de recinto temporal.

## Resultado

Los inventarios reproducidos coinciden exactamente con la entrega anterior. El muestreo grueso por trapecios no basta: su residuo máximo (E / Q) es 1.0578115e-05 / 1.1739681e-05 y, para d=80, reducir el paso de balance de 0,08 a 0,04 incluso cambia el signo de la fuente aparente en la receptora. Se conservan ambos registros como control negativo.

El balance se resuelve sin esa pérdida de información usando momentos de la marcha. El integrador acumula el trapecio de $x$ en **cada** paso; para las otras dos variables usa sus incrementos cinemáticos exactos: la integral de $v$ es $x_4-x_0$ y la de $a$ es $v_4-v_0$. Flujo y fuente son formas lineales en esos tres momentos. El balance discreto integrado cierra por construcción de la identidad y se comprueba con implementaciones separadas de fuente, caras e inventario. Cerrar así no demuestra convergencia al continuo ni vuelve física la fuente congelada. Los resultados por momentos coinciden para los dos muestreos en d=80. El máximo residuo absoluto de las dos comprobaciones instantáneas fue 1.5178830e-18. Los máximos de la derivada inicial del Hessiano por componente y de la aceleración de fondo por componente fueron 1.3353892e+03 y 8.5539162e-01, en las unidades del modelo. El archivo conserva sus componentes por caso.

Máximos absolutos entre ambos balances para cada contraste (cargada menos gemela, parte impar en la fase). En cada celda: E / Q. El paso de balance es de integración de observables; la marcha sigue a 0,005.

| Separación | Malla | Paso balance | Fuente congelada | Esfera menos caras | Residuo por momentos |
|---:|---:|---:|---:|---:|---:|
| 80 | 1.0 | 0.08 | 9.1320653e-06 / 1.0113054e-05 | 2.4202761e-14 / 1.2498066e-20 | 4.2368191e-21 / 6.7812267e-21 |
| 80 | 0.5 | 0.08 | 9.0483544e-06 / 1.0044987e-05 | 5.0877288e-15 / 3.4827377e-21 | 8.4699159e-21 / 6.7729549e-21 |
| 80 | 0.5 | 0.04 | 9.0483544e-06 / 1.0044987e-05 | 5.0877288e-15 / 3.4827377e-21 | 8.4699159e-21 / 6.7729549e-21 |
| 100 | 0.5 | 0.08 | 2.1141644e-06 / 2.3548477e-06 | 2.8873673e-21 / 5.4460890e-23 | 4.3344264e-22 / 1.0753348e-23 |
| 120 | 0.5 | 0.08 | 5.3182610e-06 / 5.9122427e-06 | 1.8879025e-19 / 2.0419714e-19 | 1.9060309e-21 / 2.5421328e-21 |

El valor máximo de los términos de fuente fue 9.1320653e-06 / 1.0113054e-05; el de la diferencia entre fronteras fue 2.4202761e-14 / 2.0419714e-19 y el del residuo por momentos 8.4699159e-21 / 6.7812267e-21. No se corrige el flujo publicado restándole esta fuente: es un defecto de la referencia congelada, no trabajo de preparación ni entrega física atribuible a la Reserva. No se habilitan descarga piloto ni recarga. Los umbrales se mantienen: E > 1,66414371e-6 y Q > 1,84762579e-6 en r60 con entrega útil neta y control pasivo.

Siguiente comprobación barata: construir una referencia variable local con las velocidades y aceleraciones de arranque, contrastar su residuo dinámico con el caso congelado en una subventana pequeña y comprobar si hay un presupuesto defendible de error para el flujo de ambas superficies. La cancelación instantánea no autoriza extrapolar a s=4. Si no se puede controlar ese error, registrar el límite sin ampliar el ensayo.

## Reproducción

Desde un clon limpio con los mismos archivos de entrada, ejecutar:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/balance_chi_congelado_20261201/auditar.py
```

Se utilizaron dos clones limpios. SHA-256 de `resultado.json` sin comprimir: `728feb1a35fadeb1481e4d3034077ad52f506dfb554a96ae91590902c78bec23`. La fuente, flujo, error de superficie y residuo firmado se conservan en `resultado.json.gz` para cada máscara y canal.
