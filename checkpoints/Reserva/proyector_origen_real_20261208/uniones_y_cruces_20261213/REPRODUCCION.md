# Reproducción

Usar una copia científica de Proyecto_Runas fijada a 78836831e67fc79d2e7b1367aae2c10813f0c7ba, las ocho partes originales de τ=600 y el adjunto Reserva_uniones_78836831 (SHA-256 c9e98dba4cc61c2e79a727a58e297ddaaa3d31d6a618991d8b3ff9d930ef0b48). Las otras dos entregas privadas no son necesarias para esta reproducción. El adjunto verifica BASE.sha256, su manifiesto y sus 14 salidas antes de ejecutar la auditoría nueva.

    bash propio/reproducir_nuevo.sh /ruta/copia-78836831 /ruta/ocho-partes /ruta/salida-nueva /ruta/adjunto-extraido
    (cd /ruta/salida-nueva && sha256sum -c /ruta/a/esta/carpeta/EVIDENCIA.sha256)

Se necesitan Python 3 con NumPy, SciPy, mpmath y SymPy, además de GCC, libquadmath y GMP con encabezados C. El lanzador limita BLAS y OpenMP a un hilo. No publica crudos ni la orden privada, no modifica la copia científica y no ejecuta evoluciones. Los ficheros de tiempo se vuelven a medir y no se exigen idénticos. EVIDENCIA.sha256 identifica sólo las salidas incluidas. Los controles de los cruces y de la cadena Q256 no son un balance firmado del continuo completo.
