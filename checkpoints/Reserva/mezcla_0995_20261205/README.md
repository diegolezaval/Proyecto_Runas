# Paso 3 · resultado de la variante única 0,995

Ambas amplitudes se multiplicaron por 0,995 sin ajustar el pulso después, con idénticas fases, proporción y llegada. Huella verificada `1ebafc5ecb73f5c5f4daf75f2ec0cc6114a218968e4e201401a7f72e7eaabb68`. [Prerregistro](PRERREGISTRO.md) · [Antecedente sin escalar](../mezcla_registrada_20261205/README.md).

## Puerta del vacío

**Aprobada** con el procedimiento prerregistrado. Sondas de vacío registradas al paso nativo, descomposición de direcciones con cargas de signo físico, sin cancelar signos. En r=60:

| Banda | E incidente | Q incidente con signo | Magnitud de Q incidente |
|---|---:|---:|---:|
| A | 0.00693317701655 | -0.00493398543214 | 0.00493398543214 |
| B | 0.0064259521518 | 0.00200366808841 | 0.00200366808841 |
| fuera | 2.07089259679e-09 | -8.06975424686e-10 | 1.0161148564e-09 |
| Suma de recurso modal | 0.0133591312392 | no usado | 0.00693765453667 |
| Envolventes con controles | **0.0133680903416** | no usado | **0.00693765912391** |
| Techos originales | 0.0134937420569 | no usado | 0.00960277812217 |

El control nativo por signo dio 0.0133636105646 E. La discrepancia total de signo frente al valor direccional (4.479325e-06 E) se añadió completa; no se descontó. Se sumaron cadencia, cortes, tapers, discrepancia entre caras, modos mal condicionados/no propagantes, cierres y redondeo. El residual de vacío en la ventana registrada pasó. Alcance de la envolvente: control de recurso de esta malla y ventana; no certifica la propagación al continuo ni el error de las donantes. El vacío tomó 3 min 12.12 s (960.000 pasos) y su lectura se reprodujo byte a byte desde un árbol limpio.


## Donantes y balance

Cargada y gemela reales de τ=300, ambas con la huella verificada del vacío. A cada una se restó su propia rama archivada sin onda a iguales R512, h=0,025 y dt=0,0005. Netos positivos hacia fuera, acumulados desde s=0 y promediados en tiempos enteros comunes. La carga incidente y la entrada de energía ya se contabilizan en el flujo firmado. E / Q en unidades M2.

| Ventana | Salida cargada r60 | Salida gemela r60 | Ventaja r60 |
|---|---:|---:|---:|
| 400–480 | +1.184113e-04 / +1.315730e-04 | +1.184138e-04 / +1.315750e-04 | -2.529630e-09 / -1.932250e-09 |
| 400–440 | +1.184054e-04 / +1.315695e-04 | +1.184120e-04 / +1.315754e-04 | -6.582209e-09 / -5.951311e-09 |
| 440–480 | +1.184171e-04 / +1.315766e-04 | +1.184156e-04 / +1.315745e-04 | +1.522950e-09 / +2.086810e-09 |

| Balance 400–480 | Flujo r40 | Pérdida de núcleo −ΔI₄₀ | Cambio de inventario de corona ΔI₄₀–₆₀ | Cierre máximo en r60 |
|---|---:|---:|---:|---:|
| cargada | +1.184256e-04 / +1.315844e-04 | +1.184257e-04 / +1.315843e-04 | +1.429063e-08 / +1.130696e-08 | +8.292585e-11 / +2.170514e-11 |
| gemela | +1.184172e-04 / +1.315754e-04 | +1.184172e-04 / +1.315754e-04 | +3.346042e-09 / +4.512685e-10 | +9.334615e-11 / +1.029932e-11 |
| ventaja | +8.414822e-09 / +8.923304e-09 | +8.404342e-09 / +8.911709e-09 | +1.094459e-08 / +1.085569e-08 | +1.624126e-11 / +1.642714e-11 |

En la media observada, la pérdida nuclear propia acompaña la salida de cada donante. El pequeño diferencial que cruza r40 a favor de la cargada (+8,41×10⁻⁹ E / +8,92×10⁻⁹ Q) queda absorbido por el aumento diferencial del inventario de la corona (+1,094×10⁻⁸ E / +1,086×10⁻⁸ Q). Por eso el diferencial medio sale negativo en r60; ambos canales cambian de signo entre mitades. No se deduce una ventaja atribuible de un cierre contable pequeño.

La magnitud observada de la ventaja r60 quedó por debajo de ambos mínimos, y la prueba única no da un 3U de propagación. **Resultado indeterminado para esta variante; no acredita descarga ni zanja todas las amplitudes.** Los mínimos de la salida propia y de su ventaja son simultáneamente 1,66414371×10⁻⁶ E y 1,84762579×10⁻⁶ Q. No se repitieron trayectorias ni se lanzaron controles de paso, malla o caja.

Coste medido: 9 min 4.39 s de integración y adquisición, tres ramas seriales, 2.880.000 pasos. La lectura de las donantes se reprodujo byte a byte sobre un árbol Git limpio, sin repetir evoluciones. Las [huellas de lectura y de los archivos locales](HUELLAS.txt) acreditan la verificación. No se usó la comparación con el proxy sin escalar para el dictamen.


Se conservan localmente las trazas y estados crudos. Piloto, retorno anterior, captura, recarga y automatización siguen en pausa.
