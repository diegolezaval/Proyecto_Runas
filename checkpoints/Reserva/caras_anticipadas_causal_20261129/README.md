# Contacto interno · adelantar 12 intervalos el mínimo de caras valida s=29,875

El contacto interno queda validado hasta **29,875 de 40**. Activé sólo el mínimo localizado de caras desde s=23,875, en vez de s=25,375, y recalculé la marcha desde s=0 con el selector normal. Las primeras 190 filas y sus detalles coinciden exactamente con el control. Los ajustes exteriores conservan sus activaciones y fórmulas; sus cotas se recalculan con la historia nueva.

| s | Cota del núcleo | Banda [60,160) | Banda r≥160 | Resultado |
| --- | ---: | ---: | ---: | --- |
| 29,875 | 9,438406471e−5 | 7,487344244e−5 | 8,419741494e−5 | Pasa |
| 30 | 1,007173995e−4 | 7,895880952e−5 | 8,954753367e−5 | Rechaza sólo el núcleo |

En 29,875 la nueva marcha deja el núcleo **5,62 % por debajo** de 1e−4. El cribado a historia fija había estimado 1,30 % de margen: la marcha usa presupuestos recalculados, no el ahorro congelado. El nuevo primer rechazo queda en s=30, con un exceso del núcleo de **0,7174 %**. No se detecta un problema nuevo en las bandas exteriores.

Dos clones limpios reprodujeron las 240 filas y sus detalles byte por byte. Se conservan el modelo M2, la ventana W, el Jacobiano, las tolerancias, la fuerza prescrita y la corona. No se acredita transferencia útil ni se abre el piloto.

**Siguiente prueba.** Reproducir s=30 y evaluar a historia fija si adelantar más el mismo mínimo basta. Comparar j=180 y j=163 frente a j=190, y el límite desde el origen como control de ganancia residual. No instalar nada sin recuperar el margen en todo el núcleo a iguales entrada y radios. Si el margen se agota, separar las contribuciones actualizadas de Sx y del resto a la energía localizada en vez de adelantar por inercia. Mantener los requisitos de cruce atribuible por r60 y entrega útil.

[Protocolo](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
