# Contacto interno · transporte asimétrico de caras en s = 31,625

Dos clones limpios reproducen las 253 filas de la marcha y el diagnóstico de Gram byte por byte. Sigue acreditado **s = 31,5 de 40**. Hay cierre de las cinco bandas sólo a historia fija.

Los tres pesos conservan el mismo soporte de conmutador y la meseta [11,9875; 38,0125]. El perfil 0,25/0,305 retiene exactamente la tasa y los pesos en el soporte de Sx del control. Las colas izquierdas 0,22 y 0,20 llevan sus propios resolventes y Gram. Para las 96 últimas emisiones se aplica un certificado firmado de Sx; antes se usa el mayorante previo mediante dominación de pesos. Fuerza, resto y Sx se acotan para el mismo peso antes de la convolución completa desde el origen. El resto se calcula con objetivo adaptado y verificación dual; la transferencia por dominación conserva los presupuestos publicados cuando es más fuerte. Los saltos, la entrada, los radios y la forma puntual del núcleo son los de la trayectoria archivada.

Se conserva el mejor [control previo](../sx_gram_31625_20261201/README.md), con cota nuclear **1.029958399e-04**. El mínimo con cada perfil nuevo se aplica sólo en la ventana indicada. El resultado mejor da **9.952182722e-05** con 0.25/0.305. En el control de la fila problemática se reconstruyen D=4.459628520e-05, Q=6.113501089e-06, fase β=1.117899987e-04 y trabajo de caras=1.309047444e-05. Se incluye la respuesta del comparador exacto a descuentos sobre caras.

| Perfil | Tasa | Últimas filas | Cota nuclear | Caras que mejoran | ¿Pasa? |
|---|---:|---:|---:|---:|:---:|
| 0.25/0.305 | 0.153332379 | 32 | 9.991331386e-05 | 32 | Sí |
| 0.25/0.305 | 0.153332379 | 64 | 9.952182722e-05 | 38 | Sí |
| 0.25/0.305 | 0.153332379 | 96 | 9.952182722e-05 | 38 | Sí |
| 0.25/0.305 | 0.153332379 | 253 | 9.952182722e-05 | 38 | Sí |
| 0.22/0.26 | 0.134907221 | 32 | 1.000739665e-04 | 32 | No |
| 0.22/0.26 | 0.134907221 | 64 | 9.980975811e-05 | 38 | Sí |
| 0.22/0.26 | 0.134907221 | 96 | 9.980975811e-05 | 38 | Sí |
| 0.22/0.26 | 0.134907221 | 253 | 9.980975811e-05 | 38 | Sí |
| 0.2/0.24 | 0.122627612 | 32 | 1.002165723e-04 | 32 | No |
| 0.2/0.24 | 0.122627612 | 64 | 1.000032414e-04 | 38 | No |
| 0.2/0.24 | 0.122627612 | 96 | 1.000032414e-04 | 38 | No |
| 0.2/0.24 | 0.122627612 | 253 | 1.000032414e-04 | 38 | No |

Se incluyen las entradas y todos los radios en la decisión. Los candidatos espaciales mínimos (collar 80·16384 y E7 pura) siguen siendo comprobaciones a historia fija. No se cambian M2, W física, tolerancias, Jacobiano, fuerza, corona, Θ, M3, main ni el selector. Esto no mide transferencia ni habilita piloto sin E y Q atribuibles por r60 y entrega útil.

**Siguiente comprobación del mismo contacto.** Reproducir desde cero con selector normal, con perfil 0,25/0,305 disponible para la cota de caras desde j=215. Allí da más margen que desde j=221 y mejora las 38 filas donde entra en juego. Propagar su energía desde j=0 con los mismos certificados por fuente de este cribado (incluidos el dual temprano FB desde j=185 cuando baja el mayorante y el Gram de Sx desde j=157). Conservar la cota original como alternativa. Probar las dos conversiones espaciales mínimas en j=252, verificar las 215 filas iniciales intactas y recuperar el nuevo primer rechazo en otro clon.

## Reproducción

`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python checkpoints/Reserva/caras_asimetricas_31625_20261201/cribar.py`

SHA-256 del JSON: `ee1b7d80905bea05ce43809e904d3480e7a25b4d5d1db7dc3c2fe89871f16f30`. Las partes se concatenan en orden y se descomprimen con gzip.
