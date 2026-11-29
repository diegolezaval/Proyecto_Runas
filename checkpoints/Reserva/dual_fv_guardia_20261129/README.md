# Reserva: contraste del dual de energía FV a historia fija

**La frontera sigue en s=25,625 de 40.** El primer intervalo no acreditado, s=25,75, conserva las cinco entradas y radios de la marcha publicada. No se instaló la nueva cota ni se ejecutó piloto.

| Evaluación en r≥160 | Cota puntual |
|---|---:|
| Control, misma marcha reproducida | 1,067896529e−4 |
| Mínimo con el dual FV verificado, aplicado a 32 emisiones congeladas | 1,057322971e−4 |
| Límite optimista extremo del mismo problema relajado, con E vecina fija | ≥1,023471298e−4 |
| Límite optimista extremo, eliminando también todo E vecina de realimentación reciente | ≥1,013371961e−4 |

El nuevo dual usa una forma de energía espacial con caras y piso firmado 0,189, más la norma X exterior; el antiguo mínimo de todas las restricciones sigue admisible. El mejor descuento congelado es 0,000597661 en E exterior y 0,000951563 en X exterior. No llega al objetivo fijado. El nuevo certificado actúa sobre el desplazamiento original y exige un coeficiente q no negativo. Un ejemplo reproducible de dos celdas muestra por qué la factorización sola no basta: con la penalización anterior aplicada a masa recortada daría 3,224 pese a permitir una fuente cuadrática de 4,1. Se verificaron también 76.800 casos de la fórmula residual por puntos de quiebre, sin usar la extensión con q negativo en la cota aplicada.

Los testigos de la relajación respetan las cinco normas X, el piso escalar FV y sus caras, incluidos ambos bordes, y el techo celular. No son trayectorias M2. Su fuerza llega como mínimo al 82,66 % del techo anterior en las 32 emisiones finales. Incluso un dual que fuese óptimo para esa relajación no podría descontar más de 0,002507647 en E exterior en esas emisiones congeladas. Aun concediendo que se eliminen por completo las contribuciones recientes del resto a X exterior y a E vecina, la conversión conserva un mínimo de 1,013371961e−4. Esta exclusión no se extiende a cambio causal de la historia, mejora de la fuente prescrita, conversiones con información distinta ni a toda posible cota de error físico.

**Relevo.** Dejar de ajustar solo el resto de las últimas 32 emisiones con la misma relajación. En s=25,75, reconciliar el presupuesto completo de la banda exterior y su vecina: fuerza prescrita, resto anterior a esas emisiones y saltos. Contrastar por separado cuánto podría ganarse al preservar signo o soporte local en la fuerza prescrita de los puentes y las correcciones ya publicadas. Debe acreditarse con sus propios residuos; no recortar postulando cancelación. Solo si hay margen suficiente a historia fija, contrastar la variante causal con controles. Conservar rampa, M2, Jacobiano físico, corona y mínimos de misión: no hay piloto sin cruce atribuible conjunto por r60 y entrega útil.

[Protocolo y reproducción](PROTOCOLO.md) · [Resultados](cribado.json) · [Contraste optimista conjunto](fronteras.json) · [Recibo](RECUPERACION.json)
