# Mezcla registrada · detenida en la puerta de vacío

Se integró **únicamente vacío**, una vez, un trabajador. Se usó el pulso exacto del diagnóstico [B sola](../banda_b_sola_20261205/RESULTADO.json), sin modificar fase, llegada ni factores: SHA-256 `9a0b1a8f4859f82c5f2b6d376daa3b7f7fee86d48acae36e52d67b5c6f6eeb6f`. R512, h=0,025, dt=0,0005, s máximo 480. El criterio de puerta se guardó localmente antes de integrar. No se corrieron cargada ni gemela.

## Recurso incidente en r=60

Las ondas entrantes se separaron por signo de frecuencia y dirección mediante las dos celdas y la dispersión FV-Verlet. La carga de cada banda se presenta con su signo físico y se suma por magnitudes, no por el neto. Lectura principal: s=0…480, cadencia 0,0625.

| Componente entrante | Energía | Carga física |
|---|---:|---:|
| A | 0,00700303226333 | −0,00498369781787 |
| B | 0,00649069685293 | +0,00202385605254 |
| Fuera de banda | 2,09176×10⁻⁹ | neta −8,15106×10⁻¹⁰; magnitud 1,02635×10⁻⁹ |
| Total | 0,01349373120802 | 0,00700755489676 por magnitudes |
| Techo | 0,01349374205687 | 0,00960277812217 |

La carga pasa la puerta de lectura: envolvente 0,00700755494814, sin compensar signos. También pasan los residuales de cola en ambas caras: en r60, 1,303×10⁻⁸ E y 1,144×10⁻⁸ Q como máximos absolutos de vacío en 400…480.

**Energía no acreditada.** Todos los cortes y cadencias de la lectura direccional quedaron por debajo del techo, por solo ≈1,08×10⁻⁸ nominalmente. La energía inicial de la onda es 0,01349374192193, con margen de 1,35×10⁻¹⁰. El control de flujo FV nativo, al integrar solo tramos de signo entrante, dio 0,01349825566486: por encima del techo en 4,514×10⁻⁶ y separado de la descomposición modal por 4,524×10⁻⁶. La envolvente empírica registrada es 0,01350278012169. No se equipara esa envolvente con una cota matemática de propagación, ni el valor recortado por signo con una demostración de exceso físico: la discrepancia impide certificar la puerta con el procedimiento fijado.

En s≤140 el flujo nativo ya registra 4,52987×10⁻⁶ con signo saliente, coincidiendo con el tránsito de entrada. Un chequeo posterior de solo lectura separó las dos ondas *entrantes* de Φ y aplicó el recorte por signo a cada una y a su suma. Ninguna por separado mostró signo saliente; la suma reconstruida mostró 4,83696×10⁻⁶. Es evidencia de que la interferencia puede invertir el signo instantáneo y sesgar la lectura por signo, no una corrección del exceso ni una cota de su error al nivel del margen. Los métodos coinciden mucho mejor para **flujo neto** integrado, que no es el presupuesto entrante. Se conserva la regla de parada sin redefinir retrospectivamente el control.

## Estado, coste y verificación

No se midieron salida atribuible de la cargada, ventaja sobre gemela, diferencia del proxy ni origen nuclear: las ramas dependían de aprobar el vacío. **No hay veredicto de descarga para esta mezcla.** No se reescaló el pulso, no se corrieron controles adicionales. Piloto y automatización siguen en pausa.

Vacío: 960.000 pasos en **185,28 s (3 min 05 s)** de integración y adquisición. Se releyeron los NPZ verificados desde una copia Git limpia del antecedente; la puerta y diagnóstico de cruce reprodujeron exactamente sus JSON, sin repetir la evolución. Se conserva el NPZ local. [Recibo de vacío](VACIO.json) · [Huellas de los archivos publicados y locales](HUELLAS.txt).
