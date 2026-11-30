# Contacto interno · resuelto el bloque exterior lejano con historia fija

La auditoría reproduce las 248 filas y separa las **113 celdas** fuera de límite en dos bloques: **4** en r = 160,0125–160,0875 y **109** en r = 251,8875–254,5875. Extender de 241 a 250 el extremo derecho de la meseta de E8, con caída 0,15 y sin cambiar su tasa discreta, deja **todo el bloque lejano** por debajo del límite al añadir la forma al banco. El candidato más sencillo con ese resultado usa coeficiente 16 y margen FV positivo de 1,667468167 × 10⁻⁶.

| Envolvente con entrada y radios fijos | Cota máxima | Celdas fuera |
| --- | ---: | ---: |
| Publicada | 1,053275527e−4 en r253,5625 | 113 |
| Con meseta [206,250], caída 0,15, coeficiente 16 | 1,006107962e−4 en r160,0125 | 4 |
| Mínimo de todas las formas y collares ensayados | 1,006107962e−4 en r160,0125 | 4 |

Ninguno de los seis collares que combinan sólo E4 y E3 reduce la cota de las cuatro celdas cercanas a r160. Tampoco basta añadir los demás perfiles de esta prueba. Faltan **0,61 %** en el peor punto. No se instala la nueva meseta por separado: la banda debe cumplir en todas sus celdas. La opción barata siguiente es examinar una forma FV conjunta que reutilice E4, E3 y la energía localizada E6 ya certificada, con su margen y su máximo en toda la banda. Sólo ensayar otro transporte si esa prueba no cubre las cuatro celdas.

Dos clones limpios reproducen los datos byte por byte. El tramo validado permanece en **30,875 de 40**. Sin cambios del modelo, límites, selector, núcleo o banda intermedia. Esto no mide entrega ni habilita el piloto.

[Protocolo](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
