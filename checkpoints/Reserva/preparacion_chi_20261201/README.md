# χ preparado: inventario y flujo inicial en el contacto

**Resultado.** En las 72 configuraciones, preparar χ sin cambiar Φ ni Φ̇ no modifica la carga inicial, su flujo por r60 ni la primera derivada de ese flujo. Cambia el inventario inicial de energía y, por separado, la contribución del mediador al flujo inicial. En la preparación individual de mayor efecto se retiran del campo **2,13047 × 10⁻⁶ M2**; casi todo el cambio de inventario queda ya fuera de la esfera r60 de la donante. No es energía transportada ni entregada a la receptora. El resultado temporal sigue **indeterminado** y no hay piloto.

## Comparación de arranque

Contrastes de la malla fina y preparación dt0005, tomando primero preparado menos sin preparar, después la semidiferencia de las fases +π/2 y −π/2, y por último cargada menos gemela. El flujo por r60 es positivo hacia fuera de la donante.

| Separación | Cambio total de inventario E a s=0 | Cambio de inventario E exterior r60 a s=0 | Cambio del flujo inicial de E | Cambio de la segunda derivada del flujo Q |
| ---: | ---: | ---: | ---: | ---: |
| 80 | 2,80407e−9 | 2,80407e−9 | 6,92106e−15 | 5,27320e−17 |
| 100 | −7,28488e−11 | −7,28488e−11 | 8,64420e−25 | 6,90372e−21 |
| 120 | −4,11731e−9 | −4,11731e−9 | 1,17061e−28 | 9,41520e−25 |

El contraste firmado cancela gran parte del cambio de montaje individual, pero esos costes individuales no desaparecen. Un cambio negativo corresponde a energía retirada, no a un crédito para la Reserva. El cambio total se recalculó por caras de volumen finito y coincide con el valor archivado dentro de 1,28e−21 M2 en las 72 filas. Se repartió entre las dos celdas vecinas el cambio de energía de cada cara interior, y se acotó aparte la asignación de celdas cruzadas por r60. La diferencia absoluta máxima entre el inventario total y el exterior central es 1,24e−13 M2 sobre las tres mallas; la anchura de asignación de celdas es como máximo 1,00e−13 M2. Estos números describen inventarios discretos, no una cota rigurosa del error de discretización continuo.

Si el cambio de aceleración cargada es kΦ con k real, el flujo instantáneo jQ=−2 Im(Φ*∂nΦ) conserva su valor y su primera derivada porque se fijan Φ y Φ̇. La segunda derivada cambia en 2k jQ; el término con ∂n k es real y no entra. Esto da un término cúbico local en la **integral temporal de la diferencia** de flujo Q, no una cota a tiempo finito. Para energía se comparó −χ̇∂nχ antes y después del ajuste, porque las contribuciones instantáneas de Φ se cancelan. La cuadratura de esfera usa 512 y 1024 nodos; ambas resoluciones de paso, la malla fina/gruesa y la caja amplia quedan en el archivo. Las diferencias de cuadratura son controles numéricos, no cotas dinámicas.

## Decisión y próxima prueba

La preparación cambia la condición inicial, no el resultado validado del contacto sin ajuste (31,75 de 40). Los [resultados de cobertura](../cobertura_contacto_variable_20261126/README.md) y la [referencia aislada](../referencia_radial_contacto_20261127/README.md) no suministran por sí solos una historia conjunta ni un techo del error del flujo. Se deja fijado el [prerregistro de la prueba temporal barata](PROTOCOLO.md): construir la respuesta tangente recíproca, verificar primero s≤4 contra el arranque y mantener aparte el saldo de la receptora, los flujos por r60 y cualquier trabajo externo. Sin extrapolar, sin bajar los dos umbrales y sin usar el coste de preparación como entrega. No se ejecutó esa trayectoria ni un piloto.

## Reproducir

Desde la raíz del repositorio:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B checkpoints/Reserva/preparacion_chi_20261201/medir.py
sha256sum checkpoints/Reserva/preparacion_chi_20261201/resultado.json
```

Dos clones limpios reproducen los mismos bytes. [Recibo](RECUPERACION.json).
