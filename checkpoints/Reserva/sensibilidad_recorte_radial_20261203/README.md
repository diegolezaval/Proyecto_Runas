# Sensibilidad de la rampa interior en r=60

**Los tres pares pasan el criterio de sensibilidad de los recortes registrados.** El resultado corresponde al cambio de la diferencia cargada−gemela, no a una descarga. No se ejecutaron ramas sin onda ni vacío: para este observable las ramas sin onda se cancelan exactamente. Tampoco se hizo captura, recarga o piloto ni se reactivó la automatización.

Se usaron campos completos y acumulados firmados desde s=0. Todas las ramas terminan en s=300 y se conservan fase, rampa exterior y parámetros del protocolo. Los cambios son de la rampa indicada en la segunda posición menos los de la primera, con signo positivo hacia fuera. En la columna del saldo se resta el cambio sobre la gemela al cambio sobre la cargada, antes de tomar valores absolutos. Cada celda con dos números muestra energía / carga.

| Rampa (a → b) | Cambio cargada | Cambio gemela | Saldo firmado | Incertidumbre | Intervalos absolutos (E; Q) | Dictamen |
|---|---:|---:|---:|---:|---:|---|
| 62 → 61 | -1.3451e-07 / -1.7371e-07 | -1.2759e-07 / -1.6678e-07 | -6.9168e-09 / -6.9355e-09 | 2.8629e-09 / 2.8243e-09 | [4.0540e-09, 9.7797e-09]; [4.1112e-09, 9.7598e-09] | aprobado |
| 62 → 64 | 2.6624e-07 / 3.4576e-07 | 2.5762e-07 / 3.3703e-07 | 8.6287e-09 / 8.7232e-09 | 6.0391e-09 / 5.9097e-09 | [2.5896e-09, 1.4668e-08]; [2.8135e-09, 1.4633e-08] | aprobado |
| 61 → 64 | 4.0075e-07 / 5.1947e-07 | 3.8521e-07 / 5.0381e-07 | 1.5546e-08 / 1.5659e-08 | 8.8633e-09 / 8.6912e-09 | [6.6823e-09, 2.4409e-08]; [6.9676e-09, 2.4350e-08] | aprobado |

Se comparan esas cotas con 4,16036×10⁻⁸ E y 4,61906×10⁻⁸ Q. Se suma la sensibilidad a paso, malla/preparación archivada, caja y cola, el defecto de cierre diferencial, la cuadratura de lectura y el piso de redondeo. Es una envolvente observada de los controles fijados, no una cota al continuo ni sobre recortes no ensayados.

## Ventana y balances

| Rampa (a → b) | D media 260…280 | D media 280…300 | D final | U de cola | Cierre máximo del saldo |
|---|---:|---:|---:|---:|---:|
| 62 → 61 | -8.2064e-09 / -8.1802e-09 | -5.6273e-09 / -5.6908e-09 | -7.8950e-09 / -7.9121e-09 | 2.2372e-09 / 2.1743e-09 | 3.5045e-11 / 3.8747e-11 |
| 62 → 64 | 1.1212e-08 / 1.1206e-08 | 6.0452e-09 / 6.2404e-09 | 1.0667e-08 / 1.0779e-08 | 4.4661e-09 / 4.3308e-09 | 3.7325e-11 / 3.8960e-11 |
| 61 → 64 | 1.9419e-08 / 1.9386e-08 | 1.1672e-08 / 1.1931e-08 | 1.8562e-08 / 1.8691e-08 | 6.7033e-09 / 6.5051e-09 | 4.3736e-11 / 4.4894e-11 |

El peor cierre individual de r=60, separado del cierre del saldo, fue 4.6043e-07 / 2.6066e-11. Para verificar el saldo mediante inventario, se formó la diferencia de diferencias inicial menos la posterior de r<60, incluida la mitad de la energía de cara. Se comparó con los acumulados integrados. El JSON conserva los cierres de las ramas y del saldo por configuración, mitades y valor final de cada donante, cambios en r40 y corona, e inventarios iniciales. La concordancia del saldo no se usó para inferir extracción de ninguna rama.

## Reproducción y archivos

24 ramas y 12,600,000 pasos en cada ejecución, con un trabajador. Todas las series, estados finales y el resultado coincidieron byte a byte. Tras una interrupción de la sesión se recuperaron 17 ramas originales verificando serie, inventarios y estado, sin repetirlas. Se midieron 460.8 s en el tramo reanudado; el coste de todo el original no se toma de ese tramo. La réplica limpia de todas las ramas midió 1682.4 s de ejecución por rama, sumados en serie.

[Protocolo](PROTOCOLO.md) · [Resultado estructurado](RESULTADO.json) · [Recibo y huellas](RECUPERACION.json) · [Código](diagnostico.py)

El ZIP de evidencia se verificó localmente; sus huellas se conservan en el recibo. Desde una copia limpia se puede generar con `python -B diagnostico.py /ruta/nueva` en este directorio y empaquetar con `python -B empacar.py /ruta/nueva /ruta/archivo.zip`. Incluye las series de r40/r60, los estados finales y su manifiesto. El ZIP no se publicó. Cada serie es una matriz de 1201 filas con cadencia 0,25 y columnas según el JSON. Además de los flujos E/Q netos, el integrador registra la parte positiva del flujo de E; se puede obtener la parte negativa por diferencia. No se entregan como conclusión de descarga.
