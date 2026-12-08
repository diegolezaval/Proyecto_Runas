# Fe de erratas: fuerza proyectada en las retomas del modo ligado

En la entrega 0410415, el cálculo de la fuerza en retomas usó por error los tres ajustes de la portadora en lugar de los acoplamientos del modelo M2. Quedan anuladas todas las entradas de `proyeccion_F_en_retoma_no_en_intervalo` del JSON histórico (para Φ real, Φ imaginaria y χ). En el informe histórico sólo se mostraba χ. Los números retirados no deben interpretarse como una medida ni una cota de la excitación.

La evolución física usó `Grid.theta` y no estos ajustes; tampoco usaron la función equivocada los controles ciegos, las amplitudes de campo y velocidad, el balance de los estados ni la comparación de la continuación libre. Se conservan todos los demás campos del JSON. No se modificaron los parámetros de la portadora en el empalme donde sí corresponden.

## Corrección probada, cifras físicas pendientes

El código corregido lee los acoplamientos canónicos de M2: 99 (cuártico), 1414,213562373095 (trilineal) y 100 (mixto). Se comparó la fuerza Python con el registrador C de la evolución utilizando cuatro estados de prueba de una celda, sin avanzar Verlet. Para el primer estado el C devuelve (−4,2436351871×10⁻⁶, +8,4872703742×10⁻⁶, −7,0710828119×10⁻⁵). La comprobación y la eliminación de la columna inválida se reprodujeron byte por byte desde una copia limpia. Véanse [control](CONTROL_FUERZA.json) y [recibo](RECIBO.json).

No se encontraron las retomas crudas de dominio creciente en el entorno disponible para esta corrección. Por eso se retiraron las cifras sin sustituirlas por valores no verificados. Con las retomas originales, `releer_fuerzas.py` comprueba las huellas registradas y recupera sólo la proyección puntual en cada corte; no requiere volver a integrar. La comprobación no recupera la historia de fuerza a paso nativo ni acota las interferencias futuras.

**El presupuesto sigue indeterminado.** No hubo nuevas evoluciones y no se abrieron las donantes.
