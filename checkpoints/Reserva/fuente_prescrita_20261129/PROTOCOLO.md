# Protocolo: fuerza prescrita con signos en la referencia existente

**Control y presupuesto.** Reproducir la marcha publicada hasta el rechazo s=25,75 y comprobar a igualdad sus entradas, radios y filas. Reconciliar X y E desde cada emisión prescrita, resto, Sx, defecto de posición y velocidad; usar la evaluación penúltima en X final y los saltos reales posteriores. El reparto espacial de una norma es F_corte²/F_total y solo asigna el mayorante, no representa fuentes físicas independientes. Los contrastes de descuento congelado no justifican por sí solos un cambio de trayectoria.

**Ventana de contraste.** Se fija s≤10 y r≥60 tras recuperar el presupuesto; las primeras 80 emisiones contienen más del 90 % de la fuerza prescrita que llega a E exterior. Se conserva toda celda r<60 y toda emisión posterior a s=10. No se cambia el integrador M2, el puente de referencia, ni ninguna corrección. Se calcula únicamente un mayorante alternativo de la fuerza prescrita para esa misma referencia.

**Mayorante firmado simultáneo.** Los dos correctores conservan su marcha C original. Una versión instrumentada expone en cada uno de los ocho subintervalos los tres coeficientes de posición iniciales con signo y la suma absoluta de los grados 3 a 22. Se cotejan sin tolerancia las variables evolucionadas, anchuras y defectos con el original en un subintervalo por par de correcciones de cada fila, y se exige igualdad completa del control al no aplicar la cota nueva. En cada mitad de subintervalo se suman con signo los tres coeficientes de ambas correcciones, se acota la cuadrática con su casco de Bernstein y se añade el resto absoluto escalado por el cubo del extremo de la mitad. Se subdivide el puente cúbico hasta las mismas 16 piezas por de Casteljau. Las sumas y productos de intervalo se ensanchan con redondeo hacia afuera; el resto absoluto de la serie y la norma llevan reserva adicional 1e−12.

Para rest(q+δ)−rest(q) se evalúa una diferencia algebraica directa (incrementos de densidad, de los términos cuadráticos y del coeficiente K); así no se pierden signos restando dos intervalos no correlacionados grandes. En cada celda se conserva la mayor cota sobre las 16 piezas, y se usa el mínimo por celda con la cota previa, ambas sobre el mismo objeto. Se verifican 768 estados manufacturados y se mantiene el presupuesto original de defectos numéricos, el Jacobiano firmado y físico y la fuente directa de carga. No se postula cancelación en la solución real.

**Marcha causal.** Se permite exclusivamente si el cribado fijo cierra. Se reevalúan los presupuestos desde cero y con los radios adaptados; se conservan los límites de aceptación, rampa, tolerancias, pasos, piso firmado por fila y corte de corona. Los dos controladores antiguos permiten omitir la igualdad de cotas iniciales solo en esta marcha modificada; ese control se conserva de forma predeterminada. Nada cambia en el requisito de medir cruce conjunto atribuible por r60 y entrega útil. El diagnóstico no es una medición de transferencia y no habilita piloto.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 auditar_fuente_prescrita.py
python3 cribar_signo_prescrita.py
python3 cribar_signo_prescrita.py --causal
sha256sum auditoria.json cribado.json causal.json
```
