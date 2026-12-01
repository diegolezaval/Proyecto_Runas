# Contacto interno: residuo dual acoplado por celda en s = 31,875

Cota del núcleo de 1.002888145e-04 a 1.002853400e-04 con historia fija. La banda exterior conserva 9.057637299e-05. **El núcleo todavía supera el límite por 2.853400022e-07.** Sigue validado por marcha **31,75 de 40**. El ajuste no se instaló ni influyó en ninguna decisión del control.

En la última evaluación de la cota de transición por subintervalo, el nuevo bloque gana en 65 de 65 subintervalos frente al menor de los mayorantes diagonales y de celda que se evalúan en la misma entrada. El archivo conserva los multiplicadores y los recuentos de celdas por ramo. Frente al método de transición instalado, el mínimo de todos los certificados de la sombra gana en 65 de 65 subintervalos; en 1 la mejora local es al menos el 10 %.

## Verificación del residuo por bloque

Para cada celda y un multiplicador común t≥0 se quiere acotar desde arriba el máximo de vᵀ(H−tI)v en la caja 0≤v≤p, con H=(wU)ᵀ(wU) y el mismo peso, Jacobiano envolvente y presupuesto de banda del control. Se verificaron dos caminos para ese máximo.

- **Perfil acoplado.** Dieciséis barridos de coordenadas proponen un v dentro de la caja. Este punto sólo genera un perfil positivo z y un testigo inferior de diagnóstico. La cota superior se demuestra aparte con la diagonal gᵢ=(Hz)ᵢ/zᵢ y el residuo Σᵢ(gᵢ−t)₊pᵢ². La prueba no depende de convergencia ni de suficiencia del testigo.
- **Ocho subcajas.** Para cada subcaja se escribe v=l+y y se conservan el término constante y los términos lineales con H·l. La parte cuadrática de y se mayoriza por una diagonal y se maximiza cada polinomio univariado revisando ambos extremos y el vértice cuando es cóncavo y cae dentro del intervalo. Se toma el máximo de las ocho subcajas, y luego el mínimo con los demás certificados válidos para el mismo t. El margen de redondeo de las diferencias se calcula a partir de la suma de magnitudes antes de restar, no sobre el resultado de la cancelación.

La suma de los residuos certificados más tX² acota el cuadrado de la norma de transición. Los nuevos techo y perfil se contrastaron con 91854 puntos de una malla de contraste, además de la demostración algebraica. Se verificó la trayectoria previa del núcleo desde j190 y la identidad de las 255 filas originales. Las otras cuatro bandas no se reconstruyen excepto para cotejar el certificado exterior ya aprobado a historia fija. La comparación de radios usa el máximo de la entrada anterior y la nueva cota.

**Siguiente comprobación.** No ampliar el banco de diagonales ni la cuadrícula de cortes. Medir cuánto deja de ahorrar el uso de valores absolutos en la envolvente del Jacobiano de transición: verificar un contraste firmado con un recinto intervalar de la misma subventana, sin cancelar términos que sólo coincidan en una trayectoria central. Conservar la forma exterior y la puerta física. Sin cambios en M2, tolerancias, recintos o puerta de entrega; no se autoriza piloto.

## Recuperación

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/bloque_31875_20261201/cribar.py
sha256sum checkpoints/Reserva/bloque_31875_20261201/resultado.json
gzip -dc checkpoints/Reserva/bloque_31875_20261201/resultado.json.gz | sha256sum
```

Dos clones reconstruyeron los mismos bytes. SHA-256: `5b1a805d0a595b0862caba76a872fa89faceaad1e5138fc19ae6984657699dba`. [Recibo](RECUPERACION.json).
