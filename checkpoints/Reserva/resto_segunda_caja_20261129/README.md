# Reserva: anticipación y segunda intersección de cajas exteriores

**La marcha acredita s=25,625 de 40**, antes 25,5. En s=25,75 solo rebasa 1e−4 la banda r≥160, en 6,79 %. La aceptación no implica que haya cruce atribuible de energía y carga por r60 ni entrega útil. No se ejecutó un piloto.

## Pruebas separadas antes de combinar

Con entradas y radios archivados de la marcha anterior en s=25,625, el máximo exterior es 1,026981593e−4. Sin cambiar las demás emisiones, las ocho anteriores a s=21,5 necesitan un descuento uniforme de 56,92 % del resto de las dos bandas; las últimas 32 requieren 6,48 %, y la emisión final aislada 98,13 %. Esto reproduce los objetivos congelados de la reconstrucción de las dos historias. Se usan la evaluación penúltima en el X final, la última en E y los saltos de métrica posteriores. Los descuentos directos no se suman como si correspondieran a la misma marcha.

| Contraste en s=25,625 | Cota r≥160 | Resultado |
|---|---:|---|
| Anticipar ocho filas, descuento directo únicamente | 1,018811283e−4 | No cierra |
| Segunda pasada en las últimas 32, descuento directo únicamente | 1,018027234e−4 | No cierra |
| Segunda pasada solo en la fila final, descuento directo | 1,026182415e−4 | No cierra |
| Anticipación desde s=20,5 con emisiones posteriores recalculadas y radios archivados | 1,010467347e−4 | No cierra |
| Anticipación y segunda pasada desde s=21,75, misma historia recalculada y radios archivados | 9,997192273e−5 | Acreditado |
| Combinación con selector de radios adaptativo | 9,996607044e−5 | Acreditado |

La anticipación sola ahorra 0,000448065 en E exterior por la vía directa, frente a 0,000907058 al recalcular las emisiones posteriores. Por eso se probó la combinación causal a caja fija en vez de sumar descuentos. Para la segunda pasada se calcularon cajas usando el primer X/E válido, y luego se repitió la comparación desde el estado previo aceptado para ese mismo candidato. El piso de H exterior de 0,189 conserva margen de factorización superior a 9,60e−7. Las filas anteriores a s=20,5 se conservan exactamente.

## Primer intervalo que no entra

En s=25,75 las cinco cotas son [9,626166386e−5, 2,016563144e−5, 2,802383148e−8, 8,156561264e−5, 1,067896529e−4], con radios [1e−4, 3e−5, 3e−8, 1e−4, 1e−4]. El máximo de la banda exterior cae en r=166,4875, forma mixta de 320 celdas de extensión, λ=0 y α=0,25. Con X y E vecina fijos, orientativamente faltaría recortar 0,003832424 en E exterior (15,91 % del resto exterior de las últimas 32 emisiones). No es un ahorro acreditado y la tercera intersección no se presupone suficiente.

**Relevo.** Verificar el objetivo a historia congelada. En lugar de repetir intersecciones, contrastar una cota de realimentación exterior que use la energía espacial FV junto a las cinco normas X. Añadir al dual un peso no negativo sobre el presupuesto E²; verificar una desigualdad matricial para los coeficientes y caras FV, incluyendo el piso firmado y omitiendo solo términos no negativos. El límite celular sigue aplicándose al residuo. Mantener el dual anterior como control admisible, y ensayar a igual entrada y radios antes de cambiar la marcha. Conservar Jacobiano físico, M2, corona y la puerta del piloto.

[Protocolo](PROTOCOLO.md) · [Cribado directo](cribado.json.gz) · [Anticipación a radio fijo](anticipacion_fija.json.gz) · [Combinación a radio fijo](combinacion_fija.json.gz) · [Marcha adaptativa](causal.json.gz) · [Recibo](RECUPERACION.json)
