import hashlib,json,platform
from decimal import Decimal,localcontext,ROUND_FLOOR,ROUND_CEILING
from pathlib import Path
import numpy as np
import mpmath as mp
def read(p):return json.loads(Path(p).read_text())
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sci(x,p=3,up=False):
    x=Decimal(str(x))
    if not x:return '0'
    with localcontext() as c:
        c.rounding=ROUND_CEILING if up else ROUND_FLOOR
        return f'{x:.{p-1}E}'
def iv(x,p=3):return f'[{sci(x[0],p)}, {sci(x[1],p,True)}]'
a=read('RESULTADO.json');b=read('R320000.json');f=read('FLUJOS.json');c=read('CONTINUO.json')
for line in Path('LIMPIA.sha256').read_text().splitlines():
    h,n=line.split();assert sha(n)==h
def overlaps(x,y):
    X=list(map(Decimal,x));Y=list(map(Decimal,y))
    return max(X[0],Y[0])<=min(X[1],Y[1])
rows=[];allr=0;count=0
for name in ('original','adelantada'):
    for g in ('inferior','superior'):
        for m,field in (('1','Φ'),('100','χ')):
            for sg in ('1','-1'):
                r=a['intervalos'][g]['ramas'][name]['canales'][m][sg]
                r2=b['intervalos'][g]['ramas'][name]['canales'][m][sg]
                assert all(overlaps(x,y) for x,y in zip(r['residuo'],r2['residuo'])),(name,g,m,sg)
                assert all(overlaps(x,y) for x,y in zip(r['numerador'],r2['numerador'])),(name,g,m,sg)
                allr+=1;count+=r['excluye_cero']
                stat='Excluye cero' if r['excluye_cero'] else 'Indeterminado'
                rows.append(f"| {name} | {g} | {field} | {'+' if sg=='1' else '−'} | {iv(r['modulo_residuo'])} | {stat} |")
signed=[]
for n in ('original','adelantada'):
    for g,z in f[n]['900_1000'].items():
        vals=' | '.join(iv(x) for x in z['EQM'])
        signed.append(f"| {n} | {g.replace('_',' ')} | {vals} | {iv(z['M_borde'])} |")
cx=[]
tau0=900;t1=1000;dt=Decimal('.001');center=Decimal('63.209155810178025')
C=Decimal('1809557.368467722')
weight=(Decimal(t1-tau0)*(Decimal(tau0+t1)/2-center)).sqrt()
for name in ('original','adelantada'):
    by={}
    for m,field in [('1','Φ'),('100','χ')]:
        X=Decimal(0);V=Decimal(0)
        for pole,z in a['intervalos'].items():
            k=max(abs(Decimal(y)) for y in z['K1'])
            fac=(1+k*k).sqrt()*weight
            for ss in z['ramas'][name]['canales'][m].values():
                hi=Decimal(ss['modulo_residuo'][1])
                X+=fac*hi
                V+=fac*hi*max(abs(Decimal(v)) for v in ss['sin'])/dt
        by[field]=(X,V)
    cx.append('| '+name+' | '+' | '.join(sci(u,4,True) for field in ('Φ','χ') for u in by[field])+' |')
txt=f"""# Reserva: residuos causales del lector a partir de las retomas abiertas

**Hay oscilaciones persistentes del lector en ambos pulsos; la igualdad física sigue indeterminada.** Con los insumos recuperados, el intervalo del residuo excluye cero en **{count}/{allr}** casos (dos pulsos, dos polos, dos campos y dos signos). Este resultado concierne a la historia registrada seguida por su continuación **libre**. No confunde el artefacto del lector con energía incidente ni contradice por sí solo la posible igualdad. Las donantes y el piloto siguen en espera.

## Datos, frontera y redondeo

Coincidieron las huellas de los ocho fragmentos, el SHA-256 del ZIP compuesto `21526e2575a81e47a3674238e4e5ed551d6d6578588319efed6da2fbe67dd679`, todos los miembros y los bytes de campo y velocidad de ambas retomas con las huellas de cab6a71. La última fila de cara coincide con los campos de las dos celdas de cada retoma. Se usaron 600.000 y 984.000 filas para el prefijo anterior a τ=600; el resolvente incluye la retoma y el empalme de la portadora sólo corrige una vez la proyección de la fila 384.000. No se usaron observaciones posteriores a τ=600 para fijar el cálculo.

Se sumó la fase de `Z_R−K₂ Z_L` desde cada lanzamiento, restando las contribuciones de los dos vectores auxiliares del lector como en su definición registrada. Para resolver desde 600 se usó el resolvente radial FV abierto del operador de geometría exacta h=1/40, aplicado por separado a q y v y recombinado en cada signo de frecuencia. Si `z*=exp(iθ)`, la parte de retoma antes del corrimiento de reloj es `q₀/2 + (A−λ)⁻¹[−i sin(θ) q₀/dt² + v₀/dt]`. En la fase de este informe se extrae el coeficiente de `z*^(−n)` del polo, no el valor de una FFT.

Para el borde inferior, la solución exterior se acota con la armónica radial (S_j=Σ_{{k>j}}k^{{−2}}) multiplicada por dos exponenciales. En esa transformación el sesgo de los enlaces satisface (0≤l̃−r̃≤(4800/D_j)/(2j+3)), con (D_j=3j²+3j+1); la comparación verifica los signos de las dos supersoluciones/subsoluciones. Los restos geométricos de los pesos de proyección tienen signo, incluida la cancelación alternada. Para el superior, se alterna el signo en coordenadas simétricas y se comparan soluciones exponenciales con cotas de diagonal y enlace en el exterior; se comprueba la positividad de la brecha en la frontera. El funcional en cada extremo de Robin se encierra por redondeo dirigido en binary128. Entre extremos es fraccional lineal y el signo del último pivote no cambia, por lo que los extremos encajonan la respuesta del dominio abierto. Los pesos que viven más allá de la frontera se acotan por separado; no se usan cocientes de caja como condición exacta. Los 16 intervalos rectangulares de numerador y residuo se solaparon al cambiar la frontera de 480.000 a 320.000 celdas. Se verificaron los dos signos de D y la derivada no nula en los corchetes refinados. Un [oráculo independiente](CONTROL.json) comprobó el solucionador contra una LU densa y la suma de historia contra una suma directa a alta precisión.

Los intervalos son para el modelo discreto y las muestras verificadas, no una estimación de error físico de la evolución ni un certificado de todo el espectro puntual.

## Resultados por caso

La columna es el intervalo del **módulo del coeficiente del modo del lector**, con la normalización de su celda derecha. El [detalle](RESULTADO.json) conserva las cajas complejas de la historia, del aporte de retoma, del numerador y del residuo.

| Pulso | Polo | Campo | Signo de frecuencia | Intervalo del módulo | Dictamen |
| --- | --- | --- | ---: | ---: | --- |
{chr(10).join(rows)}

## Flujo firmado, términos de borde e interferencia

Cada modo del lector tiene un vector espacial real proporcional a (K₁,1). Su carga propia es exactamente cero. Para energía, (B_n=C_0γ(K_R²-K_L²)\operatorname{{Re}}(q_{{n+1}}^* q_n)/2) con γ=1 para Φ y 1/2 para χ. Se acumuló la diferencia de B por partes, con medias pesas en los extremos y sin cerrar ciclos a la fuerza. Para el cruce entre polos se incluye la polarización de B y la parte oblicua del flujo. Se emplearon sumas geométricas de la evolución analítica de los coeficientes, no una nueva evolución M2. La siguiente ventana sólo ilustra el tamaño finito: **no** es una cota de la contribución a tiempo infinito.

| Pulso, τ=900…1000 | Aporte | E | Q | M centrado | Borde de M |
| --- | --- | ---: | ---: | ---: | ---: |
{chr(10).join(signed)}

El [balance detallado](FLUJOS.json) incluye también los tres cortes reservados. La parte de onda que queda tras separar los polos no está contenida en esa tabla. Por ejemplo, en τ=900…1000 las **normas máximas de los polos** con el peso dt·(τ−c) son:

| Pulso | XΦ | VΦ | Xχ | Vχ |
| --- | ---: | ---: | ---: | ---: |
{chr(10).join(cx)}

Con esas normas se puede acotar en esa ventana la interferencia con una traza restante si se conocen sus X/V: la cota de momento es (2C_0Σγ(X_{{polo}}V_{{resto}}+X_{{resto}}V_{{polo}})). No se acreditó la traza restante; sus normas no se infieren de las integrales archivadas. A tiempo infinito no se aplica esa desigualdad al modo persistente. En el lector sin separar, un residuo no nulo viola la condición de Abel de la norma ponderada. En particular, un flujo propio sin media no elimina el término de borde ponderado. Para un balance después de separar hay que conservar esa contribución y tratar aparte su interferencia con la radiación.

## Continuo después de la separación y puerta de vacío

Se calculó el comportamiento a ambos bordes del operador físico. En el inferior la solución regular a λ=0 es constante en q y crece linealmente en la coordenada de norma FV; no es una línea ligada. En el superior, al alternar y restar λ de la banda, el potencial efectivo en unidades de 1600 tiene un término atractivo (-2/(3j²)). Sus exponentes de umbral son (1/2± i\sqrt{{5/3}}/2). Por tanto, dar por válida allí la misma envolvente de decaimiento del borde inferior sería injustificado: hay que distinguir la familia física que se acumula, el continuo y la ganancia del lector. El [control de ambos bordes](CONTINUO.json) conserva el cálculo de esos coeficientes y el balance de los bloques reservados. El cierre finito verifica la suma libre, forzada y cruzada, no la regularidad espectral necesaria; los bloques no se usaron para ajustar constantes.

La separación analítica resta, para cada línea aislada, el término `residuo/(1−z/z*)`. Usar sólo una amplitud decimal aproximada para esa resta no permitiría certificar una norma infinita. El primer término que **sigue sin cota para decidir** es la traza propagante ponderada después de retirar exactamente los polos del lector y el espectro puntual físico que llegue a la cara. El siguiente cálculo concreto es encerrar la densidad espectral y su seminorma de media derivada en frecuencia a ambos lados del corte del resolvente físico, con los datos de q/v de 600 y los funcionales de las dos caras, conservando la memoria causal. En el superior hay que controlar el resto de modos próximos a 6400, no sólo los dos aislados previamente. Para cerrar la parte física faltará aún un mayorante de la fuerza posterior de Φ y χ propagada a la cara y de sus cruces y atribución. Las proyecciones puntuales corregidas en cab6a71 no son ese mayorante.

Los límites restantes son **1,965128×10⁻⁸ E, 1,893499×10⁻⁸ Q y 1,994431×10⁻⁵ de centroide**. El techo combinado para el primer momento, si no hubiera más incertidumbre, es **6,74×10⁻⁶ E·τ**. Para convertir M en centroide se usa la energía de cada pulso: en cada rama `ΔC=(ΔM−(C−c)ΔE)/(E+ΔE)`; no se divide una diferencia de momentos por una energía común. La conclusión de la norma **no** certifica igualdad ni desacuerdo del par; no se abrió la lectura tardía en donantes.

Se usó un trabajador. Los ocho ZIP y la adquisición reconstruida permanecen locales. [Recibo de reproducción limpia](RECIBO.json).
"""
Path('INFORME.md').write_text(txt)
x={'base':'580ce3ae89f9906572ccadcf55ec4753d4b31e1b','trabajadores':1,'M2_pasos_nuevos':0,'control_320000_solapa_cada_residuo':True,
   'reproduccion_limpia_byte_a_byte':True,'celdas_principal':480000,'celdas_control':320000,'casos':allr,'casos_excluyen_cero':count,
   'mpmath':mp.__version__,'numpy':np.__version__,'python':platform.python_version(),'dictamen':'indeterminado',
   'adquisicion_zip_sha256':'21526e2575a81e47a3674238e4e5ed551d6d6578588319efed6da2fbe67dd679'}
files='INFORME.md metodo.md RESULTADO.json FLUJOS.json CONTINUO.json CONTROL.json R320000.json LIMPIA.sha256 calcular.py intervalo.c flujo.py continuo.py control.py reconstruir.py reproducir.sh entregar.py'.split()
x['sha256']={n:sha(n) for n in files}
Path('RECIBO.json').write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
