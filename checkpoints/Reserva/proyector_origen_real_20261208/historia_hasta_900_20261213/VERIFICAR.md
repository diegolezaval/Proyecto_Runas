# Revisión independiente de la Reserva para Dot

La pregunta es si la retoma en 900 incorpora una sola vez el efecto de la historia de fuerza entre 600 y 900. La rama es `ciencia/cp12-p4-validacion`. La [base antes de esta entrega](https://github.com/diegolezaval/Proyecto_Runas/tree/f0070751a6a2c3433bbdd1c7037df669797aafa4) fija los algoritmos y los datos de comparación. Trabaja en el commit del enlace, en modo de solo lectura. Conserva la pausa de M2, donantes, piloto y automatización. No publiques cambios ni generes cargos.

## Sin los ocho archivos privados

1. Lee el [informe](INFORME.md), el [método](METODO.md) y el [recibo](RECIBO.json). Comprueba que los 16 SHA-256 de estados en [REPLICA.json](evidencia/REPLICA.json) coinciden con los de [FUERZAS.json](../separacion_ligado_real/correccion_fuerza/FUERZAS.json) para ambas preparaciones en 600, 700, 800 y 900. El cotejo de las huellas acredita identidad de los registros. Para verificar su generación haría falta reproducir el cálculo.
2. En una copia local del commit, dentro de esta carpeta, define `R` como la raíz del repositorio. Se necesitan los 40 archivos de [BASE.sha256](BASE.sha256) con sus rutas relativas a la raíz y esta carpeta completa. El primer control usa sólo Python 3 y lee los archivos.

```bash
R=$(git rev-parse --show-toplevel)
python3 -B propio/verificar.py "$R"
```

3. Repite los cálculos estáticos y el balance desde los controles derivados. Este segundo control usa NumPy y mpmath. Escribe solamente en un directorio temporal nuevo y no lanza M2.

```bash
bash revisar.sh "$R"
```

4. Haz una comprobación algebraica independiente. En [CUENTA_2.json](evidencia/CUENTA_2.json) usa `datos.suma`. Las filas son E, Q, M y las columnas son original, adelantada, adelantada menos original. Para cada fila y columna compara `conjunto` con la suma de `base`, `propio_incremento`, `incremento_con_base` y `base_con_incremento`. Compara también `conjunto − final_128` contra `directo_128`. Repite en la primera malla. Revisa la mitad de peso de las muestras inicial y final y la orientación del conjugado.
5. Reconstruye los tres contrastes. Toma la lectura abierta de orden 21 en 899,999 de [PAR_RESULTADO.json](../PAR_RESULTADO.json), añade el último trapecio de [PREFIJO.json](evidencia/PREFIJO.json) y la columna individual de `conjunto`. Forma el centroide con M/E de cada pulso. Comprueba contra [BALANCE.json](evidencia/BALANCE.json). El valor y la pendiente de la fuerza en 600 ya están sustituidos. El perfil de masa y su primitiva están contenidos en la misma forma. La banda B y los polos tienen contabilidad aparte.
6. Comprueba que la base de [la sensibilidad](evidencia/SENSIBILIDAD.json) es Y, que la suma finita se ha mantenido aparte y que se comparan los cuatro [cortes](evidencia/CORTES.json) sin ajustar el pulso.
7. Examina especialmente [UMBRAL.json](evidencia/UMBRAL.json), [PRIMITIVA.json](evidencia/PRIMITIVA.json) y [POLO.json](evidencia/POLO.json). Revisa la fase de 384000, el uso de la diferencia de saltos, el borde temporal del polo y si la regularización de Abel se distingue del límite ordinario. Un acuerdo entre mallas no da un radio de error físico.

Devuelve un dictamen por cada control, con el archivo, la partida, el valor esperado y el obtenido ante cualquier discrepancia. Indica qué se verificó directamente y qué quedó condicionado a datos o cálculos no disponibles. Termina con la primera objeción que pueda cambiar el dictamen de vacío o, si no la hay, la primera cota pendiente.

La [reproducción completa](REPRODUCCION.md) se documenta por separado para el entorno con los insumos originales y permiso de reproducción. La revisión anterior se puede realizar sin volver a ejecutar M2.
