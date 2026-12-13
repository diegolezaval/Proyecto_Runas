# Reproducción del cálculo con historia hasta 900

Para la revisión de sólo lectura, empezar por [VERIFICAR.md](VERIFICAR.md). El control breve no ejecuta M2, no descarga estados y puede repetirse con una copia parcial del repositorio.

## Revisión a partir de los estados

El modo completo de [reproducir.sh](reproducir.sh) sí repite los tramos históricos de vacío 600 a 900. Se usa únicamente con autorización para esa reproducción. No se abren donantes. Se necesitan la carpeta completa de esta entrega, la raíz del repositorio con las rutas de [BASE.sha256](BASE.sha256) y una carpeta privada con una sola copia de cada una de las ocho partes de τ=600. El SHA-256 del ZIP reconstruido es `21526e2575a81e47a3674238e4e5ed551d6d6578588319efed6da2fbe67dd679`. Se extrae en un directorio temporal. Se recomienda tener 4 GB de disco libres y memoria suficiente para las transformadas y matrices de la malla fina. La máquina de prueba disponía de 9,7 GiB.

En Linux x86-64, dentro de la carpeta de esta entrega y con un directorio de salida que aún no exista, la orden es

```bash
bash reproducir.sh /ruta/Proyecto_Runas /ruta/ocho_partes /ruta/salida_nueva
```

El guion llama a los mismos módulos utilizados para la entrega y los ordena en serie. Guarda en la salida sólo los JSON derivados. Las compilaciones y estados transitorios quedan fuera de ella. Se comprueban el manifiesto público, las 16 huellas de q y v, los resultados radiales de la base, la lectura previa del continuo y las huellas de salida en [EVIDENCIA.sha256](EVIDENCIA.sha256). Las dos mallas usan nodos propios para el Green y las transformadas. Comparten las retomas recuperadas, el integrador y los algoritmos de reconstrucción. Se calculan con un trabajador y un hilo por biblioteca.

La referencia es Linux x86-64, GCC 14.2.0, libquadmath, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 y mpmath 1.3.0. La rutina de evolución compila sin contracción de operaciones, como en el registro de partida. El cálculo espectral utiliza el compilador para la arquitectura local. Las aserciones deben estar activas. Si un archivo difiere entre plataformas, revisar la primera diferencia antes de interpretar cifras posteriores.

## Qué se reprodujo al preparar esta entrega

Se reconstruyó el ZIP desde las ocho partes. Se ejecutó una vez cada trayectoria histórica y se contrastaron sus cuatro cortes con los hashes independientes del registro anterior. Se ejecutaron los módulos numéricos por etapas y se repitió el análisis público desde un directorio nuevo. La segunda malla y la transposición son controles del cálculo espectral. No se cuenta la copia de un resultado como una segunda ejecución completa de M2.
