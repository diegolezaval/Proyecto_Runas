# Cota de extremos ordinarios y control de cortes

Se conservan las identidades, soporte, masas modales y cotas de primera derivada de
[la prueba de partida](../terminal_firmado_20261208/PRUEBA.md), recalculadas con las
dos correcciones. La columna `A2_acreditada: null` no es un cero ni un dato estimado.

Para un signo temporal y un campo, sea A la amplitud del salto de Weyl después
de multiplicar por la ventana cúbica. Sea H=A en la primitiva, y
H=A/(1−z) en el extremo oblicuo. En el caso de signos que se enfrentan,
z=exp(±i(g+x)); para los otros signos el ángulo es una suma de frecuencias.
En todo el soporte, |1−z|≥(g+x)/1,01: para el mismo borde por la cota de
la cuerda, y para el ángulo suma por separación (>0,15 rad). Las derivadas
del exponente respecto a x tienen módulo uno y segunda derivada del ángulo
nula. Con c=1,01, V=1/(1−z), se sigue
|V|≤c/(g+x), x|V'|≤c²/(g+x) y
x²|V''|≤(2c³+bc²)/(g+x).

## Extremos
Póngase hⱼ=sup xʲ|H⁽ʲ⁾(x)|. Si Nb≤1, N|∫₀ᵇ exp(iNx)H dx|≤h₀.
Si Nb>1, la parte hasta x=1/N cuesta h₀. Por encima se integra dos veces
por partes: en b, H=H'=0; en 1/N quedan h₀ y h₁; el integral de
h₂ x⁻² cuesta a lo sumo h₂, pues ∫_(1/N)^b x⁻² dx≤N.
La transición cúbica es C¹; partir en el comienzo de la transición no
añade borde por H ni por H'. La prueba funciona igualmente con el signo
negativo del exponente y admite una derivada segunda débil acotada en
cada compacto. Sin esa derivada sólo se obtiene
2h₀+h₁ log(Nb) para Nb>1.

Para z como arriba, el núcleo original en [l,u] es
`(l z^l−(u+1) z^(u+1))/(1−z)+(z^(l+1)−z^(u+2))/(1−z)^2`.
Se aplican las cotas a l y a u+1 por separado. No se hace una suma de Abel
en el tiempo. Para el término de denominador al cuadrado,
∫₀ᵇ (g+x)⁻² dx≤1/g. Para el término constante del reloj se usa
∫₀ᵇ (g+x)⁻¹ dx≤b/g. Los extremos de la regla trapezoidal conservan
el exponente y se acotan con la misma prueba aplicada a H=A; su costo se
carga en la partida de extremos. La cota |d_m|≤13,3√g |X_m| convierte
1/g en 1/√g para usar la masa modal certificada. El factor de velocidad
discreto se deriva junto a la amplitud; se conserva para ambos signos.
La envolvente del reloj desplazado es 448 (lanzamientos en 0 y −384,
centro 63,20915581), no el desplazamiento desde la retoma.

## Borde de la primitiva
B=Cγ/2·Re(conj(q_R(n))q_R(n+1)−conj(q_L(n))q_L(n+1)).
Se toman las dos colocaciones temporales de cada producto cruzado;
q_L=κX+d y |K₁|≤1,01 para los modos próximos. El término de borde
ponderado se acota en los dos cortes, incluyendo el caso en que la
amplitud se evalúa en n+1 (el cambio de peso de una fila se añade a la
parte sin peso). Para A de Weyl se usa 2h₀+h₁+h₂ con H=A. La parte
común de X y d se anulan como √x: una sola integración por partes
basta en el borde, con ∫₀ᵇ x^−1/2 dx=2√b y la variación unitaria de
la ventana. El B sin peso usa el núcleo geométrico, con dos numeradores
y ∫₀ᵇ (g+x)⁻¹ dx≤2√(b/g), más bordes trapezoidales. No se supone
que el extremo ponderado de B sea cero.

## Segunda derivada y alcance del control
Para la ventana η que vale uno hasta 6×10⁻¹⁵ y cero desde 6,2×10⁻¹⁵:
sup |xη'|≤46,5 y sup |x²η''|≤5766. Si a₀,a₁ son las sumas de supremos
antes del corte, la contribución de sus derivadas al presupuesto de A₂
no excede 5766 a₀+93 a₁. Lo que falta es la suma de supremos de la
segunda derivada del salto antes del corte. El coeficiente de la
segunda derivada del cociente saliente no puede sustituirse por una
malla de valores puntuales de sus dos hojas.

Al diferenciar en k la cola rotante espacial Eⱼ con fase exp(±2ik(j−J)),
la parte de segundo orden contiene (j−J)²(bⱼ+cⱼ exp(∓ik)).
bⱼ es de orden j⁻² y el peso no decae en módulo; aplicar una segunda
derivación absoluta al Volterra exterior no proporciona una cota.
Una estimación firmada tendría que aplicar dos diferencias espaciales
a esa secuencia multiplicada por la solución saliente, conservando
los términos de borde y las diferencias de la solución, y justificar
que ese resultado representa la derivada al retirar el regulador.
Después se debe verificar el recinto numérico de toda la contracción
en ambas hojas, no sólo del cociente por separado.

Los controles finitos comparan cuadratura directa con la expresión de
dos integraciones por partes en ambos cortes usando un modelo complejo
suave de A. No usan los bloques reservados ni acreditan la regularidad
de Weyl. Las cotas numéricas se evalúan con aritmética intervalar en
`extremo.py`; las integraciones de control son verificaciones a alta
precisión, no cotas para las retomas.
