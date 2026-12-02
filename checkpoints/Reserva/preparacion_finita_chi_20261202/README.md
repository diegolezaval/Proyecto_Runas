# Resto de la preparación finita de χ

Se conserva el [ensayo corto](../propagacion_local_chi_20261202/README.md): las 16 configuraciones, cuatro contrastes, mismas superficies y ventanas hasta $s=0,04$. Se calcula cuánto puede variar el flujo del ensayo semidiscreto por usar una preparación de χ finita en vez de la tangente. No se integra ni habilita el piloto de Reserva.

Sean $B$ la solución semidiscreta de base, $x$ su tangente desde los datos de la preparación, $Y$ la solución semidiscreta con esos datos finitos y $d=Y-B-x$. El resto $d$ tiene posición y velocidad iniciales nulas. Se separa en su ecuación la diferencia $F(B+x+d)-F(B+x)$ y el residuo de Taylor $F(B+x)-F(B)-F'(B)x$. Para el primero basta el operador positivo anterior con el Hessiano acotado en un tubo ampliado. Para el segundo, el laplaciano se cancela y se usa $\frac12\sup\|DH\|_F\,(\overline{|x|})^2$ celda a celda, con la envolvente de $x$ incluyendo el error de la referencia cúbica. Se valida esa desigualdad con un contraste de gradiente directo en datos manufacturados. La envolvente de $d$ debe cerrar dentro de $10^{-3}$ y el tubo total relativo al fondo cúbico dentro de $0,01$.

La diferencia de flujos entre el par finito y el lineal tiene dos sumandos: el funcional lineal evaluado en $d$ y el término cuadrático que proviene del flujo bilineal evaluado en $x+d$. Se acotan por separado; ambos se añaden al mayorante temporal anterior para la traza de 512 nodos. Se compara además el flujo de la referencia cúbica en 256, 512 y 1024 nodos angulares, manteniendo el mismo interpolante. Este contraste **no certifica** la cuadratura ni el paso de malla respecto del continuo.

## Resultado

Mayores valores absolutos entre contrastes. En cada celda se da E / Q. La última columna suma por contraste el módulo del flujo de referencia, el error temporal y el resto finito, y después maximiza. Sólo es un techo de flujo para el sistema semidiscreto y la lectura numérica fija, no una estimación de entrega útil.

| Ventana | Superficie | Resto finito, total | Diferencia de nodos 256↔512 | Diferencia 512↔1024 | Techo para la traza de 512 |
|---:|---|---:|---:|---:|---:|
| 0.005 | donante r60 | 8.835173e-19 / 1.038188e-20 | 2.836734e-19 / 6.657696e-23 | 3.582355e-20 / 9.942916e-24 | 1.226895e-12 / 2.085612e-14 |
| 0.005 | receptora r40 | 2.223817e-21 / 3.997626e-23 | 3.729848e-21 / 4.897002e-24 | 6.936949e-23 / 7.325873e-24 | 1.680356e-14 / 9.737052e-17 |
| 0.01 | donante r60 | 1.650765e-17 / 1.066417e-19 | 1.009315e-18 / 1.065418e-21 | 1.247553e-19 / 1.591166e-22 | 2.252884e-11 / 7.140323e-13 |
| 0.01 | receptora r40 | 2.572988e-20 / 2.531913e-22 | 1.486558e-20 / 3.928749e-23 | 1.216693e-22 / 5.851932e-23 | 3.122197e-13 / 3.380861e-15 |
| 0.02 | donante r60 | 2.294245e-15 / 1.811071e-17 | 3.744358e-18 / 1.705450e-20 | 4.556681e-19 / 2.547064e-21 | 5.720668e-10 / 2.938879e-11 |
| 0.02 | receptora r40 | 2.579546e-18 / 2.255441e-20 | 5.896499e-20 / 3.161022e-22 | 1.059657e-21 / 4.667725e-22 | 8.129335e-12 / 1.431446e-13 |
| 0.04 | donante r60 | 4.090387e-12 / 4.022834e-14 | 1.413506e-17 / 2.731369e-19 | 1.697833e-18 / 4.079330e-20 | 3.568750e-08 / 2.292011e-09 |
| 0.04 | receptora r40 | 4.235438e-15 / 4.144559e-17 | 2.325960e-19 / 2.558465e-21 | 9.872249e-21 / 3.712740e-21 | 5.364188e-10 / 1.182730e-11 |

Máximo desplazamiento en el tubo total: 2.7520517e-04; máximo resto de posición: 9.5104544e-08. Cota calculada sin redondeo dirigido. El refinamiento angular aislado no reemplaza una cota espacial; tampoco permite extrapolar este intervalo a una descarga completa. Se conservan los mínimos de la misión y el requisito de entrega neta a la receptora.

Siguiente comprobación: presupuesto espacial para la traza en este tramo, usando una comparación independiente de interpolación y al menos una malla adicional en el caso de mayor término, antes de considerar reiniciar la referencia en subintervalos. No ampliar una misma marcha por inercia ni lanzar piloto.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/preparacion_finita_chi_20261202/medir.py
```

Dos clones limpios reprodujeron el mismo archivo sin comprimir. SHA-256: `1918e7460d18440a24da04b087ae0ae1c962a5271008602603b2cc4479c78c20`.
