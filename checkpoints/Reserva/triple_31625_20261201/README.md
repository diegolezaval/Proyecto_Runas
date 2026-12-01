# Contacto interno · s = 31,625: cribado conjunto

Se repitieron las 253 filas y sus detalles en dos clones limpios hasta el primer rechazo. El resultado de la marcha es idéntico, byte por byte, al publicado. Sigue acreditado **s = 31,5 de 40**. No hay cierre simultáneo. No se instala ningún cambio.

| Zona que rechazó | Cota de la marcha | Mejor cota de este cribado | Entrada archivada | ¿Pasa con la entrada? |
|---|---:|---:|---:|:---:|
| Núcleo | 1.040289225e-04 | 1.039092965e-04 | 9.862225234e-05 | No |
| [60,160) | 1.052278080e-04 | 9.594426312e-05 | 9.880908118e-05 | Sí |
| Exterior r≥160 | 1.016230790e-04 | 7.794171983e-05 | 9.559580584e-05 | Sí |

- **Núcleo**: dual de resto adelantado hasta j=185, con 7 recortes no nulos: 1.858237646e-07 de energía auxiliar. Presupuestos de Sx sin recortar. Sensibilidad congelada adicional: haría falta retirar 8.2988 % de la contribución de Sx de las últimas 96 emisiones con el dual desde j=185. No es un descuento certificado.
- **Banda media**: reconstrucción exacta de las formas ya instaladas. El mejor candidato conservó las anteriores y tomó el mínimo por celda con collar de 320 celdas y multiplicador 65536; máximo en r=88.9375. Margen FV verificado. Basta el collar vigente de 80 celdas con multiplicador 16384: 9,858267466e−5 antes de incluir la entrada.
- **Exterior**: a historia fija se observan los bloques 197,7625 a 201,1375 (136 celdas). Cribado de 61 formas no negativas de E4/E6/E7/E8 con el mismo suelo, verificación LDL e inversión de control por LU. Se toma el mínimo por celda con las formas ya instaladas, sin recombinar emisiones. Celdas por encima de 10⁻⁴ después del cribado: 0. Máximo r=253,7375. Basta E7 pura combinada con el banco vigente: 8,970884806e−5 antes de incluir la entrada.

Los márgenes incluyen la entrada archivada. Las otras dos bandas y el selector siguen intactos. No se modifica M2, W, tolerancias, Jacobiano, fuerza, corona, Θ, M3 ni main. No autoriza el piloto sin cruce atribuible de E y Q por r60 y entrega útil.

**Siguiente comprobación del mismo contacto.** Conservar los candidatos que pasan sólo como diagnóstico. Para el núcleo, contrastar la matriz de Gram conjunta de Sx, con bloques mixtos en vez de su cota triangular, y su efecto sobre las últimas 96 emisiones. Si el núcleo llega a cerrar, usar como controles espaciales mínimos el collar de 80 celdas con 16384 y E7 pura; ambos pasan sólo en la historia congelada. No instalarlos de manera aislada.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/triple_31625_20261201/cribar.py`

SHA-256 del JSON de diagnóstico: `248333e4d3e54268b08a0b82d1cd8f60e18e7789b69073b971c35dadd8f5846c`. Las partes concatenadas se descomprimen con gzip; el recibo incluye el orden y las huellas.
