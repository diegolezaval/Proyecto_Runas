# Espera radial sin excitación: contraste de la forma de r≈18

**Dictamen.** La proyección fija distingue a la cargada de la gemela en la espera archivada, pero **no identifica una oscilación propia persistente**. El residuo amplio se redistribuye hacia fuera, sin evidencia de que esa redistribución sea el viaje de la forma seleccionada cerca de r18. No se amplía la espera. Actuador en χ, piloto y automatización siguen en pausa.

[Prerregistro](PRERREGISTRO.md) · [Huella de la forma fijada antes de repetir](FORMA.json) · [Auditoría de los cuatro cortes](cuatro_cortes/INFORME.md) · [Resultado detallado](RESULTADO.json) · [Recibo](RECIBO.json)

## Adquisición y controles

La traza histórica R512 tiene Φ, χ y velocidades solamente en la cara r60; los archivos de retención R256 guardan campos interiores en los cortes, no una traza utilizable para este ajuste. Los otros diagnósticos de traza encontrados pertenecen a aproximaciones de contacto, no a esta espera de las dos donantes. Se repitió sólo τ240…300 con el operador radial histórico, sin excitación, R256, h=0,025, dt=0,0005, 120.000 pasos por donante en serie. Lectura sincronizada cada 0,05: 1.201 instantes por rama, incluidos ambos extremos. Los campos y velocidades completos coinciden exactamente en los ocho cortes; los seis flujos acumulados del integrador coinciden exactamente en las 121 filas archivadas por donante. La comparación de las dos celdas de r60 con R512 da máximos de 7,71×10⁻¹⁶ en campo y 3,78×10⁻¹⁴ en velocidad (en los instantes comunes; no es un control espacial de la trayectoria).

Se mantuvo la forma fijada con τ240, de radio RMS 18,13, y se registraron coeficientes separados para Φ y χ y sus velocidades, fase, sondas a ambos lados y las celdas de r60. Las proyecciones publicadas cada 1 unidad ([cargada](proyeccion_c_cada_1.csv), [gemela](proyeccion_g_cada_1.csv)) se extraen cada 20 muestras de la lectura; el ajuste utiliza los datos cada 0,05, no las series reducidas. Los campos crudos no se suben.

## Validación temporal sin reajuste

Los factores en la tabla comparan RMS de una **proyección fija**, no energía ni amplitudes modales certificadas. El cambio de paso archivado a 0,001 da en los tres cortes tardíos diferencias absolutas por rama de hasta 2,66×10⁻⁷ en la proyección y 1,93×10⁻⁷ en su derivada, comparables al nivel de la gemela. En cambio, en la resta cargada−gemela, las diferencias de paso observadas son ≤5,64×10⁻¹¹ y ≤3,70×10⁻¹¹, respectivamente, en esos cortes. No son cotas entre cortes ni incluyen error de malla de la evolución.

| Lectura | RMS proyección 240≤τ<270 | RMS proyección 270≤τ≤300 | Ω ajustada sólo en la primera mitad | Error conjunto entrenamiento → validación |
|---|---:|---:|---:|---:|
| Cargada | 6,911×10⁻⁵ | 4,409×10⁻⁵ | 0,09761 | 4,62 % → 54,24 % |
| Gemela | 1,489×10⁻⁷ | 2,588×10⁻⁷ | mínimo en borde inferior, no interpretable | 78,57 % → 553,93 % |
| Cargada−gemela | 6,902×10⁻⁵ | 4,395×10⁻⁵ | 0,09794 | 4,63 % → 55,92 % |

Primera y segunda mitad: factores cargada/gemela ≈464 y 170 en desplazamiento; ≈55 y 30 para su velocidad. El contraste de tamaño es claro en la trayectoria fijada; los factores exactos dependen de una gemela muy pequeña. Para la resta, la fase trasladada a τ240 es −0,10554 rad con convención coseno; sin reajustarla, el error en velocidad en la segunda mitad es 60,38 % incluso con una señal proyectada todavía clara. La predicción constante tiene error conjunto de referencia del 100 %. El armónico mejora esa referencia, pero no cumple el máximo preregistrado de 25 %.

## Localización y límite de duración

En 12≤r<22, la forma fija explica aproximadamente el 67 % y el 72 % de la norma cuadrática real diferencial de ese anillo, con radio medio local 19,30→18,72. El anillo, sin embargo, sólo contiene el 4,47 % y el 3,81 % de la norma cuadrática real interior a r40. Para el residuo complejo completo hasta r60, el centro medio por mitad se mueve de 44,42 a 47,07 (en los cuatro cortes: 43,70→44,46→46,79→48,16). Es redistribución exterior de la norma del residuo, no un flujo de energía o carga. Las sondas diferenciales exteriores próximas a r20 y 22 no muestran una sucesión de retardos positivos desde r18; r26/32 y r40 saturan distintos extremos del intervalo examinado en la correlación. Los máximos de varias envolventes están ya en el borde inicial. Por tanto no se sigue un paquete único que parta de r18; tampoco el residuo local se acredita como modo estacionario.

El ajuste diferencial da un periodo candidato de 64,15 unidades: hay 0,468 ciclos por mitad y 0,935 en total. Si ese periodo se mantuviera, lo mínimo para observar dos ciclos en cada mitad sería 256,62 unidades en total, **196,62 adicionales** sobre las 60 disponibles. Es una escala condicional de resolución, no una frecuencia identificada ni una garantía de que esperar más resuelva la hipótesis. No se extendió la evolución más allá de τ300.

## Reproducción

Con una raíz Git del proyecto que contenga los archivos históricos, NumPy, SciPy y compilador C:

1. `OPENBLAS_NUM_THREADS=1 python fijar.py RAÍZ cuatro_cortes/analizar.py FORMA.npy` reproduce la forma fijada.
2. `OPENBLAS_NUM_THREADS=1 python medir.py RAÍZ CARPETA_CRUDOS_NUEVA` recrea, si se desea repetir, únicamente la adquisición descrita.
3. `OPENBLAS_NUM_THREADS=1 python leer.py RAÍZ CRUDOS FORMA.npy Traza_R512_r60_tau300.zip CARPETA_LECTURA_NUEVA` verifica las huellas de los crudos y recalcula el resultado. Este último paso fue el verificado desde copia limpia; no se lanzó una segunda evolución.
