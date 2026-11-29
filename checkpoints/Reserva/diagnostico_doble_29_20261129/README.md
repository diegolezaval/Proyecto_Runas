# Contacto interno: los dos límites en s=29

La marcha se reproduce con la entrada y los radios archivados. No hay nueva extensión: se conserva **28,875 de 40**. En s=29, solo el núcleo y r≥160 superan el límite de 1e−4.

| Zona | Cota | Dónde se alcanza | Qué la domina |
|---|---:|---:|---|
| Núcleo | 1,052998375e−4 | r=0,0125 | D; las caras aportan 86,99 % de ese presupuesto |
| Exterior | 1,032300010e−4 | r=191,6375 | La forma original gana el mínimo local frente a la forma que añade E6 |

En E1, el desplazamiento Sx aporta 61,84 %, el resto 37,65 % y la fuerza prescrita 0,51 %. El resto domina en E4 (82,48 %) y E6 (98,40 %). Las últimas 32 emisiones contienen aproximadamente el 50,44 % de ese resto en E4 y el 77,99 % en E6. El máximo exterior está cerca de la transición entre formas: en esa celda sus dos cotas difieren en 8,54e−9. Por eso no basta afinar la nueva forma en su máximo anterior.

## Márgenes congelados

- En el núcleo, reducir solo Sx requiere 25,31 % en las últimas 32 emisiones o 14,45 % en las últimas 55. Ese cambio, por sí solo, no arregla el exterior.
- En el exterior, a los otros presupuestos fijos, reducir E4 requiere 0,00213690 (3,27 %) o reducir E6 requiere 0,01398438 (53,19 %); quitar toda la energía vecina no basta.
- La realimentación es la única fuente compartida de las tres que puede cerrar ambos fallos al recortarla proporcionalmente. En las últimas 32 emisiones, el núcleo exigiría 33,19 % y el exterior 7,25 %. Aun abarcando 96 emisiones, el núcleo exigiría 22,21 %. Es una sensibilidad hipotética, no un método que ya consiga ese recorte.

**Relevo.** Contrastar por separado y luego conjuntamente dos mejoras acreditables: mantener la ventana y usar el Gram completo para la restauración de carga/fase en Sx del núcleo; y en el exterior reducir E4 o añadir una forma que cubra la transición de r≈192 sin debilitar las cotas lejos de ella. Probar primero a historia y radios fijos y exigir cierre en ambas zonas antes de instalar. No se extiende la corona ni se abre el piloto: siguen pendientes el cruce atribuible conjunto en r60 y la entrega útil.

Dos clones limpios dieron el mismo JSON byte por byte.

[Protocolo y reproducción](PROTOCOLO.md) · [Recibo](RECUPERACION.json)
