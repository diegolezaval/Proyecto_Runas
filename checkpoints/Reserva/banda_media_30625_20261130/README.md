# Contacto interno · la energía E3 limita s = 30,625

Se reprodujeron las **245 filas** de la marcha causal, sus detalles y la serie E8 byte por byte. El alcance no cambia: **30,5 de 40**. El rechazo en s = 30,625 sigue aislado en [60,160), con cota **1,0365751025741611 × 10⁻⁴** frente a límite **10⁻⁴**. La familia activa `(80, 0, 0)` en la primera celda de la banda, **r = 60,0125**, depende sólo de su energía ponderada E3.

| Variable, con las otras fijas | Recorte requerido para llegar al límite |
| --- | ---: |
| E3 = 0,01728798502 | **0,00060999905** (3,528 % de E3) |
| X3 = 0,04538226090 | 0,02698462778 (59,46 % de X3; cambia la familia activa) |
| E4 provisional = 0,08878243900 | Insuficiente incluso al anularlo |

Reemplazar E4 provisional por el comprometido (0,08843036137) deja exactamente la misma cota. La reconstrucción de E3 con saltos, historia confirmada y factor final atribuye 0,01124430940 a realimentación, 0,00604367454 a la fuerza prescrita y 1,07307 × 10⁻⁹ a Sx. Los defectos de posición y velocidad suman 3,58 × 10⁻¹⁴.

| Últimas subventanas de 0,125 | Fracción mínima de realimentación E3 a descontar |
| --- | ---: |
| 1 (0,125) | Insuficiente incluso al quitar el 100 % |
| 4 (0,5) | 55,00 % |
| 8 (1) | 30,97 % |
| 16 (2) | 19,10 % |
| 32 (4) | 13,42 % |
| 64 (8) | 11,00 % |
| 96 (12) | 8,36 % |
| 245 (historia completa) | 5,42 % |

Son sensibilidades con la entrada y los radios congelados, no recortes certificados. La siguiente prueba es certificar una forma localizada cerca de r60 que se pueda combinar con las existentes celda a celda. Si no alcanza, comparar un límite verificable de realimentación de E3 en las últimas 32–96 subventanas con el recorte requerido. No compensa recalcular sólo la banda exterior ni corregir únicamente la última subventana. Mantener M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y los límites físicos. No se mide transferencia útil ni se habilita piloto.

[Protocolo y reproducción](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
