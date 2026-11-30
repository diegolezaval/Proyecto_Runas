# Contacto interno · el presupuesto de caras domina el rechazo en s = 30,875

La auditoría reproduce byte por byte las **247 filas**, incluidos los registros E8 y la conversión E2/E3. El tramo validado sigue en **30,75 de 40**. En s = 30,875 sólo falla el núcleo, con **1,054237717 × 10⁻⁴** frente a 10⁻⁴: un exceso de **5,42 %**. La rama en cuadratura determina el máximo en la primera celda de la malla, r = 0,0125. La rama lineal da una cota ligeramente mayor (1,057886456 × 10⁻⁴).

La parte de D por sí sola aporta 1,035789229 × 10⁻⁴ en esa celda. A iguales entrada y radios, D necesita bajar de 4,533389378 × 10⁻⁵ a 4,296004508 × 10⁻⁵ (**5,24 %**) si Q y β se conservan. No basta anular Q o β. El término de caras representa el **82,17 %** de D; dentro de la energía local de caras, el desplazamiento Sx representa el **63,67 %** y la realimentación el **35,61 %**. Son contribuciones a una cota de error, no a la energía entregada.

| Últimos pasos | Recorte de caras | Recorte equivalente si se modifica sólo Sx | Sólo realimentación |
| --- | ---: | ---: | ---: |
| 1 | No basta | No basta | No basta |
| 8 | 16,05 % | No basta | No basta |
| 16 | 10,10 % | 91,91 % | 81,37 % |
| 32 | 7,40 % | 34,09 % | 45,42 % |
| 64 | 6,43 % | 15,93 % | 31,74 % |
| 96 | 6,29 % | 11,79 % | 27,18 % |

Los porcentajes son umbrales de cribado con historia congelada, no recortes demostrados. Adelantar a j=0 el mismo mínimo de caras apenas baja la cota a 1,054137987 × 10⁻⁴; tampoco basta eliminar la contribución de la fuerza prescrita a la energía local de caras. El siguiente cálculo del mismo frente debe contrastar un nuevo límite certificado de Sx hacia las caras sobre 64–96 pasos, o una forma de caras con transporte mejor localizado. No tocar Q, β, tolerancias, modelos o bandas que ya pasan para forzar el resultado. No se habilita piloto ni se infiere entrega.

[Protocolo y reproducción](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
