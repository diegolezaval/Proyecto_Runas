# Contacto interno · mínimo de caras desde s=20,5 valida hasta s=30,125

La marcha recalculada desde s=0 valida **30,125 de 40**, frente a 29,875 con la activación anterior. Las primeras 163 filas y sus detalles coinciden exactamente con el control. Sólo adelantamos el mismo mínimo localizado de caras de s=23,875 a s=20,5. Los métodos exteriores conservan fórmulas y tiempos de activación; sus presupuestos se recalculan con la nueva historia.

| s | Núcleo | Banda [60,160) | Banda r≥160 | Resultado |
| --- | ---: | ---: | ---: | --- |
| 30 | 8,805273903e−5 | 7,895487025e−5 | 8,954753129e−5 | Pasa |
| 30,125 | 9,396919773e−5 | 8,332324018e−5 | 9,534691449e−5 | Pasa |
| 30,25 | 1,003472319e−4 | 8,800123772e−5 | 1,015993184e−4 | Fallan núcleo y r≥160 |

En s=30 el núcleo queda 11,95 % bajo el límite, frente al margen de 1,06 % estimado con historia fija. En el primer rechazo s=30,25 el exceso es **0,347 % en el núcleo** y **1,60 % en r≥160**. Las otras tres bandas cumplen sus propios radios. Dos clones limpios reproducen las 242 filas y sus detalles byte por byte.

**Siguiente prueba.** Descomponer ambos excesos en la misma fila y con la misma historia de entrada. Para el núcleo, medir la ganancia residual de adelantar el mismo mínimo desde j=163 a j=128 y desde el origen, antes de proponer otro ajuste. Para r≥160, recuperar la celda y la forma activa de la envolvente E4/E6/E7; separar fuentes y medir cuánto necesitaría ahorrar cada opción. Exigir que ambas zonas cierren a historia fija antes de instalar otra marcha. No repetir sin diagnóstico ajustes de masa que ya estén activos.

No se acreditó transferencia útil ni se abrió un piloto. M2, W, tolerancias, Jacobiano, fuerza prescrita, corona y los requisitos de energía y carga atribuibles por r60 más entrega útil quedan intactos.

[Protocolo](PROTOCOLO.md) · [Recibo de recuperación](RECUPERACION.json)
