# Contacto interno · el dual de E1 cierra el núcleo a historia fija

En las 232 filas del primer rechazo se separó el Jacobiano central firmado, la variación temporal del puente y el incremento por error. Se conservan los tres términos en el candidato real. La combinación del mayorante por bloques y el dual de las cinco normas reduce la cota del núcleo con los mismos radios, entradas y saltos.

| Cribado | Núcleo en s=29 | Ahorro acumulado E1 |
|---|---:|---:|
| Control del cribado anterior, con Gram y métrica FV | 1,047681979e−4 | 0 |
| Candidato E1, últimas 32 filas | 9,419390051e−5 | 5,445058488e−5 |
| Candidato E1, últimas 96 filas | 8,946609842e−5 | 6,358514774e−5 |
| Candidato E1, todas las filas | 8,946534162e−5 | 6,358633980e−5 |

En la ventana de 32 filas había que recortar un 29,87 % del resto propagado de E1. El candidato ahorra un 64,26 %. El recorte incluye el dual de E1 y sus intersecciones con el par de cotas celulares disponible; no se atribuye el ahorro a la norma por bloques por sí sola. El candidato exterior archivado permanece en 9,205020389e−5. Así, **las dos zonas quedan por debajo de 1e−4 a historia fija**, pero todavía no se ha repetido la trayectoria con esos cambios: el tramo causal validado sigue en **28,875 de 40**.

Los controles que eliminan hipotéticamente el incremento, reconstruyendo el dual, no alteran esta conclusión. Para las últimas 32 filas, omitirlo en r<10 apenas cambia la cota del candidato (9,419173876e−5); omitirlo en 10–40 da 8,998594785e−5. No son recortes disponibles ni mediciones de la fuerza física. Los techos regionales independientes pueden exceder la emisión conjunta y no se suman como si fueran un balance.

**Relevo.** Verificar la extensión causal del dual de E1 y de la forma exterior individual [160,208] con E4²+4E7², conservando los mínimos vigentes. Antes de activar E1, reproducir el control de 32 filas y aislar cuánto gana el dual de E1 con el par archivado, cuánto añaden los bloques, y si basta sin instalar el Gram ni la métrica FV. Usar la misma cota celular y las cinco X válidas en cada iteración, no sus valores finales como insumo pasado; propagar E7 desde el origen con los saltos originales. Probar primero el rechazo s=29 a los mismos cinco radios, y solo entonces una marcha adaptativa desde cero. Ninguna nueva transferencia queda acreditada ni se abre el piloto.

Dos clones limpios reproducen el mismo JSON. [Protocolo](PROTOCOLO.md) · [Recibo](RECUPERACION.json)

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/resto_e1_bloques_20261129/separar_e1.py`. Para recuperar los datos: `cat resultado.json.gz.parte* | gzip -dc > resultado.json`; verificar SHA-256 del recibo.
