# χ preparado: conservar signo del oscilador en el error

Se reutiliza el único empalme en $s=0,02$, sin extender el final $s=0,04$. Misma malla 0,5, separación 80, fases opuestas, cargada y gemela, misma traza cúbica de 512 nodos. El primer tramo y sus incertidumbres heredadas no se modifican. Para el segundo se contrastan dos estimadores en cuatro paneles iguales de 0,005, no dos nuevas evoluciones.

## Comparación

El método anterior sustituye el operador de onda por uno positivo y trata también la masa restauradora de χ como crecimiento. Aquí se retienen con su signo las tres masas diagonales del vacío, de frecuencias 1, 1 y 100. Se acotan por módulos las demás entradas, incluido el laplaciano; la variación del fondo y el acoplamiento del error de base hacia la tangente se conservan. No se eliminan canales ni se cambia ninguna ecuación.

Para cada componente se usa $|\sin(\omega t)/\omega|\leq\min(t,1/\omega)$ para posición y $|\cos(\omega t)|\leq1$ para velocidad. Se integra la envolvente de seno por panel; el autocoplamiento positivo del panel se cierra por una serie de Neumann de 32 términos más una cola por norma de fila. Para un error de posición entrante se conserva el término de velocidad $\min(\omega^2t,\omega)P_0$. Se separa la contribución heredada de los defectos nuevos, incluyendo en cada una el acoplamiento base-tangente que le corresponde. Los límites de flujo calculados por separado no suman exactamente el conjunto por los productos cruzados.

Un control manufacturado con tres osciladores acoplados, fuerza y estado inicial no nulos se comparó con exponencial densa en puntos interiores y extremos de cada panel. Se comprobó también que el error observado por la marcha RK4 archivada, para la misma referencia empalmada, permanece dentro del presupuesto combinado.

## Resultado

Máximos por contraste E / Q en el segundo tramo. La cota de todo el intervalo suma el primer tramo archivado.

| Superficie | Segundo anterior | Segundo con signo | Anterior / con signo | Sólo heredado | Sólo defecto nuevo | Cota conjunta 0–0,04 |
|---|---:|---:|---:|---:|---:|---:|
| donante r60 | 1.1821255e-09 / 1.3939252e-10 | 6.6797187e-10 / 1.1352338e-10 | 1.7697234e+00 / 1.2278750e+00 | 6.2577315e-10 / 1.1203301e-10 | 5.3467211e-11 / 3.2428725e-12 | 8.0592529e-10 / 1.2683608e-10 |
| receptora r40 | 1.3629389e-13 / 9.7081221e-15 | 7.4557150e-14 / 7.8776614e-15 | 1.8280459e+00 / 1.2323609e+00 | 6.9714212e-14 / 7.7738033e-15 | 5.8727726e-15 / 2.2435328e-16 | 8.9733796e-14 / 8.8002752e-15 |

La máxima fracción observada de la cota en el control acoplado fue 0.9999255. Las máximas sumas de fila del operador positivo restante por componente son 1.9864284e+03 / 1.9864338e+03 / 1.6455951e+03: que desaparezca el término hiperbólico de masa en vacío no vuelve uniforme la estabilidad del operador restante, que todavía trata con valor absoluto la parte espacial y los acoplamientos.

La cota es semidiscreta, evaluada sin redondeo dirigido, para base y tangente. No incluye resto finito en el empalme ni cota espacial continua. No se extrapola a una ventana de misión. No se habilita piloto.

Siguiente decisión: calcular si también puede conservarse el signo del laplaciano junto con las masas en un operador de vacío y si el acoplamiento residual admite un presupuesto localizado. Si no hay ganancia defendible para un horizonte relevante, no repetir el encadenado ni abrir una descarga. Mantener por separado el error espacial y la preparación finita.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/oscilador_signado_chi_20261202/comparar.py
```

Dos clones limpios produjeron el mismo archivo. SHA-256 sin comprimir: `f59d4141d087c735f7f93096bc288fa5a558ee9011af05786dc6fb443596d0b9`.
