"""Contracción de la interferencia firmada con ventanas positivas en el reloj común."""
from salto import *
from math import factorial as fac,comb
from prueba import Bhalf
Y=I('1e-6');T=Y/2;G=I('.002');wm=I(448000);n0=900000
def bint(j):
    # B(1/2,j) para j entero.
    return I(4)**j*fac(j-1)*fac(j)/fac(2*j)
def abs_factor(j):
    # Cauchy aplicado a la integral absoluta del perfil x^(1/2).
    C0=(bint(j//2) if j%2==0 else Bhalf(0,j//2))/2
    return iv.sqrt(C0/(j-1))/Bhalf(1,j-1)
def moment(j,l):return iv.pi/2*fac(j-2)*l**(1-j)
def leak(j,y,z):
    # Fuera del núcleo, continuación del monomio y copias periódicas.
    return I(fac(j))*(G*(y**(-j-1)+4)+z*y**(I('.5')-j)/(j-I('.5')))
def sum_power(j,l):
    assert j>=0
    return I('1.0001')*fac(j)/l**(j+1)
def dtest(row,q,l):
    Zc,err,A,y,shift,_=row
    lead=fac(q)*Bhalf(1,q-1)*l**(I('.5')-q)
    main=lead*(abs(Zc)-abs_factor(q)*err)
    value=main-leak(q,y,abs(Zc))-G*n0**(q+1)
    major=I('1.0001')*iv.sqrt(iv.pi)*fac(2*q-2)/(4**(q-1)*fac(q-1))*l**(I('.5')-q)
    K=value/major
    gt(K,'.50')
    return dict(K_min=down(K),cociente_frente_a_0p000097=down(K/I('.000097')))
def costs(row,j,l):
    Zc,err,A,y,shift,_=row
    v=abs(A);main=moment(j,l)
    t0=I(2)*iv.sqrt(T)
    # Las dos verticales donde hay saltos de segunda derivada y el fondo del contorno.
    cost=I(1000)*Y**I('-2.5')*G*sum_power(j-3,l)/main
    ext=t0*I('1.001')*leak(j,y,abs(Zc))/main
    dis=I('1.001')*abs_factor(j)*err
    # El escalar del término principal es común a original y adelantada.
    rem=I('4.04')*iv.sqrt(delta/l)/bint(j-1)+3*a+(I(120)+2/T)*l/(2*(j-2))
    clock=I('1.001')*(shift+1)*l/(2*(j-2))
    return dict(ext=v*ext,contorno=v*cost,radio_d=v*dis,correccion_perfil=abs(A*conj(Zc))*rem,
                reloj=abs(A*conj(Zc))*clock)
def primitive(row,q,l,norm):
    Zc,err,A,y,shift,_=row
    # h sum (g_n-g_(n+1)) H_n. Ambos extremos incluidos, los pesos son variables.
    def term(j):
        if j<q-2:
            return I('4.01')*abs(A)*iv.sqrt(Y)*G*sum_power(j,l)
        # En el arco de masa |W_r| <= 5e-6/sqrt(y).
        arc=I(fac(j))*iv.pi/iv.sqrt(2)*(I(j+1)/2)**I('-.25')*I('5e-6')*bint(j)*l**(-j)
        ext=I(fac(j))*2*iv.sqrt(T)*G*(y**(-j-1)+4)
        wall=I(1000)*Y**I('-2.5')*G*sum_power(j-3,l)
        return 2*abs(A)*(I('1.001')*(arc+ext)+wall)
    terms=[]
    for j in range(q+2):
        v=(l if j==q+1 else q+1+wm*l if j==q else I(comb(q+1,j))+wm*comb(q,j))
        terms.append(v*term(j))
    return C*gamma*h*abs(1-k)*norm*sum(terms)
def single(row,q,l):
    Zc,err,A,y,shift,_=row
    norm=iv.exp(q)*(l/q)**q
    # El reloj es el de lanzamiento de la portadora, 0 en las dos ramas.
    factor=2*C*gamma*h*h*norm*2*w0*moment(q+1,l)
    P=conj(Zc)*A
    raw=-factor*P.real
    losses=costs(row,q+1,l)
    c0=costs(row,q,l)
    weight=wm*l/(q-1)*(abs(P)+sum(c0.values()))
    # En cualquier prefijo omitido se acota la suma absoluta con la masa L1 global.
    early=norm*(I(n0+2)**(q+4))*I('1e18')
    lt(early,'1e-100')
    # |1-s+s exp(-i theta_0)|^2 en [0.9975,1], común a las dos ramas.
    part=raw*I(['.9975',1])
    er=factor*(sum(losses.values())+weight)+early
    value=part+disk(er)
    gt(value,'1.307324e-5')
    e0=factor*(sum(v for name,v in losses.items() if name!='correccion_perfil')+weight)+early
    return dict(solo_producto=box(value),principal_sin_restos=box(raw),perdidas={k0:bound(factor*x) for k0,x in losses.items()},
       peso_y_prefijo=bound(factor*weight+early),factor=box(factor),complejo=cbox(P)),value,e0,P,factor
def diff(left,right,bt):
    # El perfil A posee la misma forma angular para ambos pulsos salvo su coeficiente.
    u0,s0,e0,p0,f0=left
    u1,s1,e1,p1,f1=right
    return I('1.001')*f1*abs(p1-p0)+e0+e1+bt
def run(M,P,q,l):
    z=read(dest/f'ESTATICO_{M}.json')
    norm=iv.exp(q)*(l/q)**q
    res={'M':M,'p_max':box(P),'orden':q,'lambda':box(l),'maximo_peso_cerca_de_tau':box(h*q/l),'versiones':{}}
    for version in ('constante','tres_muestras'):
        tab={};cross=[];bt=I(0)
        for pulse in ('original','adelantada'):
            row=prueba_d(z,pulse,P,version)
            sd=dtest(row,q,l)
            sx=single(row,q,l);cross.append(sx)
            dat=tab[pulse]=dict(salto=row[-1],control_K=sd,interferencia=sx[0])
            print(M,version,pulse,q,sd['K_min'],sx[0]['solo_producto'])
            if version=='constante':
                bnd=primitive(row,q,l,norm);bt+=bnd
                val=sx[1]+disk(bnd);gt(val,'1.307324e-5')
                dat.update(primitiva_completa_max=bound(bnd),cruce_completo_con_ambos_bordes=box(val),
                    algun_prefijo_nativo_o_integrado_al_menos=down(val/2))
        diffval=diff(cross[0],cross[1],bt)
        print('dif',bound(diffval),'bordes',bound(bt))
        res['versiones'][version]=dict(pulsos=tab,contraste_de_esta_ventana_max=bound(diffval))
    return res
if __name__=='__main__':
    res=[]
    for M in (2200000,2600000):
        for p,q,l in [('4e-9',32,'2e-21'),('4e-9',46,'1e-20')]:
            res.append(run(M,I(p),q,I(l)))
    save(dest/'VENTANAS.json',res)
