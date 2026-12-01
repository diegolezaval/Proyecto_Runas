# Contacto interno: sensibilidad de la cota del núcleo en s = 31,875

**Transición: primer recorte ensayado que pasa 10 % / 0 % (cota 9.997193988e-05); el anterior 5 % / 0 % no pasa. Proyección de carga: ni el mayor recorte ensayado baja del límite (cota 1.008770021e-04). Ambas: primer recorte ensayado que pasa 10 % / 10 % (cota 9.996712947e-05); el anterior 5 % / 5 % no pasa.** Los recortes son controles hipotéticos, no cotas certificadas. El tramo validado por marcha sigue en **31,75 de 40**.

| Recorte de la norma de transición | Recorte de su proyección de carga | Cota del núcleo | ¿Baja del límite? |
| ---: | ---: | ---: | --- |
| 0 % | 0 % | 1.009261059e-04 | No |
| 5 % | 0 % | 1.004470013e-04 | No |
| 10 % | 0 % | 9.997193988e-05 | Sí |
| 20 % | 0 % | 9.903380017e-05 | Sí |
| 40 % | 0 % | 9.720415197e-05 | Sí |
| 100 % | 0 % | 9.202416215e-05 | Sí |
| 0 % | 5 % | 1.009236492e-04 | No |
| 0 % | 10 % | 1.009211926e-04 | No |
| 0 % | 20 % | 1.009162800e-04 | No |
| 0 % | 40 % | 1.009064568e-04 | No |
| 0 % | 100 % | 1.008770021e-04 | No |
| 5 % | 5 % | 1.004445705e-04 | No |
| 10 % | 10 % | 9.996712947e-05 | Sí |
| 20 % | 20 % | 9.902438018e-05 | Sí |

La identidad reproduce 1.009261059e-04. El límite tabulado es 1.000000000e-04; la otra banda conserva 9.057637299e-05 como candidato a historia fija.

## Qué se cambió y qué no

Se ejecutaron sombras independientes desde j190 con los mismos límites de caras, entrada física, radios y recintos del cálculo anterior. En cada una se volvió a evaluar el mínimo de trabajo y la recurrencia de D, Q y β. Los porcentajes actúan sobre la norma de la banda de transición o sobre su contribución a la proyección imaginaria en dq, **no** sobre la carga total ni sobre la cota de D. Una reducción de la norma de transición también puede estrechar la alternativa certificada de proyección que depende de esa norma. La comparación de la proyección por sí sola no cambia directamente la norma de transición. La sombra a 0 % coincide exactamente con la trayectoria auxiliar original y la marcha de control conserva su hash. Se registran cotas y presupuestos por subintervalo para distinguir el efecto acumulado del último paso.

**Siguiente comprobación.** Dar prioridad a la norma de transición: contrastar, con la misma caja de componentes y el mismo presupuesto cuadrático por banda, un mayorante diagonal celda a celda de UᵀU antes de la optimización. La diagonal con pesos positivos se puede verificar por suma de cuadrados; intersectar con el dual vigente y medir el ahorro real por subintervalo. No instalar un porcentaje hipotético. No se modifica M2 ni se habilita piloto: todavía no hay prueba de cruce útil por r=60.

## Recuperación

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/sensibilidad_31875_20261201/cribar.py
sha256sum checkpoints/Reserva/sensibilidad_31875_20261201/resultado.json
gzip -dc checkpoints/Reserva/sensibilidad_31875_20261201/resultado.json.gz | sha256sum
```

Dos clones limpios producen el mismo SHA-256: `ff29e1ed7bca24474892ac09982a1b263b4de803cb030e76d304645fd1fdf28e`. [Recibo](RECUPERACION.json).
