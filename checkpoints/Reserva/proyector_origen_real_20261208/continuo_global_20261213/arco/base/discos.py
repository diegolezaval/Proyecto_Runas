"""Cobertura de los paneles y presupuesto de la interpolación con valores nodales exactos."""
from cotas import *
from math import ceil
def parametros():
    # Prolongación de la razón de salida y propagación finita.
    b=I('4.04')/6; b1=I('.72')
    m=(b+b1/64)/(I('1.74')*3)
    d=(b+2*b1/64)/(I('1.74')*9)
    slope=I('1.14')*(1+d/((1-2*m)*I('.1')))
    small(m,'.132');small(slope,2)
    # El primer bloque llega solo hasta max(64,ceil(3/s)).
    sup=iv.sqrt(2)*iv.exp(iv.acos(I(13)/14)) if hasattr(iv,'acos') else iv.sqrt(2)*iv.exp(iv.atan2(iv.sqrt(1-(I(13)/14)**2),I(13)/14))
    small(sup,'2.07')
    a=I('2.005')
    f0=(I(20)/9*iv.exp(a)+I(16)/15*iv.exp(a/2))*I('.75')
    small(f0,15)
    mid=I(4)/3*f0**2+sum((1+I(1)/(12*(I(j)+I('.5'))**2))*iv.exp(2*a/j) for j in range(1,65))
    small(mid,550)
    low=I(48)+I('1.04')*(iv.exp(I('2.172'))+iv.exp(I('1.086'))+62*iv.exp(I('.724')))
    small(low,5*65)
    small(sup**2*(65+iv.pi**2/24),5*65)
    r=I('.00055');v=I('.018')
    rms=max(hi((3*v+2*r)*5),hi(r*550))
    norm=I('2.04')*I(rms)+I('1.001')*2*v/(1-m)**2
    small(norm,'.7')
    # Para j>J* se usa la fórmula de Green con condición de Dirichlet en J*.
    sg=I(15)**2/(1-norm)
    ratio=1/(1-2*m)
    growth=iv.exp(2*(3*v+2*r))
    extra=(1+ratio*growth)/(2*I('.98')*(1-m)**2)
    small(sg*ratio**2*growth+extra,2000)
    small(ratio*iv.exp(r)/(1-I('1.001')*v),2)
    # Volterra finita del lector en radio 0.0015.
    coeff=I('.669')/2240**2
    loss=iv.exp(I('.0015')*320)
    scale=iv.exp(coeff*160*161/2*loss)
    dev=I('1.004')*160*coeff*loss*scale/(2-scale)
    y0=dev+I('.000417')*I('1.002')
    small(y0,'.0005')
    deriv=I('1.002')+y0/(I('.0015')-r)
    small(2*I('1.003')*deriv,'3.2')
    small(1/(1/I('.505')-I('3.2')*v),'.53')
    # Dispersión e inversa local.
    var=I('2.04')*v
    rel=var+(1+var)*var*6400/(4000000-16400)
    w=rel/(1+iv.sqrt(1-rel))
    dif=(I('1.001')*v+w)/(1-w)
    small(dif,'.05');small(I('.04')*I('1.003')*I('1.05'),'.043')
    # Los campos, la proyección y la historia admiten el mismo contorno.
    q=I(10)*2000*10*2
    maximo=I('1.1')*3*2*(130000*2*q+I('1e5'))*I('.53')/iv.pi
    small(maximo,'1e15')
    peak=I('1e15')*iv.exp(I(154000)*r)/I('9.99e-5')**2
    small(peak,'1e60')
    return {name:snap(x) for name,x in dict(contraccion_laplace=m,derivada_razon=slope,
      pico_F_alto=sup,masa_media=mid,contraccion_Green=norm,desviacion_collar=y0,
      cambio_relativo_theta_prima=dif,pico_global=peak).items()}
def error(Mx,rho,d):
    # Resto Chebyshev y su derivada en la variable normalizada [-1,1].
    t=I(1)/rho
    u=4*Mx*t**(d+1)/(1-t)
    u1=u*((d+1)**2+2*(d+1)*t/(1-t)+t*(1+t)/(1-t)**2)
    return u,u1
def layout():
    # En cada semieje, coordenada t=p o pi-p. Dividir exactamente en las uniones.
    points=['.0001','.019988','.020012','.032']
    intervals=[]
    lower=I('1e-4')
    for index,(a,b) in enumerate(zip(points,points[1:])):
        a,b=I(a),I(b)
        n=1 if index==1 else int(mp.ceil(hi(iv.ln(b/a)/iv.ln(I('1.0134')))))
        ratio=iv.exp(iv.ln(b/a)/n)
        big(ratio,1)
        # H es la semianchura del panel. R=min(0.018 sin centro,0.00055).
        # En el último intervalo, probar el caso del techo y la razón trigonométrica.
        small(ratio-1,'.01341')
        small((ratio-1)/(2*I('.9998')*I('.018')),'.38')
        small((ratio-1)*b/(I(2)*I('.00055')),'.395')
        big((ratio-1)*a/2,'6e-7')
        intervals.append(dict(inicio=box(a),fin=box(b),n=n,regla='geométrica',razon=box(ratio)))
    n=int(mp.ceil(hi((iv.pi-I('.064'))/I('.00041'))))
    width=(iv.pi-I('.064'))/n
    small(width/(I(2)*I('.00055')),'.38')
    big(width,'.0004')
    # La elipse de parámetro 4 cabe en la imagen invertible, también en theta.
    small(I('.395')*(I('1.05')*I('2.125')+I('.05')),'.95')
    # Discos independientes para dos uniones.
    x=I('.02');w=I('.000012')
    r=I('.018')*iv.sin(x)
    small(w*(I('1.05')*(48+I(1)/48)/2+I('.05')),lo(I('.95')*r))
    tot=n+2*sum(t['n'] for t in intervals)
    return dict(extremos_por_lado=intervals,n_centro=n,ancho_centro=box(width),
        radio_union=box(r),total=tot,grado_general=252,nodos_generales_sin_repetir=tot*252+1)
def interior():
    u,u1=error(I('1e60'),4,252)
    # La longitud angular mínima se obtiene con sin(p)>=9.99e-5 y omega<130.
    low=I('.95')*I('6e-7')*I('1.6')*I('9.99e-5')/130
    big(low,'6e-13')
    # R y L, y las sumas y diferencias interpoladas. La derivada de la velocidad añade 1000.
    x=u1/low
    small(u,'1e-90');small(x,'1e-71')
    # Cota L² global muy holgada para los factores del producto.
    A=I('1e30')
    # dos orientaciones de cada diferencia de productos, cuatro casos y velocidades nativas
    mixed=I('1e11')*A*(x+u)
    small(mixed,'1e-32')
    uv,dv=error(I('1e60'),48,64)
    return dict(altura_max=snap(u),derivada_angular_max=snap(x),
        techo_E_Q_M_solo_interpolacion_ideal=snap(mixed),
        altura_max_union=snap(uv),derivada_variable_union=snap(dv),
        incluye_incertidumbre_de_nodos=False)
def main():
    val=dict(desarrollo=parametros(),malla=layout(),restos=interior(),
        alcance='Interpolación del salto físico en 1e-4 <= p <= pi-1e-4 con nodos exactos. No incluye errores de evaluación nodal.',
        arcos_terminales_incluidos=False,descuento=0)
    print(val);save(Path(sys.argv[1])/'DISCOS.json',val)
if __name__=='__main__':main()
