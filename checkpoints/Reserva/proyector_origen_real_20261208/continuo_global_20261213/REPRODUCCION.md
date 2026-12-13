# Reproducción de la cuenta de Reserva

Se necesitan la base científica [bdce32ab](https://github.com/diegolezaval/Proyecto_Runas/tree/bdce32ab225a529cc26f0bdb69a37ca7b94c39e4), sus archivos enumerados en BASE.sha256 y una carpeta con exactamente una copia de cada una de las ocho partes originales de τ=600. Las ocho partes reconstruyen el ZIP con SHA-256 `21526e2575a81e47a3674238e4e5ed551d6d6578588319efed6da2fbe67dd679`. Se vuelven a verificar las huellas de la retoma, de las caras, del empalme y de las proyecciones. No se incluyen los datos crudos.

En la carpeta que contiene este documento, ejecutar en Linux con Bash y un directorio de salida que aún no exista.

```bash
bash reproducir.sh /ruta/Proyecto_Runas /ruta/ocho_partes /ruta/salida_nueva
```

La prueba de referencia usó Linux x86-64, GCC 14.2.0, libquadmath, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 y mpmath 1.3.0. El cálculo local en arco necesita enteros de 128 bits, binary128 y long double con al menos 64 bits de mantisa. El C global se compila para la máquina local. En otras plataformas pueden variar los bits finales. El programa comprueba la coincidencia exacta y no sustituye una discrepancia por una tolerancia tácita. Se ejecuta con un solo trabajador y un hilo por biblioteca numérica. Las rutinas de compilación generan bibliotecas temporales. El archivo de entrada se reconstruye en un directorio temporal que se elimina al salir.

## Pruebas por separado

* `arco/reproducir.sh` reconstruye el cálculo de orden alto en el intervalo interior. Usa en ese directorio sus propios manifiestos públicos, ocho salidas y controles derivados. En particular, regenera las huellas de las 26 tablas intermedias. El informe de ese subdirectorio registra el estado al terminar el cálculo local. El informe principal lo actualiza.
* `mallas.sh` recibe la base, las ocho partes, el directorio nuevo de resultados y un directorio temporal vacío. Reconstruye desde las ocho partes, comprueba las transformadas del árbol y calcula cada malla de principio a fin, incluidos los términos de frontera. Se generan nueve archivos. No se reutiliza la primera malla en la segunda.
* `controles.sh` recibe la base, el directorio con esos resultados y el mismo directorio temporal. Calcula el balance, el intervalo de masa, su control sobre los dos espectros y los dos controles de extremos. En la reproducción completa estos dos programas se invocan seguidos.
* `propio/masa.py` también funciona sin las tablas globales, con la base y el nombre de salida. Usa la raíz inferior y los intervalos de amplitud del archivo de la comparación pareada. No requiere integrar M2.
* `sha256sum -c HUELLAS.sha256` comprueba los componentes entregados salvo el propio manifiesto. EVIDENCIA.sha256 enumera únicamente los resultados globales y los de su control independiente. El recibo resume las comparaciones numéricas. El apartado de masa es la deducción analítica, su prueba tabular sólo sirve como comprobación.

La duración del recibo es la observada en esta máquina. Cada bloque se midió por separado. No se asigna tiempo estimado para cerrar la igualdad en vacío.
