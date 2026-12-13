# Reproducción desde copia limpia

Usar los insumos de [la entrega anterior](../uniones_y_cruces_20261213/REPRODUCCION.md). Su lanzador recupera NODOS_masa_64000_64.json en la carpeta replica. El nuevo lanzador verifica esa huella antes de leerlo. Se conservan las ocho partes originales de τ=600; no se necesitan nuevas retomas ni las dos entregas privadas anteriores a Reserva_uniones_78836831.

    bash propio/reproducir_paneles.sh /copia-cientifica-78836831 /ocho-partes /replica-anterior /salida-nueva /adjunto-extraido /copia-9532c344/checkpoints/Reserva/proyector_origen_real_20261208/uniones_y_cruces_20261213/propio
    sha256sum /salida-nueva/{PANELES,ANCHOS,PRODUCTOS_LOCALES,PRODUCTOS_ANCHOS}.json

El lanzador comprueba la base, recompone los ocho fragmentos, valida sus retomas y usa un hilo. Comparar las cuatro huellas con RECIBO.json. Se reconstruyen localmente las muestras derivadas; no se publican datos crudos. Los tiempos se vuelven a medir y no tienen que coincidir.
