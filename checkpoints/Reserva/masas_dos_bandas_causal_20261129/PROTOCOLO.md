# Marcha causal con masa conjunta desde r=60

Origen: `37d9b26813c19ebbd8bda8a1cddf6ee48408edb6`. Verificar el cribado congelado de ambas bandas y reproducir las 238 filas de la marcha LP. No cambiar la física ni ningún umbral.

Usar desde j=163 (s=20,5) el presupuesto de masa extendido sólo cuando la fila tenga par celular. Primero ejecutar la comparación anterior con la historia de esta variante, luego acotar E6/E7 con los mínimos vigentes y, con esos techos válidos, aplicar dos restricciones adicionales con el piso verificado a partir de r=60. Mantener los cinco techos X y las restricciones de primer pase. Resolver las cuatro emisiones E3/E4/E6/E7 con propuestas LP y certificado independiente. Las emisiones se vuelven a propagar desde s=0, sin trasladar ahorros de la trayectoria archivada. Cada propuesta se acota por el mínimo anterior, y sólo candidatos aceptados alimentan historias.

Conservar las conversiones originales del candidato antes de actualizar E3/E4. Reevaluar además la forma mixta de la banda [60,160) con E3 revisada y E4 de primer pase de la misma fila, conservando otros límites. Usar luego las formas exteriores de E4/E6/E7. El núcleo conserva su refinamiento anterior. Comprobar las primeras 163 filas idénticas, probar radios archivados y comparar con una marcha independiente desde cero con el selector normal. Registrar el primer rechazo, incluyendo una posible limitación de los radios fijos. No se habilita piloto ni se acredita transferencia de energía/carga.

La reevaluación de la forma mixta comienza en la fila j=182, igual que en el conversor original. Las emisiones E3/E4 se pueden ajustar desde j=163 sin adelantar la activación de esa forma. El ejecutor separado reproduce el control con su código histórico intacto.
