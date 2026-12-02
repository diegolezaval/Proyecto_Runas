# Protocolo fijado antes del cálculo

Separación 80, malla FV 0,5, caja (160,224), cargada/gemela y fases ±π/2. Único intervalo 0–0,04 con empalme en 0,02; cada tramo tiene cuatro paneles de 0,005. Misma traza de 512 nodos en r60 donante y r40 receptora.

Tres máscaras por centro de celda, disjuntas y exhaustivas: distancias al centro donante ≤12, al centro receptor ≤12 y complemento de ambas. El radio 12 se toma del diagnóstico espacial anterior, no se ajusta con los resultados. Las máscaras sólo particionan los residuos base y tangente. No recortan ni el operador espacial ni el acoplamiento base–tangente que induce cada origen. La referencia y el operador son los mismos en todos los canales.

Transportar al segundo tramo los cuatro márgenes de estado de cada origen, sin reiniciarlos. El salto numérico de posición o velocidad por el cambio de representación se asigna exclusivamente a un cuarto término contable, empalme, sin crear una región espacial adicional. Un salto de aceleración no es un impulso de posición ni de velocidad; su efecto se recoge mediante los residuos del segundo tramo. Registrar la magnitud de ambos. Separar lo heredado y las nuevas fuentes del segundo tramo.

En las trazas, separar el contributo lineal y autocuadrático de cada origen y los productos ordenados entre orígenes. Comparar su suma con el cálculo directo sin máscaras bajo la misma malla, paneles, regla de propagación y mayorante del acoplamiento. Evaluar los cuatro casos y el contraste por pesos absolutos, no por cancelación de signos. Identificar el mayor contribuyente a las cotas, no inferir dominancia del error real a partir de sólo cotas superiores. No extrapolar ni lanzar piloto. Si falta envolvente posterior verificable, detener esta vía en 0,04.
