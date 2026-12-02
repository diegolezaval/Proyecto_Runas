# Retorno radial de la radiación reflejada · puerta previa

**Detenido antes de integrar. Resultado indeterminado para la descarga.** Se comprobó la procedencia de la onda dominante, se invirtió su corriente radial inicial y se conservó su carga positiva. No se acreditó que el recorte pueda alterar el contraste de descarga en menos de su reserva de error. Se realizaron cero integraciones M2. No hay un flujo acumulado, una pérdida nuclear ni una cota superior de extracción medida; no se emite un negativo físico. Sin captura, recarga ni piloto. La automatización continúa en pausa y no se reabre el contacto con χ preparado.

## Archivo y dirección

- Se verificaron SHA-256, CRC y metadatos de los seis NPZ. Todos contienen Φ real e imaginaria, χ y sus tres velocidades. Las preparaciones R512 y R576 con h=0,025 coinciden exactamente en los seis arreglos para r<360 en ambas ramas, y lo mismo para su diferencia. Según el soporte histórico r≤144 y la velocidad característica unitaria del continuo, en R512 la primera reflexión de pared de la señal diferenciadora no puede llegar a r=360 antes de τ=520; la preparación termina en τ=300. Hacia r=60 el primer retorno histórico sería s=520, fuera de la prueba prevista. El cotejo de cajas es el control numérico independiente de ese argumento continuo. El 99,85% de la E cuadrática exterior está en 140<r<180; más allá de r=360 hay 2,89×10⁻⁹ E y −9,00×10⁻¹⁰ Q. Esto respalda la procedencia de la onda dominante; no separa todas las colas salientes del fondo.
- El recorte principal tiene rampas coseno 60…62 y 350…360. La fase adicional de la copia conjugada es cero en las coordenadas archivadas; la fase del máximo de |rΦ| incidente respecto de la media compleja del núcleo cargado es 2,24704 rad en ambos archivos finos. Es el mismo pulso para ambas donantes. Se verificó la inversión exacta, cara a cara en la fórmula FV, por simetría de la operación: la suma radial de la corriente inicial de E cambia de +0,320667 a −0,320667, y la de Q de +0,100027 a −0,100027. Son corrientes instantáneas sumadas espacialmente, no flujos de paso por r60. Las pequeñas contribuciones de sentido contrario están en el JSON.
- Inventario inicial del pulso en vacío: E=0,33784528065 y Q=+0,10536713650. Los incrementos M2 sobre cargada son 0,33784447043 y +0,10536635891; sobre gemela 0,33784528163 y +0,10536713745. El desajuste de inyección entre bases ya es −8,11×10⁻⁷ E y −7,79×10⁻⁷ Q y debe informarse como interacción de entrada, no como extracción. Las cifras exteriores excluyen la cara r60; su mitad para el inventario interior cambia en −1,95×10⁻¹² E en cargada y +2,89×10⁻¹⁴ E en gemela. Las celdas interiores no cambian.

## Por qué no se integró

| Diagnóstico en R512, h=0,025 | E | Q |
|---|---:|---:|
| Reserva de recorte (parte de 3U) | 4,1604×10⁻⁸ | 4,6191×10⁻⁸ |
| Cambio absoluto en vacío del recorte principal respecto del exterior sin rampa | 3,4033×10⁻⁷ | 4,1366×10⁻⁷ |
| Diferencia absoluta entre recortes 60…61 y 60…64 en vacío | 8,1106×10⁻⁷ | 6,1780×10⁻⁷ |
| La misma diferencia para el incremento diferencial cargada−gemela | 1,5545×10⁻⁷ | 1,4776×10⁻⁷ |

El cambio entre rampas en vacío equivale a 19,5 y 13,4 veces la reserva de recorte. Al restar el inventario común de vacío, el incremento diferencial de las donantes aún cambia unas 3,7 y 3,2 veces esa reserva. R576 reproduce la sensibilidad y R512 con h=0,05 conserva el mismo hallazgo. En el cascarón 60<r<80, la diferencia original contiene ≈6,58×10⁻⁶ E cuadrática y +5,85×10⁻⁶ Q. El término de cara al comparar rampas se contabiliza por separado del inventario interior.

Estas son diferencias de entrada, no cotas para una salida dinámica. No se trasladan numéricamente a un supuesto error en r60: para ello haría falta aislar el componente radiativo cerca del corte con trazas separadas que lo sigan en el tiempo, o disponer de una cota de cómo su exclusión afecta la futura respuesta de las dos bases. Los inventarios y una sola instantánea no proporcionan esa cota. Una coincidencia entre cajas no elimina esta ambigüedad de recorte. No se cambia la rampa ni se busca otra fase después del dictamen.

[Protocolo fijado antes del diagnóstico](PROTOCOLO.md) · [Datos y diagnósticos](RESULTADO.json) · [Script de verificación](puerta.py) · [Recibo de reproducción](RECUPERACION.json)
