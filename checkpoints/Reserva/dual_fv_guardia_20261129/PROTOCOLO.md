# Protocolo: dual exterior con la forma de energía FV

**Control.** Recuperar la marcha publicada de dos intersecciones (prefijo 25,625, primer rechazo 25,75) y exigir igualdad de todo el resultado. Examinar solo las últimas 32 emisiones r≥160, con las mismas entradas, radios, ancho temporal y presupuesto de energía, y en las dos últimas evaluaciones de cada fila. El presupuesto E procede de la comparación previa válida, que no usa el nuevo dual. No se altera la marcha con este cribado.

**Desplazamiento sin recortar.** Para cada celda, sean t su masa cuadrática real, c la ganancia ponderada al cuadrado y d el techo de fuerza al cuadrado. El término que se quiere acotar es min(ct,d). Para q≥0 se cumple

    min(ct,d) ≤ qt + max(c−q,0) d/c.

Para c=0 el término vale cero; se conserva la celda en la energía. La forma semidefinida se aplica al desplazamiento real, componente por componente, nunca a masas recortadas a d/c. Para q con signo y un techo independiente U sobre la masa real, el residuo válido es max(c−max(q,0),0) min(U,d/c) + max(−q,0) U. Se comprueba en 76.800 casos manufacturados mediante los puntos de quiebre. No se usa esa extensión en la cota FV registrada. El control de dos celdas conserva un ejemplo en el que la variante sin la restricción q≥0 produce 3,224 frente a una fuente cuadrática factible de 4,1 pese a pasar la factorización.

**Certificado FV.** En r≥160 el piso de la métrica firmada 0,189 se comprueba en el control de cada fila. Se conservan todas las caras internas de la banda y se descartan solo caras no negativas de borde. Para un perfil positivo z escrito en coordenadas físicas, la contribución diagonal en coordenadas de masa es k = 0,189 + (Lz)/(Mz). La diferencia entre la forma FV y esa diagonal es la suma de las conductancias de cara por z_i z_j (v_i/z_i − v_j/z_j)², en coordenadas físicas v. Se reduce k con una reserva proporcional a la suma de magnitudes de la fila. La desigualdad se contrasta también en matrices pequeñas. Se usan 27 perfiles reflejados y 10 multiplicadores μ positivos por perfil. Exploramos λ de la norma X exterior a la vez; el dual previo de las cinco X se conserva como mínimo válido. Para cada μ y perfil, un cuantil ponderado propone λ, que se vuelve a evaluar imponiendo q = λ w₄² + μ k ≥ 0. Fuera de la banda no se usa energía, solo λ w₄². Los datos y sumas del objetivo se ensanchan en precisión extendida. Que falle esta familia no excluye toda desigualdad matricial.

**Testigos de la relajación.** Se pueden construir campos escalares no físicos para dar una cota inferior del problema relajado: perfil gaussiano en r≥160, con ambas caras de borde incluidas, verificación de las cinco normas X, la energía FV escalar de piso 0,189 y techos de masa al nivel de saturación de la fuerza. El recorte durante la construcción no presume conservar la energía: la energía del perfil construido se calcula de nuevo antes de escalarlo y comprobarlo. El mayor valor de los testigos indica cuánto puede esperarse de esta relajación, no cuánto error existe en la trayectoria.

**Decisión.** Propagar diferencias por los saltos y núcleos originales, usando evaluación penúltima en X final y última en E, y convertir con la misma envolvente exterior. No sustituir el dual ni cambiar M2, corona o puerta del piloto si no cierra. Un cribado positivo sería solo motivo para ensayar una marcha causal con un presupuesto provisional válido en cada candidato.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 cribar_dual_fv.py
python3 fronteras_fijas.py > fronteras.json
sha256sum cribado.json fronteras.json
```
