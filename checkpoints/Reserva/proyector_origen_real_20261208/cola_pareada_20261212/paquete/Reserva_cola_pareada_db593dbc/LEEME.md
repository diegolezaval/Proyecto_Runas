# Reserva · Paso 3 · Comparación del continuo libre de los dos pulsos

**Decisión propuesta para Dot**. Conservar la fase y restar las dos preparaciones antes de tomar valores absolutos. La cota buscada para cada pulso por separado pierde una cancelación decisiva. El intervalo de la diferencia que se presenta aquí corresponde a una parte muy tardía de la lectura. La igualdad en vacío y el paso 3 siguen abiertos.

La [base de trabajo](https://github.com/diegolezaval/Proyecto_Runas/tree/db593dbc3483ec2ae288e7a568153dd2e893171b) es db593dbc, rama ciencia/cp12-p4-validacion. Se usaron las dos retomas reales de τ=600 y las dos historias previas completas, incluidos los 384000 pasos adicionales de la adelantada. Hay una derivación para auditoría y código reproducible. La reproducción por sí sola no acredita todas las desigualdades analíticas.

## Qué cambia

La auditoría anterior identificó el producto con signo entre el residuo de las caras y la velocidad. En χ se aisló la interferencia del perfil de masa con el resto. La contribución de los dos pulsos tiene prácticamente la misma fase. Se propone separar el tiempo con un peso W creciente de 0 a 1 y su complemento 1−W. En cada uno hay que comparar ambos pulsos en el mismo reloj. En W se incorporan los dos signos, los dos campos, el autoaporte del perfil, su interferencia y los autoaportes restantes del continuo libre complementario de B.

**Alcance de la primera partición**. W vale casi cero al iniciar la cuenta en τ=900. Su transición se centra en τ≈1,6×10¹⁹. El cálculo usa integrales y sumas analíticas hasta infinito. Esta escala explica por qué una ventana de cien pasos junto a τ=900 apenas informa sobre la cola. La partición usa q=32 y Λ=2×10⁻²¹. La segunda es una alternativa con otro centro de transición y nunca se suma a la primera.

| Magnitud en W | Envolvente propuesta tras redondeo hacia fuera |
|---|---:|
| Momento centrado del original | [1,7762 · 10⁻³, 1,8594 · 10⁻³] E·τ |
| Momento centrado de la adelantada | [1,7771 · 10⁻³, 1,8603 · 10⁻³] E·τ |
| Diferencia de momentos, adelantada menos original | [3,285 · 10⁻⁷, 1,386 · 10⁻⁶] E·τ |
| Magnitud de la diferencia de energía | ≤3,238 · 10⁻⁹ E |
| Magnitud de la diferencia de carga | ≤1,439 · 10⁻¹¹ Q |
| Cambio del contraste de centroides al añadir solo W al prefijo nominal | [9,71 · 10⁻⁷, 4,10 · 10⁻⁶] τ |

Los dos dominios estáticos, M=2200000 y 2600000, se usan por separado. Se dan intervalos que contienen ambos resultados. Se mantienen las energías propias de cada pulso en el escenario parcial. La tolerancia de centroide se aplica a la cuenta física completa. La cifra del escenario parcial no se puede sumar como si fuera una contribución independiente de los denominadores.

Si se validan las desigualdades, cualquier cota uniforme de los prefijos de un pulso tendría que ser al menos 8,881 · 10⁻⁴ E·τ, más de 135 veces la referencia compartida de 6,53662 · 10⁻⁶ E·τ. W es un promedio de colas y cada cola es una diferencia de prefijos. Ya el control independiente de la constante K para d en χ exige K mayor que 0,52 frente a la meta suficiente de aproximadamente 0,000097. Son dos razones distintas para trabajar con el contraste firmado.

## Qué falta

1. Auditar la fase, la continuación de las dos hojas y los bordes de la primitiva. Si se encuentra un fallo, conservar los controles que sigan siendo válidos y corregir la primera desigualdad afectada.
2. Calcular la parte con 1−W, que incluye el comienzo real de la cola. Se aporta la suma temporal exacta de cada par de frecuencias y una referencia explícita para retirar el término que varía lentamente. La integral de las caras reales con 1−W y su error siguen pendientes. La referencia por sí sola carece de significado como medida de exceso. Los cortes finitos arbitrarios del balance completo también requieren control.
3. Mantener separadas la fuerza entre 600 y 900, las fuerzas posteriores, los modos restantes, las interferencias y el error del lector. Sin estas cuentas, una llegada tardía puede confundirse con una descarga de la Reserva.

El balance corregido de B de 4,492 · 10⁻⁸ E·τ sigue vigente. El margen compartido permanece sin modificar. El cargo nuevo de la línea 3 es cero. M2, donantes, piloto y automatización siguen en pausa. Los criterios del [relevo científico](https://github.com/diegolezaval/Proyecto_Runas/blob/db593dbc3483ec2ae288e7a568153dd2e893171b/CONTINUAR_RESERVA.md) se mantienen.

## Guía del paquete

- [ORDEN_DOT.md](ORDEN_DOT.md) contiene la instrucción de continuación.
- [METODO.md](METODO.md) presenta el reloj común, el salto complejo del residuo y su diferencia. [INTERFERENCIA.md](INTERFERENCIA.md) deriva la suma de masa con fase y ambos bordes.
- [CONTORNO.md](CONTORNO.md) desarrolla el control del resto y de Φ. Su continuación analítica es el punto de auditoría prioritario.
- [RESTA.md](RESTA.md) explica cómo utilizar la referencia para la parte pendiente. La suma sobre pares en pareado.py acepta ambos campos, tiempos finitos e interpolación fraccionaria. La rutina es de referencia y su coste es cuadrático en los nodos angulares.
- [BALANCE.json](evidencia/BALANCE.json) contiene el resultado parcial. [RESTA.json](evidencia/RESTA.json) contiene la referencia y el radio del resto en W. Los otros JSON detallan los errores y controles. [RECIBO.json](RECIBO.json) registra la reproducción.

## Reproducir

En Linux x86-64 se usaron Bash, Python 3.12, NumPy 2.3.5, mpmath 1.3.0 y GCC 14 con libquadmath, en serie. El guion requiere una carpeta de salida inexistente. Ejecutar desde esta carpeta.

    sha256sum -c HUELLAS.sha256
    bash reproducir.sh /ruta/a/Proyecto_Runas /ruta/a/ocho_partes /ruta/a/salida_nueva

El segundo argumento también admite el ZIP reconstruido cuya huella figura en el recibo. Las ocho partes y los archivos del repositorio se reutilizan. El adjunto contiene únicamente el trabajo nuevo y sus comprobantes. ENTRADAS.json fija los 29 archivos utilizados de la base. El comprobador regenera las siete salidas de la auditoría de masa y nueve nuevas, y compara las 16 con SALIDAS.sha256. La última salida de controles integra independientemente el primer iterado del núcleo de Laplace y la referencia. La prueba de caras con cierre plano es diagnóstica. No se usó su dispersión como radio de error. La cota de fase se ensanchó tras un control por cuadratura, y se retuvo el crecimiento logarítmico del extremo alto al sumar E y Q.
