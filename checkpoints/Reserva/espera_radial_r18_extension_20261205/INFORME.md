# Extensión pasiva R512 de la espera radial hasta τ497

[Prerregistro](PRERREGISTRO.md) · [Resultados estructurados](RESULTADO.json) · [Recibo](RECIBO.json) · [Prueba anterior](../espera_radial_r18_20261205/INFORME.md)

## Empalme y controles externos

Se partió de los dos estados archivados a τ300 en R512. Hasta la primera celda exterior a r60, el mayor cambio frente a la espera R256 fue 2,434×10⁻¹² en campo y 2,015×10⁻¹⁰ en velocidad. En las dos celdas de r60 ambos estados coinciden exactamente con el final de la traza histórica R512. Con la forma de radio RMS 18,13, el salto máximo en la proyección fue 1,026×10⁻¹⁴ y en su derivada 1,778×10⁻¹⁴, sin corregir el empalme. La forma normalizada, los perfiles de referencia del inicio, la alineación dentro de r40 y las sondas se mantuvieron fijos.

Se integraron 394.000 pasos en cada donante, en serie, sin pulsos ni excitación (h=0,025, dt=0,0005). La lectura se tomó cada 0,05 y se unió al tramo previo con una única fila en τ300, usando allí R512. Los campos crudos se conservan en local.

Las 198 filas comunes enteras por rama reproducen exactamente los inventarios y flujos firmados archivados de r40 y r60, y las 789 filas comunes cada 0,25 reproducen exactamente las sondas complejas de ambas caras. El máximo defecto observado de balance interior fue 3,20×10⁻¹¹ en E y 6,82×10⁻¹² en Q. Son controles de contabilidad e identidad de trayectoria, no cotas de error físico.

| Donante | Flujo E / Q en r40 | Flujo E / Q en r60 |
|---|---:|---:|
| Cargada | +1,04580×10⁻⁶ / +1,02662×10⁻⁶ | +6,22439×10⁻⁶ / +5,97359×10⁻⁶ |
| Gemela | +4,84289×10⁻¹¹ / +4,45367×10⁻¹¹ | +1,02029×10⁻¹¹ / +7,79957×10⁻¹² |

Son saldos pasivos desde τ300, no respuesta a una excitación ni prueba de origen en el núcleo. En la cargada, la pérdida de inventario de la corona explica la diferencia entre las superficies: aproximadamente 5,179×10⁻⁶ E y 4,947×10⁻⁶ Q.

## Contraste congelado y cierre

**No se acredita una oscilación persistente con los criterios registrados.** La diferencia cargada−gemela contiene una forma local parecida en ambas mitades y la frecuencia candidata permite 2,002 ciclos por mitad, pero la predicción congelada tiene **158,94 % de error conjunto** frente al máximo de 25 % (100 % corresponde a predecir la media de entrenamiento). La calibración original tampoco pasa, con 118,09 %. El error nuevo en la derivada sola es 167,93 %.

| Lectura | Ω ajustada en τ240…368,5 | Ciclos por mitad | Error entrenamiento | Error validación 368,5…497 | Error en validación con el ajuste original |
|---|---:|---:|---:|---:|---:|
| Cargada | 0,0978750 | 2,0017 | 36,26 % | 159,19 % | 117,49 % |
| Gemela | 0,1458664 | 2,9832 | 72,76 % | 171,68 % | 29.022,38 % |
| Cargada−gemela | 0,0978685 | 2,0015 | 36,17 % | 158,94 % | 118,09 % |

La muestra de τ368,5 pertenece sólo a la validación. Se incluyeron 2.570 muestras de entrenamiento y 2.571 de validación, con los coeficientes de amplitud, fase y offset congelados. La enorme extrapolación del ajuste original de la gemela no debe leerse como un modo: el mínimo antiguo estaba en el borde inferior de la búsqueda y su denominador de normalización es muy pequeño.

Para la resta, a la Ω congelada, las cuadraturas espaciales en 12≤r<22 tienen solapamiento 0,9970 (>0,90) y diferencia de fase 0,329 rad (<π/6). Sus centros son r=19,10 y r=18,81. Estos dos diagnósticos pasan, pero **la norma de esa componente baja al 38 %** de la de entrenamiento. La proyección observada también cae de 4,544×10⁻⁵ a 1,682×10⁻⁵ RMS, al 37 %. Las cuadraturas tardías son un diagnóstico de forma a frecuencia fija, no un reajuste de los parámetros ni una validación de la frecuencia. El centro medio del residuo completo hasta r60 cambia de 47,58 a 48,39. En la segunda mitad se observan retardos exteriores positivos, varios en el tope de la búsqueda y con los máximos de envolvente en el borde inicial. No identifican por sí solos un paquete desprendido de la forma local ni un tiempo de vuelo.

El estudio queda cerrado en τ497. No se prueba un modelo con amortiguamiento, no se extrapola ni se atribuye la salida pasiva a un modo; actuador en χ, piloto y automatización siguen en pausa.

## Reproducción

El [recibo](RECIBO.json) registra huellas, cotejo por rama y tiempos. La adquisición tardó 142,53 s en serie, incluidos registro y cotejos, con 788.000 pasos totales. Desde una copia limpia se regeneró la forma y se releyó la adquisición (resultado, proyecciones y sondas byte a byte), sin repetir la evolución. Los archivos crudos son los de este ensayo y la [espera original](../espera_radial_r18_20261205); no se suben.

- `OPENBLAS_NUM_THREADS=1 python extender.py RAÍZ_REPO CRUDOS_PREVIOS FORMA.npy Traza_R512_r60_tau300.zip CRUDOS_NUEVOS` recrea la adquisición, si se desea repetir.
- `OPENBLAS_NUM_THREADS=1 python leer_extension.py CRUDOS_PREVIOS CRUDOS_NUEVOS FORMA.npy RESULTADO_PREVIO.json LECTURA_NUEVA` reproduce la lectura con el ajuste anterior congelado.
