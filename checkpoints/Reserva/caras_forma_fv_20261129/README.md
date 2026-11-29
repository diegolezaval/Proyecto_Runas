# Contacto interno · la forma FV de caras no resuelve s=29

Se mantuvo fija la ventana y se probaron el piso firmado por celda, las caras que unen el soporte con sus vecinos y el potencial canónico completo en la meseta 10–40. Ninguna de estas correcciones aproxima el ahorro requerido. Se conserva **28,875 de 40** y no se instala el cambio.

| Alcance de la métrica | Techo de caras γ | Núcleo combinado con el Gram, historia fija |
|---|---:|---:|
| Piso uniforme y caras internas, control | 0,08278261568 | 1,047951088e−4 |
| Piso local, mismo soporte | 0,08275816236 | 1,047681979e−4 |
| Matriz firmada y todas las caras de la meseta 10–40 | 0,08275816231 | 1,047681979e−4 |

El factor de caras mejora solo **0,02954 %**. Añadir las dos caras de borde, el potencial matricial y el resto de caras de la meseta apenas cambia el resultado. Para la última fila, el testigo de la forma restringida da 0,08275733472 y el margen de factorización es 4,9963e−9. Como el testigo y el techo discrepan solo un 0,001 %, no se gana lo que falta afinando el mismo cálculo espectral. El testigo no establece un límite físico sobre la transferencia ni descarta otros presupuestos.

Incluso después de aplicar el descuento congelado del Gram, el coste de caras tendría que bajar **6,02 %** en las últimas 32 filas, **5,43 %** en 55, **5,28 %** en 96 o **5,26 %** en las 232 para cerrar s=29 a la misma historia. El candidato exterior anterior conserva su resultado a historia fija (9,205020389e−5), pero no se instala mientras falle el núcleo.

**Relevo.** Mantener W y la cota vigente. En vez de ajustar otra vez γ, aislar en E1 el resto temporal y el incremento debido al error. La corrección por bloques ya instalada se restringe a r≥60, aunque la forma de E1 tiene su meseta en 10–40. Medir primero, a igual historial, qué parte del resto de E1 proviene de esa meseta y del núcleo y qué recorte podría provenir del incremento. Si hay margen, probar la extensión del mayorante por bloques a E1, respetando los cinco radios y preservando el resto temporal; como control, cuantificar el piso al retirar hipotéticamente solo el incremento de esa zona. No lanzar una marcha si el cribado conjunto no cumple. No hay piloto ni nueva transferencia acreditada.

Dos clones limpios reproducen el mismo JSON. [Protocolo](PROTOCOLO.md) · [Datos](resultado.json) · [Recibo](RECUPERACION.json)

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/caras_forma_fv_20261129/cribar.py`. Con `--certificado` se pueden comprobar solo las métricas en segundos.
