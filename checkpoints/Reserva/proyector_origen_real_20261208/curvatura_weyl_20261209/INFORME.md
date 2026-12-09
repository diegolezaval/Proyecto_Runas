# Curvatura de Weyl y cruce con los modos próximos

**La partida del cruce terminal Weyl–modos próximos pasa.** Se conservan ambos extremos temporales y el borde de la primitiva. Esto no acredita el presupuesto completo.

- **Exterior, ambas hojas:** el control independiente da `k²j⁴|R_j| = 1,481481476851884839…` para `k=5×10⁻⁷`, `j=32 000 001`. El recinto uniforme de `|(k∂k)²m|` es **≤3728**, por debajo de 3800 en todo `0<k≤10⁻⁶`. Se usa una corrección de la onda plana que hace absolutamente sumables las dos derivadas de la transferencia exterior; no se coloca una pared ni se deja un corte espacial en el resultado.
- **Discos:** se usa la misma retoma y el mismo prefijo de cada pulso que en `d297d4ab`. El factor F usa la fase de la retoma respecto al lanzamiento y la fuente firmada, contratada con el regular y el numerador conjunto de las dos caras. Los cuatro recintos cubren el disco completo `|ζ−k|≤k/4` de cada k, no un muestreo de su borde. Los supremos se suman sobre las dos hojas y los dos signos.

| Pulso | Campo | Cota de Σ sup \(\lvert F\rvert\) | Cota de A₂ tras el corte suave |
|---|---|---:|---:|
| Original | Φ | 4,022×10⁻⁶ | 0,004357 |
| Adelantada | Φ | 5,045×10⁻⁶ | 0,006908 |
| Original | χ | 2,185×10⁻¹⁰ | 2,825×10⁻⁷ |
| Adelantada | χ | 2,402×10⁻¹⁰ | 3,372×10⁻⁷ |

| Nueva partida de primer momento (E·τ, cotas absolutas) | Original | Adelantada | Suma |
|---|---:|---:|---:|
| Cruce terminal Weyl–modos próximos, oblicuo y primitiva | 2,941×10⁻⁸ | 4,663×10⁻⁸ | **7,603×10⁻⁸** |
| De ello, borde y suma de la primitiva | 7,076×10⁻¹⁶ | 1,117×10⁻¹⁵ | 1,825×10⁻¹⁵ |

La partida nueva sustituye su cota parcial de `d297d4ab` sin contarla dos veces. Del margen compartido de **6,74×10⁻⁶ E·τ**, ya se asignaron menos de **1,585×10⁻⁷**; quedan **6,58154×10⁻⁶ E·τ por asignar** entre las demás bandas, los modos y cruces no incluidos, la fuerza futura, sus interferencias y el error del lector. No se reabren las donantes ni el piloto; la automatización sigue en pausa.

Se verificaron las huellas de las dos retomas de τ=600 desde las ocho partes originales y se reprodujeron byte por byte los tres archivos de resultados. Un solo trabajador, ninguna evolución nueva M2 ni lineal. Los tres bloques reservados no se usaron para fijar ningún extremo o constante.

[Prueba](PRUEBA.md) · [Exterior](WEYL.json) · [Discos](DISCOS.json) · [Cruce y saldo](CRUCE.json) · [Recibo de reproducción limpia](RECIBO.json).
