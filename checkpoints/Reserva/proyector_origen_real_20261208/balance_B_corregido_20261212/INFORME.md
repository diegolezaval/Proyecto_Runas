# Reserva · Corrección de índices y balance de la banda B

**Resultado.** Se sustituye el balance de B de `fa9b9d31`, `9d16ff43` y `09f7c92c`. Para los dos pulsos, el autoaporte de B más todos sus cruces con el continuo libre proyectado quedan por debajo de **4,492×10⁻⁸ E·τ**, para cualquier corte finito posterior a τ=900. Los cruces exteriores solos también quedan bajo esa cifra al redondear. El cálculo no acredita la igualdad en vacío: evita que un aporte tardío mal acotado termine atribuido a energía extraída de la Reserva.

| Primer momento en r=60 | Original, E·τ | Adelantada, E·τ | Conjunto, E·τ |
|---|---:|---:|---:|
| Autoaporte de B | 1,506×10⁻²⁰ | 1,221×10⁻¹⁹ | 1,372×10⁻¹⁹ |
| Cruces con complemento interior de I | 1,744×10⁻²⁰ | 1,331×10⁻¹⁹ | 1,505×10⁻¹⁹ |
| Cruces con extremo angular terminal | 3,762×10⁻¹⁷ | 1,262×10⁻¹⁶ | 1,638×10⁻¹⁶ |
| Cruces con los dos tramos vecinos | 1,835×10⁻¹⁹ | 8,837×10⁻¹⁸ | 9,020×10⁻¹⁸ |
| Cruces con 10⁻⁴ < k ≤ π | 1,090×10⁻⁸ | 3,403×10⁻⁸ | 4,492×10⁻⁸ |
| **Suma redondeada después de acumular** | **1,090×10⁻⁸** | **3,403×10⁻⁸** | **4,492×10⁻⁸** |

I es el intervalo de B, 2,5×10⁻⁵…5×10⁻⁵. El balance usa ambas orientaciones, fases, dos signos de frecuencia y los dos campos. [Tabla precisa](evidencia/BALANCE.json). La referencia anterior a B era 6,58154×10⁻⁶ E·τ; se cargan estas cinco partidas una sola vez. Quedan aproximadamente **6,53662×10⁻⁶ E·τ** sin asignar de esa referencia, no una reserva exclusiva de ninguna contribución. El término de línea 3 no se vuelve a cargar. Los límites históricos quedan para comparación, no se reutilizan como certificados.

## Auditoría de la corrección

- En el productor nativo, la posición 0 de `data` contiene η y las posiciones 1–4 contienen los errores de los cuatro observadores **de las dos columnas**. La lectura antigua asignaba η a la cara izquierda, pasaba los errores restantes a su observador siguiente y omitía el cuarto radio. En el primer panel, por ejemplo, el proyector corto recibía el error de la segunda cara (~3,18×10⁻⁸ en vez de ~6,68×10⁻⁵). El lector canónico usa ahora `U[1+r]`; los errores del particular ya estaban desplazados correctamente. La regresión de radios no uniformes falla con el código anterior y pasa en los ocho valores y derivadas de ambas columnas. El recálculo también cambia cómo se encierran el término polinómico y las caras; no se atribuye todo el cambio de las cotas al índice.
- Se comprueba exactamente que, con (t=-1/v_{1,L}), (v_{1,R}=1), la combinación (S=Z_R+t Z_L) anula el proyector corto y (S-(K_2+t)Z_L=Z_R-K_2Z_L) en ambas hojas. La transformación también se aplica a la historia, media fila y separación modal. Los radios se suman en valor absoluto aunque sus centros cancelen. La concordancia de los recintos antiguos en los extremos es un control, no valida las cotas retiradas.
- En el semieje, las soluciones saliente y conjugada tienen Wronskiano de módulo (2sin p) en infinito. El coeficiente común de la regular se cancela frente al Wronskiano. El resolvente se acota por producto de los mayorantes de Volterra, sin pared. En (0≤p≤10^{-8}), se usa la columna regular, que conserva (1-ej(j+1)/6≤q_j≤1) en el soporte, y se contrasta en j=1000. El control independiente da (|W|>0,99840) y (|f_{1001}-f_{1000}|<5,106×10^{-7}). Así la cota del Green no divide por (sin p) en ese panel. La singularidad permitida del **lector** se cancela con la medida angular; el control del collar da (0,501073/sin p<0,505/sin p) como coeficiente de su inverso.
- Se comprobó la identidad exacta del prefijo finito con ambos bordes en cada una de cuatro diferencias. El denominador (|1-e^{pm i	heta}|=hsqrt{m^2+lambda}) no se aproxima por θ. La retoma aporta la media fila por separado. La adelantada ajusta su empalme de τ=0 una sola vez, y conserva el reloj de −384.
- A fracción fija de paso, una ventana finita toma índices consecutivos, incluso si un extremo cae entre muestras. La interpolación separada de dos factores da cuatro productos desplazados con pesos convexos. Cada desplazamiento tiene fase unitaria y deja un error de peso de como máximo un paso, cubierto por el margen de dos pasos de (H). El núcleo geométrico (2/g) acota el momento **con signo**, no la suma temporal absoluta. No se aplica al autoaporte del complemento.

Comprobaciones independientes: [auditoría](AUDITORIA.json) y [regresión](auditoria.py). Véanse [método](METODO.md), [recibo independiente](RECIBO.json) y [recibo del adjunto](RECIBO_ASESOR.json).

## Qué impide aún decidir el vacío

- **Mayor cota nueva, ya acotada:** el cruce lejano de Φ adelantada aporta más del 75 % de la cota de B. Solo la componente de retoma en (0≤p≤0,5) de la orientación (U_B V_{mathrm{ext}}) de Φ adelantada aporta **2,163×10⁻⁸ E·τ** a la cota, no al flujo medido. Afinarla no cerraría el vacío.
- **Primera partida libre aún sin cota de decisión:** el autoaporte del complemento. Sus factores comparten frecuencias y el kernel de separación no ayuda. Probar el flujo firmado del complemento con el borde temporal retenido o, separado de los modos, una cota directa ponderada de las trazas. Por ejemplo, Cauchy–Schwarz daría (Csum_{mathrm{pulso,campo}}gamma|U_R|_w|V_R|_w), (C=4pi60^2cdot40), con la norma tardía de medida (h(	au-c)) y el margen de dos pasos para interpolación. Si todo el saldo de referencia fuese para ese término, su suma de productos tendría que ser menor que **3,6123×10⁻¹²**. Es una escala de descarte del método, no un margen asignado. La prueba debe cubrir el extremo de masa y la acumulación superior conservando los cruces, no extrapolar bloques finitos.
- **Bloqueos independientes:** fuerza futura de Φ y χ y su respuesta causal (autoaporte y cruces), otros modos persistentes con sus bordes, y error del lector aplicable a las trazas físicas. Las seis proyecciones corregidas en cada uno de los 21 cortes y las tres ventanas reservadas no garantizan sumabilidad tras τ=900; no se puede ordenar su magnitud real con lo publicado. Antes de aceptar una cota de fuerza hace falta un mayorante propagable desde la retoma tardía y de sus proyecciones, no otra partición de los cruces de B. Los límites de decisión siguen siendo 2×10⁻⁸ E, 2×10⁻⁸ Q y 2×10⁻⁵ de centroide, usando la energía propia de cada pulso. Aplicar \((\delta M_i-(C_i-c)\delta E_i)/(E_i+\delta E_i)\) por rama antes de tomar el contraste de centroides; no dividir un momento diferencial por una energía común.
- **Coste antes de subdividir:** usaría un solo diagnóstico de coste limitado, sin evoluciones, con inicio en Φ adelantada y controles en ambos extremos y una banda interior. Presupuesto inicial de **5–15 minutos de cómputo en serie** para 32–64 paneles y verificar escalas/estabilidad del método (estimación apoyada en el tiempo del recálculo de este recibo; no incluye desarrollar ni certificar el tratamiento de los extremos). Parar si el tratamiento del borde no prueba integrabilidad o las cotas ya consumen la referencia; solo entonces estimar el coste del cálculo completo. No hay todavía un coste defendible para certificar toda la fuerza futura ni para cerrar el paso 3.

Cargo nuevo de la línea 3: **cero**. M2, donantes, piloto y automatización siguen en pausa.

## Reproducción

Desde la carpeta de esta entrega, con una copia Git fijada a `09f7c92c7a0c27944dcbdff633f5e84a7eb0b419` y las ocho partes originales:

```bash
bash reproducir_publicado.sh /ruta/base-pinned /ruta/ocho-partes /ruta/salida-nueva
```

La lista fija las huellas de las 14 salidas, incluidas las tablas de recintos que se regeneran en el directorio nuevo. La cota anterior de Weyl se incluye comprimida y se valida tras descomprimirla. Los datos crudos no se publican.
