# Protocolo: presupuesto del núcleo y dos rampas de ventana

**Control.** Recuperar exactamente la marcha de la fuerza prescrita con signo. Mantener el mismo máximo de error, salida condicional, signos, cinco bandas, energía, ajustes, corte de corona, carga y puerta de piloto. En s=26,625 usar las cinco entradas y radios publicados. Reconciliar cada fila del historial, no solo las 50 archivadas en el tramo más reciente.

**Presupuesto de núcleo.** En cada fila verificar D, Q y fase, la rama de trabajo y la cota puntual activa. Separar el trabajo conjunto en componentes mediante una asignación positiva, manteniendo el valor de la norma; no equivale a sumar fuentes físicas independientes. En E1 reconstruir la fuerza prescrita, realimentación, Sx y ambos defectos con los saltos de métrica posteriores. Verificar los reinicios de Q y fase. Para el cribado de caras, volver a evaluar el trabajo interior/transición junto a la cara propuesta y transportar el menor D hacia fase sin cambiar las restantes fuentes. Este descuento no es la marcha nueva.

**Candidatos.** Mantener idénticas las zonas constantes de W y el patrón de soporte del conmutador [T,W]. Comparar las rampas completas 0,12 y 0,10, sin cambiar la referencia física. Recalcular para cada W el conmutador, su constante FV y reserva de factorización, curvatura, proyecciones, trabajo, cajas, carga y fase. Se conserva el mayorante firmado de la fuerza prescrita y todos sus controles de residuos.

**Comparación a radios archivados.** Mantener el selector original antes de s=20,5 y, desde esa fila, imponer los radios exactos de la marcha de control hasta s=26,625. En cada caso se recompone la historia desde cero y solo se acepta una fila si caben la entrada y las cinco envolventes en esos radios. No se fuerza aceptación al fijar los radios; se termina en el primer rechazo. Solo tras pasar s=26,625 con radios archivados se permite intentar la marcha que adapta radios. Si alcanzan la misma frontera, se prefiere la menor curvatura, salvo un motivo reproducible en contra.

Se trata de una mejor garantía numérica, no de un piloto ni una demostración de transferencia. Sigue siendo indispensable acreditar conjuntamente energía y carga atribuibles por r60 y la entrega útil a la receptora.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 auditar_nucleo_actual.py
python3 comparar_rampa_corta.py
OPENBLAS_NUM_THREADS=1 python3 orientar_siguiente.py > orientacion.json
sha256sum auditoria.json rampas.json orientacion.json
```

Los archivos publicados son partes ordenadas de gzip (no gzip independientes). Para recuperar los JSON archivados sin una marcha nueva:

```sh
for f in auditoria rampas; do
  cat "$f.json.gz.parte"* | gzip -dc > "$f.json"
done
OPENBLAS_NUM_THREADS=1 python3 orientar_siguiente.py > orientacion.json
sha256sum auditoria.json rampas.json orientacion.json
```

Para reproducir solo la referencia seleccionada en una instrumentación posterior se usa `comparar_rampa_corta.run(step,march,table,.12,False)`, con toda la ruta firmada. El script anterior de fuerza firmada conserva el control 0,20 por omisión.
