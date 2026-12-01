# Contacto interno · recinto de subintervalo y Sx en s = 31,75

Se reproducen las 254 filas y el testigo anterior byte por byte en dos clones limpios. La marcha causal sigue acreditada hasta **31,625 de 40**. El ensayo sólo cambia la cota a historia fija, no instala nada ni autoriza el piloto.

## Cobertura del subintervalo, sin realimentación circular

Se parte del comparador vigente con los términos originales; no se usa para el recinto el nuevo Sx que se quiere certificar. Condicionado a la caja del candidato, la marcha original ya domina E y X en todo el paso: sus presupuestos se construyen con convoluciones positivas evaluadas al máximo del intervalo. Por ello los topes de cada fuerza y defecto del refinador original son uniformes. El incremento D de cada truncamiento está acotado por su duración multiplicada por la misma cota no negativa del trabajo directo, proyección de carga y defectos. Para Q, las alternativas son la integral positiva de la proyección y la cota uniforme de volumen/energía. Para β, se toma el mínimo entre la alternativa de volumen y las dos integrales positivas de fase ya verificadas en el control. Todas las alternativas son no decrecientes en la duración sobre el recinto original; en el código se reconcilia la expresión de fase y la alimentación de D. Se toma, además, el máximo componente a componente con la entrada.

Ahora se obtiene otro mayorante de Sx con la Gram del mismo corte activo alimentada por este recinto. El cálculo es una segunda evaluación sobre un presupuesto del control que ya es válido, no un reemplazo por valores de salida de una marcha que todavía no se ha comprobado. El ahorro se propaga con los saltos originales y se toma el menor mayorante con la alternativa anterior. Para FB sólo se usa el certificado por soporte íntegro. No se usa el diagnóstico regional retirado.

En la fila s=31,75, el recinto preliminar fue [4.971564918282726e-05, 6.446353673223679e-06, 0.00013418458588943904]; el recinto comprobado para Sx fue [4.4258148773607354e-05, 6.433639947018616e-06, 0.00011262512217116889]. El mayorante de fuente pasa de **3.316168916e-05** a **2.918054269e-05**. La diferencia es una cota de error, no energía entregada.

| Últimas filas | Núcleo con solapamiento por soporte | Núcleo sólo Sx de recinto | Ambos | Emisiones Sx reducidas | ¿Pasan las cinco bandas? |
|---:|---:|---:|---:|---:|:---:|
| 16 | 1.026287988e-04 | 1.023338817e-04 | 1.016996136e-04 | 16 | No |
| 32 | 1.023506926e-04 | 1.009765042e-04 | 1.000667285e-04 | 32 | No |
| 64 | 1.021562645e-04 | 9.941347820e-05 | 9.831105486e-05 | 64 | Sí |
| 96 | 1.020941169e-04 | 9.899178299e-05 | 9.782776893e-05 | 91 | Sí |

El umbral del núcleo es 1e-4. La banda media conserva su resultado congelado de 7.965916659e-05. Para comprobar las cinco bandas se incluye siempre el máximo con la entrada anterior. No se cambia M2, W, tolerancias, fuerza prescrita, Jacobiano físico, corona, Θ, M3, main, radios ni selector. El piloto exige todavía cruce atribuible simultáneo de E y Q por r60 más entrega útil.

**Siguiente comprobación.** Validar por marcha causal desde cero con la forma media y un recinto sin ciclos de Sx. La menor ventana que cerró en este barrido estático fue 64. No trasladar presupuestos de otra fila ni un resultado futuro; reutilizar únicamente el presupuesto ya obtenido con el control anterior en el subintervalo que se está procesando. Preferir primero Sx solo, si basta, para no añadir el dual de solapamiento; mantenerlo como alternativa con margen mayor. Conservar el selector y la historia que no se toca.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/recinto_3175_20261201/cribar.py`

SHA-256 del JSON: `19ccc583de59db4cab568c101502c3c0b08b2c0978b391c36779fe058d8ce1d8`. Concatenar las partes en orden antes de descomprimir con gzip.
