# Contacto interno · auditoría del rechazo en s = 31,125

La marcha con selector normal reproduce **249 filas**, 248 aceptadas. Sigue validado **31 de 40**. La primera celda nuclear en r = 0,0125 domina la rama en cuadratura, con **1,011350582e-04** frente a 1,000000000e-04; la alternativa lineal da 1,014849600e-04. Las otras cuatro bandas pasan; [60,160) tiene sólo 3,895706485e-07 de margen.

En la celda dominante, las contribuciones antes de combinar son 9,927396802e-05 de D, 1,466972609e-09 de Q y 1,861089583e-06 de β. Q y β se combinan en cuadratura. Esta comparación se refiere a la lectura puntual, no a eliminar Q de la evolución.

En la energía del transporte de caras 0,25/0,25, **48,18 %** corresponde al resto de realimentación y **51,80 %** al desplazamiento Sx. El resto tiene más efecto en una ventana corta. Se reconstruyen la convolución de las cinco fuentes con cada salto y la dependencia de D y β respecto al trabajo de caras. Mantener el mismo perfil pero activarlo en j=206 sólo mejora j=206–214 y deja la cota en **1,007935294e-04**. Suprimir todas las fuentes de las dos últimas subventanas deja **1,003133849e-04**; tampoco basta.

## Recortes necesarios a historia fija

| Últimas subventanas | Sólo resto | Sólo Sx | Ambos en igual proporción | Directo en caras |
| ---: | ---: | ---: | ---: | ---: |
| 2 | No basta | No basta | No basta | 11,65 % |
| 3 | No basta | No basta | 70,29 % | 8,06 % |
| 4 | 62,05 % | No basta | 42,97 % | 6,27 % |
| 8 | 22,82 % | 44,23 % | 15,05 % | 3,63 % |
| 16 | 10,61 % | 14,88 % | 6,19 % | 2,33 % |
| 32 | 7,09 % | 5,85 % | 3,21 % | 1,71 % |
| 64 | 6,47 % | 3,42 % | 2,24 % | 1,45 % |
| 96 | 5,58 % | 3,03 % | 1,96 % | 1,41 % |

Estas fracciones describen cuánto necesitaría bajar el presupuesto en la trayectoria archivada, no cuánto puede bajarse con un certificado. Se mantiene la carga Q, la alternativa lineal, la parte no lineal y los presupuestos de las demás bandas. Al variar caras se evalúan sus dos ramas de trabajo y los tres límites de β con los valores de entrada archivados más la corrección acumulada de D y β. No se cambia el selector, ningún radio ni el modelo.

**Siguiente comprobación.** Contrastar un recorte certificado del resto de realimentación en 8–32 emisiones y la alternativa conjunta con Sx en 32 emisiones. Conservar la meseta y comprobar todos los radios, en particular [60,160). No volver a marchar un candidato que no cierre la fila congelada. No activar piloto sin cruce atribuible por r60 y entrega útil.

## Reproducción

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python auditar.py
cat resultado.json.gz.parte* | gzip -dc | cmp - resultado.json
```

El guion reejecuta la marcha anterior y exige igualdad byte por byte antes de publicar la sensibilidad. Dos clones limpios produjeron la misma auditoría byte por byte. [Recibo de recuperación](RECUPERACION.json).
