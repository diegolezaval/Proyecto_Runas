# Batido físico 2–3 y lectura proyectada · Reserva

**Se reproduce el batido físico en ambos pulsos.** Al proyectar **campo y velocidad** con I−P₃ **antes** del lector, el cruce 2–3 y todos los demás cruces que contienen la línea libre 3 desaparecen de esa lectura. Queda cerrada esa partida de **entrada libre proyectada**, con cargo nuevo cero. El batido, sus fases y ambos bordes se conservan en el balance físico.

| Pulso | Módulo del coeficiente de A a la frecuencia positiva, Φ (E) | χ (E) |
|---|---:|---:|
| Original | [5,2595; 5,2605]×10⁻³⁴ | [9,3067; 9,3077]×10⁻⁴¹ |
| Adelantado | [3,8160; 3,8164]×10⁻³⁴ | [1,5288; 1,5291]×10⁻⁴⁰ |
| Adelantado menos original, con fase | [3,8002; 3,8012]×10⁻³⁴ | [1,0413; 1,0416]×10⁻⁴⁰ |

A es la media de la primitiva en dos nodos consecutivos; el término real se reconstruye como dos veces la parte real del coeficiente con su fase. Los ángulos de batido son aproximadamente 7,73263921622×10⁻⁸ rad/paso (Φ) y 4,83697932116×10⁻⁸ (χ). La línea física es persistente, y el borde ponderado crudo no admite una cota uniforme para todos los cortes. Esto no es una divergencia de la entrada proyectada. Las proyecciones firmadas, los intervalos de energía y carga, y ambos extremos se encuentran en los datos de la entrega. Los intervalos de la implementación independiente solapan los del adjunto, con dos configuraciones de norma y filtro.

## Qué queda después de proyectar

El lector conserva la historia y el complemento libre, incluidos sus cruces. Retirar sólo el residuo temporal de la línea 3 dejaría además una parte regular del lector. Esa parte **no** debe confundirse con un batido físico sobreviviente ni suponerse nula en la banda. Aplicar I−P₃ antes del lector retira la respuesta completa de la línea libre de la retoma; no borra ni vuelve a inicializar la historia. La fuerza futura, sus cruces y el error del lector permanecen separados.

## Primera comprobación en el continuo

Se elige la banda superior propagante k=2,5×10⁻⁵…5×10⁻⁵, fuera del extremo terminal. El cambio del salto al retirar el modo es el salto de la ganancia del lector aplicado al modo libre, con sus fases y sus dos caras. Se ensayaron ambos extremos y se cubrió por 32 subintervalos esta corrección de rango uno. En Φ, el cambio del salto normalizado de la cara derecha es **≤1,034×10⁻¹⁰** para el original y **≤2,132×10⁻¹⁰** para la adelantada, máximos sobre la banda y los dos signos. Al inicio de la banda y signo positivo, los intervalos respectivos son [8,523; 9,420]×10⁻¹¹ y [1,406; 1,555]×10⁻¹⁰. La corrección es comparable al salto sin proyectar en las lecturas archivadas. No es una cota de flujo ni de momento. Los controles de la lectura completa usan dos cierres finitos archivados: todavía no encierran el error del semieje ni certifican un primer momento de banda.

Para acreditar la igualdad falta encerrar el salto **completo** del lector proyectado y su derivada en la banda, suprimir el error de pared con la condición de salida y sumar el resto propagante y los cruces sin solapamiento. Después hay que incluir fuerza futura, interferencias y error del lector. Se conservan las tolerancias registradas de 2×10⁻⁸ para E y Q y 2×10⁻⁵ de centroide, con la energía propia de cada pulso. No se vuelve a cargar el cruce terminal de 7,21×10⁻¹² E·τ ni se declara cerrado el presupuesto.

[Derivación](PRUEBA.md) · [Batido](BATIDO.json) · [Banda](BANDA.json) · [Comparación con el adjunto](CONTRASTE.json) · [Recibo de copia limpia](RECIBO.json). Un solo trabajador, sin nuevas evoluciones M2 ni lineales temporales. Donantes, piloto y automatización siguen en pausa.
