# Umbral radial en la cota de realimentación

Base 682706377ba1f8b97e3cab821b4c168228c76578. Reproducir la marcha desde cero publicada y la última fila rechazada en s=24,125. Cotejar luego a idénticos radios y entrada. Mantener los dos mayorantes integrados, el inicializador lineal por matriz de comparación positiva y todos los mínimos previos. Intersectar solo dentro de las cuatro iteraciones de realimentación el nuevo mínimo con las tres alternativas previas.

Para un peso i y t no negativo, descomponer ρ² en una parte uniforme no mayor que t² y el exceso positivo sobre t². Acotar la parte uniforme con X_i ponderado y el exceso por anillos disjuntos con sus X_j locales y máscaras m_ij. Minimizar en cero y las cinco ρ, porque la expresión es afín por tramos en t². Probar extremos, pesos nulos, coeficientes iguales y datos fabricados con masas disjuntas. Emplear evaluación no negativa con precisión extendida y holgura superior; contrastar con Decimal de 70 cifras.

Si y solo si el nuevo contraste fijo admite la fila completa, recalcular desde cero con el nuevo mínimo. Mantener las cinco cajas, M2, el Jacobiano físico, las métricas y los cortes de corona. Reproducir en otro clon limpio; no inferir salida conjunta ni habilitar piloto.
