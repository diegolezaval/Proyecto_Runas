# Reserva · Cruces exteriores del corte suave en r=60

> **Resultado histórico.** El lector de estos recintos usó un desfase de un índice en los radios de proyección. No volver a cargar estas partidas: el [balance corregido](../balance_B_corregido_20261212/INFORME.md) las sustituye.

Se verifican dos tramos nuevos del continuo libre proyectado frente a la banda suave (B=eta G), con el primer momento de energía centrado en 63,209155810178025. Se acota el valor absoluto del momento **con signo** para cualquier corte posterior a (	au=900). La retoma es (	au=600); se preservan reloj, fase, ambas hojas y signos de frecuencia, y un solo empalme de la adelantada. Los modos persistentes quedan fuera.

| Tramo del continuo que se cruza con B | Original (E·τ) | Adelantada (E·τ) | Conjunto (E·τ) |
|---|---:|---:|---:|
| (x>5,99×10^{-15}), hasta (k=2,5×10^{-5}) | 4,077×10⁻¹³ | 7,496×10⁻¹³ | 1,158×10⁻¹² |
| (5×10^{-5}<k≤10^{-4}) | 1,688×10⁻¹³ | 2,714×10⁻¹³ | 4,401×10⁻¹³ |
| **Solo esos dos tramos** | **5,765×10⁻¹³** | **1,021×10⁻¹²** | **1,598×10⁻¹²** |

Suma por orientación: (≤8,006×10^{-13}) para (overline U_B V_R) y (≤7,968×10^{-13}) para (overline U_R V_B). Las sumas se hacen antes de redondear las entradas. En los mismos tramos se obtiene (≤4,199×10^{-21}) E y (≤2,792×10^{-24}) Q. No se suma otra vez el extremo (x≤5,99×10^{-15}), el cruce interior ni el autoaporte de B.

### Revisión del adjunto

La reproducción aislada reconstruye el ZIP íntegro desde ocho fragmentos y verifica los miembros. Se fijan las 30 dependencias por SHA-256 en la revisión `9d16ff43`. Se regeneran siete archivos, incluidos 2 048 recintos en 256 intervalos y 2 895 discos de Weyl, y se cotejan con las huellas esperadas. El recorte menor del primer intervalo es angular y se hace por campo. Los dos extremos compartidos pasan el cotejo complejo, 32 componentes cada uno. La prueba solo usa el **valor** del salto proyectado, no las tangentes de la adaptación de aritmética dual. El contraste racional comparte los saltos pero no usa el integrador principal; aplicar las cotas analíticas de velocidad de la sección 4 da también una suma menor que (1,598×10^{-12}) E·τ.

La sección 5 es válida para el **momento integrado con signo**, no para una suma de valores absolutos en el tiempo. En cada producto, la suma geométrica usa la diferencia angular, mientras el peso sobre B reemplaza su densidad (a) por ((t_0-c)a+ih,a') con exponente positivo. El corte suave anula el borde de integración espectral. Para cortes entre muestras, a fracción de paso fija los índices son consecutivos; la interpolación lineal de ambos factores es combinación convexa de cuatro productos de índices corridos. Los corrimientos introducen fases unitarias y (h(r-j)), cubierto por (H); interpolar el flujo directamente también queda cubierto. El factor de reducción de [SEPARACION.json](evidencia/SEPARACION.json) requiere una **norma exterior de todo el reloj**. No se aplica a una norma restringida a (	au≥900).

### Evaluación del intervalo restante: (10^{-4}<k≤pi)

**No se acredita una cota numérica de ninguno de los dos pulsos en todo el intervalo.** La comprobación independiente de la sección 5 recompone los ocho intervalos para ambos campos, con los dos arcos de frecuencia. En el primero, ((10^{-4},10^{-3}]), la separación reduce los coeficientes de la norma completa de (V_Phi) a 4,795052 (original) y 5,463506 (adelantada), frente a 0,088445 y 0,101359 para (U_Phi). (V_Phi) de la adelantada es el mayor **multiplicador**, no un máximo de flujo medido. Al otro extremo, (3≤k≤pi), la reducción en Φ es menor que (2,481×10^{-6}). Ninguno multiplica una norma medida por este adjunto.

La partida de los dos tramos consume (1,598×10^{-12}) E·τ de una referencia compartida de (6,74×10^{-6}) E·τ. Partiendo de los (6,58154×10^{-6}) históricos sin asignar y descontando una sola vez las cuatro partidas compactas (propia, interior, terminal exterior y los dos tramos aquí sumados), quedan **aproximadamente (6,5815383×10^{-6}) E·τ de referencia sin asignar**, no un permiso de gasto del intervalo restante ni de la fuerza. Si una sola fila de (V_Phi) del primer intervalo consumiera todo eso, necesitaría (L_mathbb Z(V)≤1,37256×10^{-6}) (original) o (≤1,20463×10^{-6}) (adelantada), como escalas suficientes para esa comparación optimista. No se ha medido un exceso. [RESTO.json](RESTO.json) conserva por campo y pulso los coeficientes y escalas en todo el dominio.

La primera desigualdad que deja de estar respaldada aparece **justo después de (k=10^{-4})**: falta una envolvente del salto completo para las dos combinaciones firmadas (U,V). Al cruzar ese punto, (e=4sin^2(k/2)) sale prácticamente de la región (e≤10^{-8}) del resto validado del brazo largo; Weyl tampoco se ha validado en el resto. No basta subdividir con el mismo evaluador: el prefijo Taylor depende del ángulo de borde y exige cambio de fase menor que 0,001, mientras que en (k=0,001), para Φ, ya acumula 0,00600 y 0,00985 en los dos relojes. Además, a (k=3) el prefiltro se deshace con un factor (>1,64×10^{55}); cerca del umbral de masa no se debe confiar en cancelar con una resta de esos términos enormes.

Antes de subdividir de nuevo, la alternativa suficiente es **encerrar directamente la integral angular ponderada de ambos saltos** (J(Z)=int |Z|/g,darphi) por pulso y campo. Para ello se necesita un resolvente sin el prefiltro singular en el umbral, continuar los brazos de proyección y transformar el prefijo causal en el reloj original mediante centros angulares locales (o una evaluación trigonométrica certificada con envolvente entre nodos). Se verifica continuidad compleja en (10^{-4}) y se incluye un recinto analítico integrable de la combinación firmada en (k	opi). Así no se requiere una norma cuadrática finita en el extremo si (J) sí es finita. Como prueba suficiente de escala, una envolvente uniforme de 0,03110 **para ambos factores, campos, pulsos y signos** en el salto ya normalizado bastaría para quedar bajo la referencia sin asignar, sin adjudicarla. Las integrales locales con el factor (1/g) son preferibles a exigir un mismo máximo en todo el intervalo. Nada aquí demuestra divergencia, ni que exista una cota suficientemente pequeña para el complemento.

El autoaporte del complemento, modos persistentes, fuerza futura, sus interferencias y error del lector siguen aparte. Cargo nuevo de la línea 3: **cero**. M2, donantes, piloto y automatización siguen en pausa.

### Reproducción

Con una copia fijada a `9d16ff43590e7c67893ce01ea43e835ff11546c6` y las ocho partes originales, ejecutar:

```bash
bash reproducir.sh /ruta/Proyecto_Runas /ruta/ocho_partes /ruta/salida_nueva
python3 -B auditar_separacion.py \
  /ruta/Proyecto_Runas/checkpoints/Reserva/proyector_origen_real_20261208/cruces_banda_20261211/RESULTADO.json \
  /ruta/salida_nueva/SEPARACION.json /ruta/salida_nueva/RESULTADO.json /ruta/RESTO-reproducido.json
cmp RESTO.json /ruta/RESTO-reproducido.json
```

Los dos JSON voluminosos se guardan comprimidos; [SALIDAS.sha256](SALIDAS.sha256) coteja los bytes **descomprimidos**. No se incluyen los estados ni los datos crudos. [Método](METODO.md) · [Tabla](evidencia/RESULTADO.json) · [Recibo independiente](RECIBO.json) · [Recibo del adjunto](RECIBO_ASESOR.json).
