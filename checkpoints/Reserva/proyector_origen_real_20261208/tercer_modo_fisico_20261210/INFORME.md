# Tercer modo físico libre · paso 3 de Reserva

**Pasa el cruce del tercer modo con el continuo terminal.** La cota conjunta para el primer momento, incluidos ambos extremos de la primitiva y los cortes entre muestras, es **≤7,21×10⁻¹² E·τ**. Cubre los dos pulsos, ambos campos y signos de frecuencia, para el continuo con corte suave hasta x=6,2×10⁻¹⁵. No atribuye esa cota al flujo propio ni al presupuesto completo.

| Pulso | Cota redondeada del cruce libre (E·τ) |
|---|---:|
| Original | 1,781×10⁻¹² |
| Adelantada | 5,421×10⁻¹² |
| Conjunto, redondeado después de sumar | **7,21×10⁻¹²** |

- **Semieje:** se reproduce 7,32486054906×10⁻⁷ < λ−6400 < 7,32486054908×10⁻⁷. La inercia cae de 3 a 2 en los dos cierres y las dos barreras, y el círculo de radio 10⁻⁷ aísla un único autovalor. Su modo no pertenece al paquete η≤10⁻⁶ del cálculo anterior.
- **Lector:** se separan espectralmente campo y velocidad, con prefijos de 600000 y 984000 filas, retoma aparte y un solo empalme para la adelantada. El modo aislado tiene amplitudes no nulas antes del proyector y residuo libre exactamente nulo después; no se vuelve a clasificar el artefacto de memoria como entrada física. Se conserva la parte regular que deja el lector causal.
- **Balance físico:** el flujo propio de carga del modo es cero y su energía es una diferencia temporal. No se borra su primitiva ni el cruce con el resto. El armónico propio de χ de la primitiva física no contiene cero. Por sí solo no da una cota uniforme del momento propio para cortes arbitrarios; esto no prueba divergencia del balance total.
- **Primera partida pendiente identificada:** separar explícitamente el borde ponderado de la primitiva modal propia del presupuesto de entrada, conservándolo en el balance físico, y cerrar sus cruces con el resto del espectro y con la fuerza futura. La nueva cota se carga **una sola vez**, sólo al cruce de este modo libre con el continuo terminal, sin afectar la partida de Weyl con los modos próximos. Quedan **al menos 6,58154×10⁻⁶ E·τ sin asignar** a todas las contribuciones abiertas, no como cota acreditada de la fuerza.

Se verificaron el ZIP adjunto y sus diez huellas. Se contrastaron las amplitudes y las cotas con el control principal y el alternativo de 320000 celdas y grado 16. La copia limpia recompuso las ocho partes de las retomas y verificó los archivos de base anclados a 357d219b. Los tres bloques 600–900 no se usaron para ajustar constantes. Un solo trabajador, cero pasos M2 y cero pasos lineales temporales. Donantes, piloto y automatización siguen en pausa.

[Demostración y contabilidad](PRUEBA.md) · [Cotas y controles](RESULTADO.json) · [Contraste con el adjunto](CONTRASTE.json) · [Presupuesto](PRESUPUESTO.json) · [Reproducción](reproducir.sh) · [Recibo de copia limpia](RECIBO.json).

Desde la revisión publicada, ejecutar en serie: `bash reproducir.sh /ruta/ocho_partes /ruta/Proyecto_Runas alternativo`. Requiere Linux, Python con NumPy y mpmath, y GCC con libquadmath. Conserva los ZIP de entrada sin modificarlos.
