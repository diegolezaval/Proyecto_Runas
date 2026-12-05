# Rúnica · Revisión de archivos existentes · 2026-12-05 UTC

No se ejecutó el integrador, no se modificó el ZIP ni se publicó o subió archivo alguno. No se reabrió retorno, captura, recarga, piloto ni automatización.

## Insumos y comprobación

- ZIP vecino `Sensibilidad_recortes_R512_R576.zip`, 22 675 279 bytes, SHA-256 `da13b3c40670e251c6b75bd8980f512139b448f2c31c01b49e98d108322239e3`. CRC y 50 entradas del manifiesto verificados; las 24 series y los 24 estados finales coinciden con los hashes del resultado publicado. También se verificaron los seis estados iniciales archivados y las 24 huellas de pulso reconstruido.
- Commit de insumos `037b264c5db2324966daa23e6086bdd684248ddc`.
- `RESULTADO_REVISION.json`: SHA-256 `83926a8555c9c267c58e3bbf39bc66776660c68293c7e1f9d4ee83ef510b37c8`. Repetición del posprocesado a un archivo nuevo y comparación byte a byte satisfactoria.
- Reproducción sin integración: `python auditar.py ../Sensibilidad_recortes_R512_R576.zip /ruta/al/repositorio resultado.json`, desde esta carpeta, con Python y NumPy.

## Balance observado

Cierre firmado C = flujo acumulado saliente + cambio de inventario desde s=0; para las ramas con onda el inventario inicial es posterior a la inyección. La corona es C60−C40. Los picos son de muestras archivadas, no cotas entre muestras ni del error de propagación. El JSON da por rama los máximos y tiempos, ambas medias por mitades, la media completa y el valor final para energía y carga en las dos superficies y la corona.

En r=60, rampa 60–62 principal, el mayor cierre energético individual es +1.15098e−7 para la cargada y +1.15089e−7 para la gemela, ambos en s=168.75. En s=260–300 los máximos absolutos caen a 9.98471e−11 y 1.19449e−10. Para el conjunto de 24 ramas, el máximo tardío absoluto en r=60 es 4.53945e−10 E y 2.34327e−11 Q; en r=40, 4.59828e−10 E y 2.23024e−11 Q. En la corona, 8.38545e−12 E y 1.76281e−12 Q. Al duplicar el paso, el pico de energía nominal r=60 casi se cuadruplica.

La identidad de Verlet separa en s=300 el cierre energético en ΔB de extremos y resto por diferencia (residuo acumulado más efectos de redondeo en los archivos). En r=60, para la cargada principal: 6.70e−12 = 5.39e−11 − 4.72e−11; para la gemela: −1.16e−11 = 2.81e−11 − 3.97e−11. La cancelación al final no explica por sí sola el pico de s=168.75; faltan campos completos en ese instante para separarlo.

## Contraste archivado con controles sin onda

Se alinean en tiempos enteros las ramas con y sin onda para dos donantes, tres recortes y tres configuraciones con iguales estados iniciales, caja, malla y paso: principal, paso duplicado y caja amplia. No se usa el control grueso sin onda porque su paso no coincide. La comparación gruesa con onda tampoco aísla la propagación: cambian preparación y pulso junto con la malla.

Para el recorte nominal 60–62 en la malla principal, después de restar el fondo sin onda de ambas donantes, la media firmada tardía en r=60 es +3.919e−9 E y +1.445e−8 Q; primera mitad −3.820e−8 E y −2.716e−8 Q, segunda +4.603e−8 E y +5.605e−8 Q. En r=40, la media de flujo diferencial es −1.828e−7 E y −1.712e−7 Q, mientras el inventario diferencial de la corona disminuye 1.867e−7 E y 1.856e−7 Q. Ese balance no respalda un origen nuclear de la ventaja tardía. Pico tardío absoluto de todos los tiempos enteros y comparaciones emparejadas: 1.364e−7 E y 1.111e−7 Q (8.2% y 6.0% de los mínimos originales); no es una cota 3U. A tiempos tempranos hay un contraste transitorio bastante mayor, por ejemplo en s=109, que no corresponde a la ventana tardía y no se interpreta como salida neta atribuible.

El cierre contable tardío pequeño no acota por sí solo el error del flujo. Falta cerrar la incertidumbre espacial de la diferencia con/sin onda y descontar el incidente para atribuir la salida propia de la cargada. La serie de vacío del paquete histórico es de otro pulso. Recomendación: no reabrir ni hacer nuevas corridas basándose en la ventaja bruta. El aprobado de los tres recortes permanece exclusivamente como diagnóstico de sensibilidad.

## Cadencia y huellas

Las series **con onda** se archivaron cada Δs=0,25, cadencia usada para sus balances individuales. Los controles históricos **sin onda** tienen inventarios y flujos acumulados cada Δs=1. Para comparar se tomaron cada cuatro filas de las series con onda y se alinearon con los controles en s=0,1,…,300, sin interpolar. Las medias se calcularon por trapecios sobre esa malla común, con ambos extremos. Δs de lectura no es el paso del integrador.

[Huellas SHA-256 del informe, script, ZIP y resultado local](HUELLAS_SHA256.md).
