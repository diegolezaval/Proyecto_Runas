# Criterio de cola y alcance del control

## 1. Separación exacta en el problema discreto finito

Con H la continuación de la retoma por el operador **lineal** FV–Verlet, se toma H igual a la historia física antes y hasta τ600. El lector retarded se aplica a esa historia empalmada y a la historia física íntegra, con sus tiempos de lanzamiento propios. L denota la traza leída de H y D la diferencia de lecturas. Por linealidad de la lectura de campos y velocidades, la evaluación del flujo se puede escribir exactamente como LL + LD + DL + DD antes de integrar. D contiene toda diferencia dinámica después de la retoma, incluida la producida en el interior que alcanza la cara. El contraste no identifica D como sólo la fuerza exterior.

Con K=4π60²/h, la parte bilineal asociada a dos trazas a,b es:
- E/K = Re[conj(v_a,L+v_a,R)(q_b,R−q_b,L)] + (vχ_a,L+vχ_a,R)(qχ_b,R−qχ_b,L)/2.
- Q/K = 2 Im(conj(q_a,L) q_b,R).

Sustituir cada producto por el producto de sus normas L² en el tiempo, usando los pesos trapezoidales y, para el momento, el peso adicional τ−63,20915581. Sumar las cuatro piezas. Esta desigualdad cubre el valor absoluto integrado de cada flujo, no sólo el saldo. Para cualquier D=D_exterior+D_pared+D_otro, el mismo criterio cubre todas las interferencias usando la suma de las normas para ambos factores; sumar sólo los flujos propios de las piezas no es válido.

## 2. Umbrales de la parte libre y de la memoria

Para el FV radial, sean h=0,025, w_j=∫_celda r²dr y c_j=r_{j+1/2}²/h. La solución regular de (A−κ²)ψ=0 con ψ_0=1 cumple exactamente c_j(ψ_{j+1}−ψ_j)=−κ²Σ_{i≤j}w_iψ_i. Al iterar y acotar el producto por una exponencial:
|ψ_j−1| ≤ exp[κ² h² j(j+1)/6]−1, con j desde cero. El cero cinético corresponde al umbral temporal Φ m=1 o χ m=100. En cada rama de signo, el dato inicial se descompone mediante (q ± v/(iσ))/2, con σ=sin(θ)/dt y 4 sin²(θ/2)=dt²(m²+κ²). El archivo de umbrales calcula momentos con signo y cotas para la proyección contra esta solución regular (no normalizada) para κ≤1/1024. La amplitud de dispersión en la traza necesita además la normalización de la solución de radiación y el término de memoria. No se puede leer el coeficiente de entrada del momento de estado aislado.

En el lead local, 1−T² se anula como raíz cuadrada al acercarse a un borde de banda. En particular, la proyección de dos caras puede amplificar un resto que no se haya acotado en el numerador; la finitud de inventarios y unas pocas ventanas no prueban el cero necesario. El FV real también exige tratar el borde superior y posibles componentes no propagantes: el conteo de Sturm R1024 detecta espectro por encima de 4/h², por lo que no se reemplaza toda la matriz por un lead homogéneo. El conteo no mide cuánto excita cada pulso esos estados ni les atribuye flujo propagante. Debe acotarse el lector causal completo, no sólo la amplitud de una rama en el borde inferior. Una vía suficiente es certificar que las normas temporales con peso τ−c sean finitas y pequeñas. Por ejemplo, una traza cuyo valor y gradiente se acotasen por constantes multiplicadas por τ^(−3/2) ya daría productos absolutamente sumables con el peso del momento; un comportamiento O(τ^(−1)) por sí solo no basta. Si se usa cancelación firmada en vez de una cota absoluta, hay que demostrarla en todos los términos no sumables, incluyendo interferencia.

## 3. Fuentes exteriores y pared

En la convención de fuerza añadida a la línea libre:
SΦ=−[2λ|Φ|²+gχ+ηχ²/2]Φ y Sχ=−(g+ηχ)|Φ|². Las normas en los estados τ600 y τ900 son calculables, pero no encierran S a tiempos posteriores. Por la identidad de Duhamel discreta, hace falta un certificado del forzamiento exterior proyectado a la cara, con memoria y fases, y una cota de su resto en el tiempo. Un máximo instantáneo prolongado sin decaimiento no da un primer momento integrable. No se carga el mismo aporte en la parte libre y en el residuo.

La continuación lineal R1024 usa la pared registrada. Si se recorta un problema sin pared y se le da **exactamente** el mismo estado interior en τ900, una perturbación posterior que entra por la última cara no puede cambiar los dos valores nativos de campo/velocidad en r60 hasta τ938,558. La distancia desde la última celda al sensor derecho es 38 559 celdas y el stencil avanza a lo sumo una celda por paso: la velocidad sufre a lo sumo un paso de adelanto sobre el campo. Es una cota causal local condicionada al mismo estado interior, no una cota del estado sin pared a τ900 ni una cota después de ese horizonte. La cola exterior real más allá de la caja y cualquier eco anterior requieren un dato o certificado aparte. Los modos de una caja rígida no son una aproximación uniforme de la cola dispersiva a tiempo infinito.

## 4. Cierre del presupuesto

Para cada pulso se usa C=c+M/E, nunca un denominador común. Si sobrevienen errores o restos e,m con cotas B_E,B_M y B_E<E, sigue |C_nuevo−C| ≤ [B_M+|C−c|B_E]/(E−B_E); para el contraste se suman los dos límites, excepto cancelaciones demostradas. Se conserva la reserva publicada del prefijo y no se usa el acuerdo numérico de dos contornos para simular una cota física.

Lo que permitiría resolver la primera puerta es un coeficiente de dispersión orientado y fase-resuelta en ambos bordes de banda (o una norma temporal ponderada certificada), acompañado por una cota de Duhamel exterior y por un estado/continuación sin pared verificados. Si hiciera falta adquirir datos adicionales, serían la fuerza FV completa exterior fase-resuelta y la traza a ambos lados de la unión con un exterior radiativo, suficientes para comprobar la parte ya transcurrida del certificado. Ninguna extensión finita de esas trazas, sin el certificado que siga al corte, demuestra sumabilidad.
