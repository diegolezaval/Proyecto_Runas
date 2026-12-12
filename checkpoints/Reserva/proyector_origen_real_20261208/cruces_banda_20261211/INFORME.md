# Reserva · cruces del corte suave en r=60

> **Resultado histórico.** El lector de estos recintos usó un desfase de un índice en los radios de proyección. No volver a cargar estas partidas: el [balance corregido](../balance_B_corregido_20261212/INFORME.md) las sustituye.

**Dictamen.** Se reproduce \(1,365\times10^{-14}\) E·τ para los dos cruces con el complemento **dentro de I**. Se acota además el cruce con un tramo exterior pegado al borde superior. No queda acotado el cruce con todo el continuo exterior, para cortes arbitrarios, al nivel necesario para decidir el presupuesto. No se demostró divergencia.

La rama seguía en `fa9b9d31` al comenzar la revisión; las tres huellas del adjunto coincidieron. El programa independiente reproduce las nueve entradas del momento por orientación y total, y los ocho coeficientes temporales, a las cifras que publica el adjunto. Se usan los 4096 recintos locales dirigidos de esa revisión, no sólo los máximos globales.

## Cruces interiores verificados

En E·τ, sumando Φ y χ y sus dos signos de frecuencia en cada columna. Cada entrada se redondea hacia arriba **después** de calcularla; el total usa las cifras no redondeadas.

| Pulso | \(\overline U_B V_{R_I}\) | \(\overline U_{R_I} V_B\) | Suma |
|---|---:|---:|---:|
| Original | 3,392×10⁻¹⁵ | 3,440×10⁻¹⁵ | 6,832×10⁻¹⁵ |
| Adelantada | 3,376×10⁻¹⁵ | 3,438×10⁻¹⁵ | 6,813×10⁻¹⁵ |
| Ambos | 6,767×10⁻¹⁵ | 6,878×10⁻¹⁵ | **1,365×10⁻¹⁴** |

Aquí \(B=\eta G\) y \(R_I=\mathbf1_I(1-\eta)G\). No se vuelve a sumar el autoaporte de \(B\), 1,143×10⁻¹⁴ E·τ, ya contabilizado.

## Cruces exteriores: parte acreditada

Con \(h=0,001\), \(c=63,209155810178025\), y \(t_0=0,-384\), se pone todo el peso temporal en el factor suave. Si \(N\) denota la norma espectral con medida \(d\theta\), resulta
\[
H(A)=(|t_0-c|+2h)N(A)+hN(A'),\quad
|M_{B,R_e}|\le\alpha L_T(V_{R_e})+\beta L_T(U_{R_e}),
\]
donde \(L_T(z)=(h\sum_{\tau_n\ge900-h}|z_n|^2)^{1/2}\), \(\alpha=C\gamma\sqrt{2\pi h}\,H(U_B)\) y \(\beta=C\gamma\sqrt{2\pi h}\,H(V_B)\). La normalización del salto ya incluye \(1/(2\pi i)\). La suma absoluta acota cualquier tramo posterior a 900 y sus cortes fraccionarios. No se deriva el factor exterior ni se usa una norma de un producto en lugar de dos normas de factores. Ambos productos usan el mismo reloj y la misma descomposición con fase.

Se encierra el tramo exterior \(0<x=\theta(0)-\theta(k)\le5,99\times10^{-15}\), dentro de la meseta terminal ya certificada. Para adaptar esos recintos al salto proyectado actual se corrige la **parte regular** de la retoma al retirar q y v del modo 3, sin tocar el prefijo ni contar de nuevo el empalme. Se encierran, en ambas hojas conjugadas, el numerador firmado \(e_R-K_2 e_L\) y el denominador del lector con 64 subdivisiones en \(0\le k\le10^{-6}\). El modo se mantiene fuera de la norma continua: el término calculado es el cambio regular del salto y no una línea persistente. En este tramo el lector da \(\sup|R_3|<0,002906\), \(\sup|\Im R_3|<0,0001898\) para la respuesta por unidad de proyección espacial, y \(\sup|D^{-1}|<3,4710\times10^4\). Se usa \(|K_1-\kappa|\le1,037 k\) y \(x\ge0,006k^2\) para conservar el factor \(\sqrt x\) de \(d\). Así se integran directamente los cuadrados de los límites \(A+B\sqrt x\) y se toma Parseval sobre el retículo completo, que domina la norma de la cola.

| Pulso | \(\overline U_B V_{R_{e,\mathrm{terminal}}}\) | \(\overline U_{R_{e,\mathrm{terminal}}}V_B\) | Suma (E·τ) |
|---|---:|---:|---:|
| Original | 1,455×10⁻¹⁴ | 1,508×10⁻¹⁴ | 2,962×10⁻¹⁴ |
| Adelantada | 1,823×10⁻¹⁴ | 1,900×10⁻¹⁴ | 3,722×10⁻¹⁴ |
| Ambos | 3,277×10⁻¹⁴ | 3,407×10⁻¹⁴ | **6,684×10⁻¹⁴** |

## Qué falta para decidir

El primer hueco al alejarse del borde superior empieza inmediatamente tras \(x=5,99\times10^{-15}\): \(k\approx7,737\times10^{-7}\) en Φ y \(k\approx9,782\times10^{-7}\) en χ, hasta \(2,5\times10^{-5}\). También queda sin cubrir \(5\times10^{-5}<k<\pi\), incluido el otro extremo. Los diagnósticos con dos cierres y seis evaluaciones de semieje son puntuales; no encierran la integral entre nodos ni toda la cola. No se reutiliza la envolvente antigua calculada con el enlace FV previo a la fe de erratas. Los tres bloques 600…900 son controles finitos, no sustituyen a una suma cuadrática tardía de los factores separados.

El primer factor a certificar es **\(V\) exterior en Φ** para ambos pulsos, por sus coeficientes 15,122 y 17,230 (frente a 0,27891 y 0,31964 para \(U\)). Incluso si una sola fila usara todo el máximo compartido de 6,74×10⁻⁶ E·τ, esta prueba necesitaría del orden de \(4,46\times10^{-7}\) original y \(3,91\times10^{-7}\) adelantada para su \(L_T(V)\); son escalas de descarte para el método, **no saldos asignados**. Hay que certificar también \(U\) y los dos factores en χ. El dato mínimo es una cota de \(L_T(U),L_T(V)\) por pulso y campo, para el continuo proyectado en los tramos que faltan y separado de los modos. Una vía suficiente, sin derivar ese continuo, es encerrar por tramos \(\int(|U|^2,|V|^2)\,d\theta\) del **salto completo** con Weyl abierto, prefijo y retoma, ampliando las cajas publicadas. Si Parseval sobre todo el reloj es demasiado amplio, se necesita el recinto restringido a \(\tau\ge900-h\) o una cota directa y firmada del cruce. Un cierre finito alternativo o el término aislado de Weyl no dan ese dato.

No se asigna el margen del presupuesto a la fuerza. Quedan separados el autoaporte del complemento, las líneas persistentes, la fuerza futura, sus interferencias y el error del lector. El cargo nuevo de la línea 3 sigue en cero. M2, donantes, piloto y automatización siguen en pausa.

[Tabla reproducible](RESULTADO.json) · [Recibo](RECIBO.json) · [Reproducción](reproducir.sh).
