# Traza histórica de la carga y la espera en r=60

**Se recuperó la fase. El efecto del recorte sobre el flujo del ensayo de retorno sigue sin cota verificable.** El retorno, el piloto y la automatización permanecen en pausa. No se integró el retorno, ni se modificaron sus rampas, fase o umbrales.

## Qué se recuperó

Cargada a010 y gemela, ambas en R512 con h=0,025 y condiciones originales, en serie. Cada historial tiene 360.001 filas: 240.000 pasos a 0,001 hasta τ=240 y 120.000 a 0,0005 hasta τ=300, más la fila inicial. Cada traza binaria tiene forma `(360001,2,3,2)` y tipo float64 little-endian. Los ejes son tiempo, (campo, velocidad), (Re Φ, Im Φ, χ) y (59,9875, 60,0125). Para la fila i, τ=i·0,001 si i≤240000, y τ=240+(i−240000)·0,0005 en otro caso. El muestreo se realiza al final del segundo semipaso de velocidad de Verlet. No se interpoló ni se redondeó.

En cada tramo se reconstruyeron el flujo firmado de E/Q y la salida positiva de E con la fórmula FV aplicada a las dos celdas nativas. Los máximos errores absolutos frente al archivo fueron 5,943×10⁻¹⁴ para E y 1,757×10⁻¹⁴ para Q en los 481 cortes de carga; en los 121 cortes de espera fueron 2,915×10⁻¹⁶ y 3,084×10⁻¹⁶. El acumulado de espera se refiere a τ=240, conservando la evolución original. La copia limpia validó los estados en los cuatro cortes en la zona común de R256/R512, incluida la celda apenas exterior a r60. En τ=300 se compararon además los arreglos completos con los estados publicados de R512. Los dos arreglos completos a τ=300 coincidieron byte a byte con los publicados en R512. El desvío máximo en los cuatro cortes contra R256 fue 2,44×10⁻¹² para campos, 2,02×10⁻¹⁰ para velocidades y 1,87×10⁻¹¹ para inventarios. Los máximos por componente, inventario y radio se conservan en el [resultado](RESULTADO.json).

## Qué puede decir la traza sobre el recorte

La identidad cuadrática FV separa en la lectura histórica el flujo de la diferencia de campos del término cruzado con la gemela. El término cruzado firmado (E, Q) fue (−2,016×10⁻⁹, −1,902×10⁻⁹) durante la carga y (+1,632×10⁻⁹, +1,472×10⁻⁹) durante la espera. Son cruces de **la evolución histórica**; no acotan el cruce de retorno con ninguna de las dos donantes. Para cada recorte registrado se incluyen también las interacciones exactas de inventario en t=0 con ambas bases, medidas independientemente en la puerta previa. Por ejemplo, para la rampa interior 60…62 los incrementos M2 menos el pulso en vacío son (−8,102×10⁻⁷, −7,776×10⁻⁷) en la cargada y (+9,773×10⁻¹⁰, +9,540×10⁻¹⁰) en la gemela. No se usan como corrección de flujo ni como cota posterior.

En cada donante X, si u_X es su estado con el pulso principal y δ_X la diferencia de estados debida a cambiar solo la parte ambigua, el cambio del observable firmado es F(δ_X)+2B(u_X,δ_X), donde B es la forma bilineal simétrica asociada a F, por separado para E y Q. Para cargada−gemela hay que restar las **dos** expresiones, sin suponer que los cruces coinciden. Las trazas dan fase en r60 en el pasado; ni esas trazas ni los incrementos iniciales dan δ_X en r60 para el retorno. Harían falta envolventes causales de ambas respuestas a la parte ambigua en la ventana futura (campos y velocidades en la cara, incluyendo acoplamiento no lineal, colas, error de transporte y las bases con pulso) para limitar los dos cruces y las partes cuadráticas. Una reconstrucción solamente en vacío, o clasificar la onda histórica como saliente, no satisface esa condición.

No se obtuvo cota con la cual comparar 4,16036×10⁻⁸ E y 4,61906×10⁻⁸ Q. El dictamen sobre la descarga sigue siendo indeterminado; no hay recomendación de reabrir.

## Reproducción

[Protocolo](PROTOCOLO.md) · [Resultado y huellas por rama](RESULTADO.json) · [Recibo de copia limpia](RECUPERACION.json)

Desde la raíz del repositorio, para volver a crear las dos matrices y el diagnóstico en una ruta nueva:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/traza_historica_r60_20261202/recuperar.py /tmp/traza-r60
python -B checkpoints/Reserva/traza_historica_r60_20261202/empaquetar.py /tmp/traza-r60 Traza_R512_r60_tau300.zip
```

El ZIP se entrega por separado; incluye las dos trazas de paso nativo sin pérdida, el JSON y los SHA-256 internos. El empaquetador abre y verifica cada entrada tras escribirla.
