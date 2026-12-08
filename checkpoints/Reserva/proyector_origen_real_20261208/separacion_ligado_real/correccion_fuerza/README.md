# Fuerza de M2 en las retomas del par de vacío

**El control ciego del lector pasó. La igualdad del presupuesto incidente sigue indeterminada.** Esta entrega completa las seis proyecciones de fuerza M2 que faltaban en cada uno de los 21 estados tras la fe de erratas `8a7309d`. El fallo de `0410415` se localizó en la rutina que escribió la columna de fuerza después de integrar. Los estados, la calibración del lector y los flujos de la continuación libre tienen una verificación independiente de esa columna. [Fe de erratas](../FE_DE_ERRATAS.md) · [Calibración y lectura libre](../INFORME.md) · [Datos corregidos](FUERZAS.json) · [Recibo](RECIBO.json)

## Qué se corrigió

La versión histórica de `retomas.py` tomó `PARAM` de `par.py` como coeficientes de la fuerza. Los tres elementos de `PARAM` ajustan el logaritmo de la amplitud, el logaritmo de la frecuencia y el centro de la portadora en `medir.carrier`. El integrador usa `Grid.theta`. Usó el acoplamiento cuártico B = 99, el trilineal G = 1414,213562373095 y el mixto M = 100. [Integrador y observación](../../crecer.c) · [Preparación de la portadora](../../../carga_lenta_adelantada_20261205/medir.py)

Sean *a* y *b* las partes real e imaginaria de Φ, respectivamente. Con ρ = a² + b² y z = χ, la parte no lineal de la aceleración es

$$
S_a=-Ka,\quad S_b=-Kb,\quad S_z=-(G+Mz)\rho,\qquad
K=2B\rho+Gz+Mz^2/2.
$$

Se proyectó cada componente sobre los mismos dos vectores físicos normalizados en la masa radial FV. En las coordenadas ortonormales del informe, cada suma utiliza el peso $\sqrt{w_i}\,u_{ki}$ una sola vez. Se conservaron el orden y el signo de los dos vectores, con λ₁ ≈ 6400,012364 y λ₂ ≈ 6594,203605. Los valores siguientes reemplazan la última columna de la tabla de retomas del informe original.

| Preparación | τ | Proyección de la fuerza de χ sobre λ₁ | Sobre λ₂ |
|---|---:|---:|---:|
| Original | 600 | 2,540326e−24 | −1,733528e−24 |
| Original | 700 | 1,541075e−24 | 8,784011e−25 |
| Original | 800 | −6,629571e−25 | −6,133883e−27 |
| Original | 900 | 2,464194e−25 | 2,685063e−25 |
| Adelantada | 600 | −6,658609e−25 | 1,451872e−22 |
| Adelantada | 700 | −5,982564e−23 | 2,514795e−22 |
| Adelantada | 800 | 9,165312e−23 | −9,565396e−23 |
| Adelantada | 900 | 8,271203e−23 | −7,562215e−24 |

El archivo de resultados incluye también las dos componentes de Φ. Contiene 10 retomas de la preparación original y 11 de la adelantada, desde el primer corte guardado hasta τ=900. La retoma adelantada de τ=0 precede a la adición de la portadora. Cada fila identifica sus campos y velocidades mediante SHA-256. [Proyecciones y huellas de los estados](FUERZAS.json)

## Reproducción y alcance

Se reprodujeron en serie los dos lanzamientos históricos en dominio creciente con la malla, el paso y el código originales. Coincidieron las huellas archivadas de las series completas de sondas de ambas preparaciones, de las dos series de 30 observables, de los dos lanzamientos y del empalme. Las proyecciones de posición y velocidad coincidieron en los 21 cortes. Los contenedores de retomas incluyen el tiempo de ejecución, por lo que se identificaron por separado los datos físicos y el contenedor local.

Se calcularon la raíz de la masa FV, el producto con cada vector modal y la suma con 64 cifras decimales, partiendo de los valores binarios guardados. La proyección se contrastó con la rutina nativa `crecer.c:toma` aplicada a los mismos campos y pesos. La máxima diferencia absoluta entre las dos implementaciones fue 7,500176e−18. El control de redondeo usa por componente la suma de valores absolutos antes de las cancelaciones. Una segunda copia limpia de las fuentes reprodujo el archivo corregido byte por byte. Las sumas a 64 y 96 cifras dieron los mismos 126 valores al exportarlos a binary64. Se ejecutó además el lector oficial de la fe de erratas en los 21 estados. Las 126 diferencias respecto de la suma a 64 cifras caben en el margen de redondeo correspondiente a cada proyección. Estos controles miden el redondeo sobre la base discreta publicada. [Lector de la fe de erratas](../releer_fuerzas.py)

Desde la copia limpia se reconstruyeron los controles ciegos y las dos continuaciones libres desde τ=600. Las cuatro huellas de las continuaciones y las de `CALIBRACION.json` y `RETOMAS.json` coinciden con la publicación anterior. La lectura completa y el programa independiente de retomas de la fe de erratas también coincidieron valor por valor. El lector conserva sus errores máximos en el control positivo de 4,73×10⁻¹¹ E, 4,74×10⁻¹¹ Q y 7,92×10⁻⁹ E·τ. El máximo cambio por bloque al separar los modos en la cola libre es de 1,09×10⁻²² E y 1,07×10⁻²² Q, al redondeo indicado en el informe original.

Las fuerzas corregidas corresponden a instantes guardados. Para acreditar el presupuesto completo del par aún hace falta acotar la entrada propagante después de τ=900, el aporte de la fuerza futura de Φ y χ y su interferencia en el primer momento, con la energía propia de cada preparación al convertir a centroide. Las donantes, la retención y la descarga siguen en espera.

## Cómo reproducir la corrección

Desde la raíz del repositorio, las órdenes siguientes reconstruyen los dos vacíos históricos con un trabajador y cotejan el resultado publicado. Requieren Python, NumPy, SciPy, mpmath y un compilador de C. Las versiones usadas figuran en el recibo.

```sh
corr='checkpoints/Reserva/proyector_origen_real_20261208/separacion_ligado_real/correccion_fuerza'
tmp=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python "$corr/recalcular.py" --reconstruir-vacio "$tmp/par" > "$tmp/FUERZAS.json"
cmp "$tmp/FUERZAS.json" "$corr/FUERZAS.json"
```

Si ya están disponibles `abierto_original` y `abierto_adelantada` con sus manifiestos completos, basta pasar su directorio padre a `recalcular.py`. La opción `--precision 96` repite el control con mayor precisión. [Código de la corrección](recalcular.py)
