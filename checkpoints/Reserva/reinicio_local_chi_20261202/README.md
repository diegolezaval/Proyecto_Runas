# Un reinicio local para la referencia de χ preparado

La comparación usa separación 80, malla 0,5, las cuatro combinaciones cargada/gemela y fases opuestas, y termina en $s=0,04$ como el control anterior. No se extiende el horizonte. Se mide en r60 y r40 con **la misma** traza bicúbica de 512 nodos e idénticos paneles temporales: 0,005, 0,01, 0,02, 0,03 y 0,04. Como control de consistencia se conserva también la suma ponderada recuperada del archivo previo, que no contiene el corte 0,03.

## Cómo se conserva el error

Se contrapone una sola referencia cúbica a dos referencias cúbicas con empalme en 0,02. El segundo polinomio parte de la posición y velocidad del primero y recalcula aceleraciones y derivadas locales a partir de la ecuación. El posible salto de redondeo del empalme se suma a las envolventes iniciales. No se reinicia ningún error a cero. Para un operador positivo $A$ y márgenes entrantes $P_0,V_0$, el estado recibe $C(A,t)P_0+S(A,t)V_0$ y la velocidad $A S(A,t)P_0+C(A,t)V_0$, con $C,S$ las series pares e impares del operador de onda. Se añade el forzado de cada residuo y el acoplamiento de error de base hacia la tangente. Se comprueba el transporte en una caja pequeña contra una exponencial densa y se conserva el cierre del tubo de base.

Para integrar el presupuesto se toma el límite de tasa del extremo derecho de cada panel y se multiplica por la duración de ese panel, no por el tiempo total. Se aplica a ambos métodos. Los flujos nominales se integran con Gauss de orden 4 por panel. Por separado una marcha RK4 del **mismo sistema semidiscreto** a pasos 0,001 y 0,0005 sirve de control independiente de posición, velocidad y flujos: las discrepancias observadas quedan por debajo de los respectivos mayorantes, no son una certificación adicional.

## Resultado

Cotas integradas del contraste, E / Q:

| Superficie | Control de archivo ponderado | Tramo único, paneles iguales | Con reinicio | Cociente único / reinicio |
|---|---:|---:|---:|---:|
| donante r60 | 8.5717855e-09 / 1.0328960e-09 | 5.2048338e-09 / 6.2043552e-10 | 1.6758261e-09 / 1.9510772e-10 | 3.1058317e+00 / 3.1799640e+00 |
| receptora r40 | 1.3969820e-12 / 7.6382626e-14 | 8.0658456e-13 / 4.5481868e-14 | 1.9462348e-13 / 1.3609931e-14 | 4.1443333e+00 / 3.3418148e+00 |

Máximos de incertidumbre heredada en el empalme (posición y velocidad, base y tangente): 1.6038250e-06 / 2.1176502e-04 / 1.5503945e-06 / 2.0471058e-04. Discrepancia RK4 entre pasos: 4.4317521e-23 / 3.1040855e-23 en donante y 1.9714061e-26 / 5.0361858e-30 en receptora. El archivo permite contrastar también por fase, trayectorias y paneles.

Alcance: error de **base más tangente** sobre la traza fija, evaluado sin redondeo dirigido. No se propagó aquí el resto finito de χ ni se cerró un error espacial al continuo. No prueba ahorro en 4 unidades ni transferencia útil. No hay piloto.

La siguiente decisión debe basarse en qué parte del error domina tras el empalme y en cuánto costaría conservar un margen hasta una ventana relevante. No repetir empalmes sin presupuestar esa ganancia. Si la técnica no ofrece una vía verificable en el horizonte de misión, conservar el resultado y decidir qué hipótesis física merece cambiar antes de un nuevo ensayo.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/reinicio_local_chi_20261202/comparar.py
```

Dos clones limpios reprodujeron el mismo resultado. SHA-256 del archivo sin comprimir: `158c59b528f4f33bfc277c504c87a72e1a6803be93b68698b77337951d141223`.
