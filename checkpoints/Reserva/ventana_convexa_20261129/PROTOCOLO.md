# Protocolo: diseño de ventana con curvatura acotada

Se conservan el caso, el mismo contacto, M2, el techo firmado de la fuerza prescrita, el corte de corona, los cinco cortes y el tubo de error. Se recuperan exactamente los dos controles publicados 0,12 y 0,10 en s=27,125, y se reconcilia el historial completo de E1, D y fase. Se usa 0,10 como contraste cercano porque el recorte congelado de caras en las últimas 32 filas es 1,649 %, frente a 8,465 % en 0,12. Ningún recorte congelado es una marcha.

**Candidato fuera de la escalera de anchos.** Partir de la rampa 0,10 y permitir 13 perturbaciones spline cúbicas multiplicadas por 16t²(1−t)². Las dos regiones constantes y el patrón disperso de [T,W] han de ser idénticos. En la malla FV, imponer monotonía y curvatura máxima ‖AW‖∞ no mayor que 0,028067409335108096 (la de 0,10). Se conservan el piso y la matriz FV que ya verificaban la cota de caras. Para cada par de testigos espectrales v,u con ‖v‖_K=‖u‖=1, la desigualdad γ≥uᵀC(W)v es lineal en W. Se añaden esas restricciones al programa lineal y se vuelve a estimar el espectro en cada propuesta. Se fija un presupuesto de 22 iteraciones; las propuestas de valores propios y del programa lineal no se declaran como cotas rigurosas del óptimo global. Se selecciona la menor propuesta admisible y se verifica independientemente γ²K−CᵀC con Cholesky bandado, reserva y residuo.

**Ensayo.** Si la mejora de γ supera el objetivo geométrico congelado, usar el candidato con toda su propia historia y reevaluar trabajo, proyecciones, E1, carga y fase. Conservar los radios de 0,10 en el tramo archivado desde s=20,5 hasta s=27,125 y terminar en el primer rechazo si no caben la entrada y las cinco envolventes. Si cierra, ensayar la variante adaptativa desde cero con el mismo selector. Se conserva el criterio de validez del piso por fila. La prueba no cambia el criterio de cruce conjunto atribuible por r60 ni la exigencia de entrega útil a la receptora.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 disenar_ventana.py
python3 probar_ventana_convexa.py
sha256sum perfil.json resultado.json
```

Orientación del rechazo siguiente y recuperación del archivo:

```sh
cat resultado.json.gz.parte* | gzip -dc > resultado.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 orientar_ventana.py > orientacion.json
sha256sum resultado.json orientacion.json
```

La referencia ejecutable posterior es `probar_ventana_convexa.trial(step,march,table,profile,False)`; el perfil es el JSON de esta entrega. Las rampas anteriores permanecen como controles.
