# Borde ponderado del tercer modo propio · Reserva

**Pasa el control principal.** Una vez separado el borde ponderado en ambos extremos, el resto de la primitiva propia queda en **≤3,173×10⁻⁴² E·τ** para los dos pulsos juntos. El modo libre ya separado aporta **cero** a la lectura de entrada. No se vuelve a cargar el cruce terminal de **7,21×10⁻¹² E·τ** ni se elimina el borde del balance físico.

| Cota del resto, E·τ | Original | Adelantada | Conjunta |
|---|---:|---:|---:|
| Principal, 400000 celdas y filtro de grado 24 | 3,802×10⁻⁴³ | 2,793×10⁻⁴² | **3,173×10⁻⁴²** |
| Alternativo, 320000 celdas y grado 16 | 4,080×10⁻⁴³ | 2,997×10⁻⁴² | 3,405×10⁻⁴² |

El control alternativo reproduce su propio recinto, más ancho. No sustituye al principal. Se usan las caras físicas de r=60 y las seis proyecciones firmadas de campo y velocidad en τ=600 de cada pulso. Se contrastaron 12 momentos con el flujo directo, entre ellos cortes entre muestras y dentro de una misma celda; se añadieron 21 controles racionales exactos. Se conserva la fase de cada pulso y su reloj; no se reconstruye la primitiva con la ganancia del lector.

## Siguiente cruce: qué alcanza a acotarse

Se volvió a obtener la separación de cuerda respecto del resto del espectro físico libre y del mismo campo: **>4,5713×10⁻¹²** en Φ y **>2,8594×10⁻¹²** en χ. Esa separación sola no controla el momento ponderado. Con las dos caras, el solapamiento interior FV y las normas espectrales de las retomas, sí hay un recinto para el **cruce físico libre** del tercer modo con su complemento:

- Flujo integrado sin peso: **≤1,304×10⁻¹² E** y **≤1,656×10⁻¹⁴ Q** conjuntos.
- Primer momento, **sin los bordes ponderados**: **≤5,211×10⁻¹³ E·τ** conjuntos.
- Los dos bordes del cruce quedan explícitos. Su cota por amplitudes es **≤6,518×10⁻¹³ E × (|τₐ−c|+|τᵦ−c|)**, con c=63,209155810178025. Este cálculo no es uniforme para un corte final arbitrariamente tardío: falta separar las líneas puntuales del cruce con su fase y acotar el decaimiento de la contribución continua en los extremos.

Son recintos de las caras físicas, no del lector, e incluyen el sector físico terminal. No se añaden como otra partida de entrada ni sustituyen el cálculo anterior. La fuerza futura de Φ y χ, su excitación del modo y sus cruces siguen separados y no están acotados aquí. El presupuesto completo sigue indeterminado. Donantes, piloto y automatización en pausa, sin nuevas evoluciones M2 ni lineales temporales.

[Derivación y alcance](PRUEBA.md) · [Modo propio](PROPIO.json) · [Cruce físico](CRUCE_FISICO.json) · [Comparación con el adjunto](CONTRASTE.json) · [Recibo de copia limpia](RECIBO.json).
