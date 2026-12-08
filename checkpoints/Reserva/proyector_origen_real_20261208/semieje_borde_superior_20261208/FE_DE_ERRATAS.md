# Fe de erratas: enlace radial simétrico del semieje

En `f5da9616` se omitió **+1/(9j⁴)** al construir el enlace radial simétrico. Con la cara c_j=j²/40 y las masas w_j=(3j²+3j+1)/192000,

`a_j = c_j/√(w_(j−1) w_j) = 1600/√(1−1/(3j²)+1/(9j⁴))`.

La identidad se obtiene al multiplicar (3j²−3j+1)(3j²+3j+1)=9j⁴−3j²+1. La diagonal 3200+1600/(3j²+3j+1) no cambia. Fue un error en el código y en la fórmula publicada, no un cambio de modelo.

## Corrección y verificación

- `nativo.c` usa ahora un único constructor del enlace correcto en el preacondicionador y en los dos barridos de la base del Green. `control.py` **no** llama ese constructor: construye la matriz directamente desde las masas y las caras, y compara en el origen y en las dos celdas a ambos lados de r=60. A λ=6400, q₀=1 fuerza exactamente **q₁=−1/3**; el enlace anterior daba −√(2/21). En r=60 el regular correcto da q_L=−0,014116864750472466… y q_R=+0,014116048518654104…; el enlace retirado daba −0,01713401720997375… y +0,01713237753555711…, aproximadamente un 21 % más en módulo. En el control corregido, el error absoluto máximo frente a la recurrencia independiente fue del orden de 10⁻³² en ese control. Se verificaron además dos fuentes compactas y la derivada del resolvente por diferenciación directa de la matriz, sin usar la recurrencia de derivada para marcar el resultado.
- Se sustituyen [RESULTADO.json](RESULTADO.json), [COBERTURA.json](COBERTURA.json), [CONTROL.json](CONTROL.json) y sus huellas. Los recintos espectrales antiguos no se deben reutilizar. No se modificaron las retomas ni el prefijo; tampoco la recurrencia FV directa del control hipergeométrico del umbral. Su valor, 17,419852585616…, se volvió a contrastar como control, no como salida de una evolución nueva. Los tres bloques reservados no fijan constantes.
- La sucesión t_j=1/(3j²)−1/(9j⁴) es positiva y no excede 1/(3j²); para j≥2 es decreciente y convexa. La comparación exterior y la variación usada al derivar se verifican con el enlace corregido. Las cotas gruesas de salida y del continuo del extremo se conservaron tras demostrarlas con esa geometría; no se heredaron como validadas del operador anterior. La geometría del pequeño collar de lectura usa fracciones FV escritas directamente con masas y caras y no sufría esa omisión.

## Qué sigue sin decidir

Con la geometría corregida se cerró de nuevo la **regularidad cualitativa** del continuo del borde superior (órdenes ¼ para X,v y ¾ para d y su velocidad). Para afinar se acotaron conjuntamente en las seis muestras el cociente de Weyl, su derivada y las dos funcionales proyectadas: se diferencian el Green, la prolongación geométrica y el lector en las dos hojas antes de formar el salto. Se sigue utilizando el reloj de cada lanzamiento y un único empalme de la adelantada. Las derivadas de punto se entregan como k∂_k, con el ángulo temporal correspondiente registrado; no sustituyen las envolventes entre puntos. Por ejemplo, para Φ de la adelantada y signo positivo en k=6,25×10⁻⁶, el semiancho máximo de k∂_k X es ≈9,7×10⁻⁴, mientras que el de k∂_k d es ≈6,1×10⁻⁹. La diferencia conserva la cancelación entre caras, pero ni esos recintos de punto ni su variación miden la cola para todo corte.

La primera desigualdad que no certifica el presupuesto es la de **primer momento oblicuo del continuo del propio extremo**, aún sin los modos: el mayorante uniforme sigue siendo demasiado grande frente a **6,74×10⁻⁶ E·τ compartidos**. No se interpreta ese mayorante como señal física, ni como divergencia. En el cruce con modos se conserva el extremo del kernel para cada corte final; cuatro cortes no sincronizados con los ciclos se verificaron por aritmética racional. Sigue faltando el control de los pesos según la separación angular y de la suma del cruce a cortes arbitrarios. Por tanto **no se puede cuantificar un remanente certificado** para la fuerza futura y sus cruces. No se abrió el resto de la banda como prueba de cierre.

[Demostración corregida](PRUEBA.md) · [Informe](INFORME.md) · [Recibo](RECIBO.json). Donantes, piloto y automatización en pausa. Ninguna evolución M2 nueva.
