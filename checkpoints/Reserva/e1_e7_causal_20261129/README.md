# Contacto interno · la marcha alcanza s=29,125

El contacto ahora queda validado numéricamente hasta **29,125 de 40**, antes 28,875. Repetir el cálculo con el dual de E1 por bloques y la forma exterior E7 admite dos filas adicionales. No cambia M2 ni se acredita transferencia nueva.

| Prueba | Núcleo r<10 | Exterior r≥160 | Resultado |
|---|---:|---:|---|
| Control publicado en s=29 | 1,052998375e−4 | 1,032300010e−4 | Rechaza |
| Marcha con radios archivados en s=29 | 9,284509977e−5 | 9,205020389e−5 | Acepta |
| Marcha adaptativa en s=29 | 9,233729891e−5 | 9,205020389e−5 | Acepta |
| Marcha adaptativa en s=29,125 | 9,854329059e−5 | 9,840603314e−5 | Acepta |
| Marcha adaptativa en s=29,25 | 1,052023162e−4 | 1,051714872e−4 | Rechaza |

## Qué cambió y qué se conservó

A historia fija en s=29, el dual directo de las cinco normas, sin bloques nuevos, deja 1,004225785e−4 en el núcleo. Añadir la cota por bloques da 9,472144355e−5. Se seleccionó este segundo método; no hizo falta instalar los ajustes previos de Gram o caras FV. Solo cambia la cota de realimentación E1 desde s=25,125, manteniendo todos los mínimos y usando X de cada iteración. La cota E7 usa desde s=29 el mínimo con las formas exteriores vigentes, pero su energía se integra desde el origen, con los mismos saltos. Se conservan la sexta forma, W, el Jacobiano físico, la fuerza prescrita y la corona.

El control se reprodujo sin cambios. El tramo archivado anterior a la activación es idéntico por tiempo físico. Primero se comprobó la aceptación real con los mismos radios del control en s=29 y después se repitió desde s=0 con el selector adaptativo. Quedaron 233 filas aceptadas y un primer rechazo. Dos clones limpios producen el mismo JSON byte a byte.

**Relevo.** En s=29,25 fallan otra vez núcleo y exterior. Reconciliar los presupuestos a la misma entrada y radios con E1 por bloques y las tres formas exteriores en servicio. En el núcleo medir de nuevo la contribución de Sx, resto, fuerza prescrita y trabajo de caras; no inferir el término dominante de s=29. En el exterior localizar el máximo y su forma activa (original, E6 o E7), y cuantificar qué energía/retardo puede reducirlo sobre toda la banda. Medir objetivos congelados antes de formular un nuevo ajuste. No abrir el piloto sin cruce conjunto atribuible por r60 (E≥1,66414371e−6, Q≥1,84762579e−6) y entrega útil.

[Protocolo](PROTOCOLO.md) · [Recibo](RECUPERACION.json)

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/e1_e7_causal_20261129/marchar.py`. Para recuperar los datos sin repetir: `cat resultado.json.gz.parte* | gzip -dc > resultado.json`. Verificar SHA-256 del recibo.
