"""Cotas del continuo complementario de Phi en la misma rampa infinita."""
from resto import *
def common(M):
    z=read(dest/f'ESTATICO_{M}.json')
    ss=I('6.99e-7')
    term=read(B/'extremo_weyl_20261208/TERMINAL.json')
    masa=read(dest/f'MASA_{M}.json')
    u=I('1.6e-9')
    phase=I('1.61')*u*I('1e6')
    # J = ceil(.005/u) y p=u-iu. G0 y G1 en la misma convención del informe.
    m=(3*u*u/6+200*u)/(I('1.999')*I('.005')*u)
    step=(3*u*u/6+400*u)/(I('1.999')*I('.005')**2*u)
    eta=I('1.415')+I('1.00001')*step*u/(1-2*m*u)
    lt(eta,'1.43')
    xu=I('.005001')
    c0=(xu*eta+10000*u*u)/(1-xu*eta)+200*u
    c1=I('2.001')*xu**2*(1+1/(1-xu*eta))
    Q=(I('.14')+c0*I('.001'))/(1-c1)
    E=(c0*I('.001')+c1*Q)/I('.005')
    left=E;W=abs(1-b)*E+I('2.001')*u*Q
    for i,row in enumerate(z['modos']):
        L,R=map(I,row[-2:])
        m=I('4e-11') if i==0 else I('2.7e-5')
        d=I('1e-10')*E+30*I('2.001')*u*Q+m*(200*(4*Q+I('.14'))+E)
        left+=abs(L)*d;W+=abs(R-b*L)*d
    top=[]
    for p in ('original','adelantada'):
        key=p+'/Phi'
        row=src[key]
        global_check(B,key)
        for i in (0,1,3,4):
            s,mx,ab=map(I,z['datos'][p][i][:3])
            lt(abs(s),'.001');lt(mx,'.14')
            lt(abs(I(z['datos'][p][i][4])),'4e-7')
        lt(sum(abs(cx(z['historia'][p][j])) for j in (0,1)),'.0013')
        # N0 en el umbral y variación del prefijo en la combinación de caras.
        nr=masa['filas'][key]
        a0=sum(abs(cx(nr[sign]['N0']))+I(nr[sign]['radio_N']) for sign in ('1','-1'))
        lt(a0,'2.6e-7')
        A,Bh,dh=row['prefijo']
        lt(I(dh[0][0])+abs(b-I(4799)/4801)*I(A[0][0]),'.51')
        lt(I(A[0][0]),7)
        # Lector superior, incluida la prolongación bajo el segmento del borde.
        pre=I(0)
        for tb in (A,Bh):
            sh=I(tb[-1][0])
            for _,ep in tb[-2::-1]:sh=(I(ep)+sh)/I('.079')
            pre+=sh
        vals=[]
        for what in ('q','v'):
            a1=row[what];corr=sum(sum(map(I,e['obs'])) for e in a1[:10])/6399
            vals.append(I('1.001')*(I('.401')*5/ss/1600*I(a1[10]['S'][0])+corr))
        q3,v3=map(I,row['modo'])
        h3=q3/2+1000*(81*q3+v3)/I('7e-7')
        lt(h3,'2e-6')
        num=I('1.05')*(pre+I('2.01')*1000*(81*vals[0]+vals[1])+sum(map(I,row['q'][0]['obs']))/2+I('.0201')*h3)
        lt(num,'.00032');top.append(bound(num))
        for s in ['1','-1']:
            t=term['pulsos'][p]['Phi'][s]
            lt(I(t['X_amplitud_sup']),'4e-6');lt(I(t['X_D_sup']),'2e-5')
            lt(I(t['d_sobre_raiz_x']),'.001');lt(I(t['D_d_sobre_raiz_x']),'.002')
    # La combinación de cuatro columnas reales cubre ambas componentes complejas.
    dN=I(4010)*W+I('1.418')*I('.0035')+phase*I('.53')+I('.0001')
    lt(I('.0013')+4010*(I('4e-7')+left*u)+phase*u*7+I('.0001'),'.0035')
    lt(dN,'.025')
    lt(I('2.6e-7')+2*dN*u,'2.61e-7')
    K=I('2.61e-7')/(I('.44')*I('1.99')*iv.pi)
    Mhalf=K*I('3.21')*iv.sqrt(iv.pi)/(2*iv.sqrt(I('1.59')))
    Mone=K*I('3.21')/(2*I('1.59'))
    lt(Mhalf,'2.2e-7');lt(Mone,'2.2e-7')
    # H constante en T: (K1-kappa)/D.
    Dhalf=2*(I('.51')*dN+3*I('1.42')*I('3e-7'))/iv.pi*I('3.21')*iv.sqrt(iv.pi)/(4*I('1.59')**I('1.5'))
    lt(Dhalf,'.006')
    rr=I('.00032')*36000/iv.pi
    lt(rr,4);lt(rr*I('7.5e-7'),'3e-6')
    lt(2*rr/(I('8e-11')*I('1.35e-8')),'8e18')
    lt(2*I('3e-6')/(I('8e-11')*I('1.35e-8')),'6e12')
    # Las cuatro uniones C1 de la ventana de B, incluidos ambos signos.
    # En k >= 2.5e-5 se aplica el control complejo en el propio k.
    lt(I('.52')*I('.00032')/(I('2.49e-5')*iv.pi),3)
    lt(8*I(3)*1000*2/(I('1e-11')**2*N0),'1e8')
    return dict(N_sobre_u=bound(dN),R_sobre_inversa_raiz_n=bound(Mhalf),R_sobre_inversa_a_n=bound(Mone),
                d_sobre_n_menos_3_medios=bound(Dhalf),numeradores_vertical=top)
def phi_window(q,L):
    # Lado de masa. La suma 1/n se corta a ceil(a^-2), después se usa 1/(a n).
    A=I('2.3e-7');D0=I('.0065');w=I('1.01')
    logpart=iv.ln(1/(N0*a*a))+I('2.01')
    low=2*C*h*h*w*A*D0*logpart
    # Primitiva para kappa inferior: |U| <= .001*envolvente de R.
    lt(abs(1-k)+D0/(A*N0),'.001')
    lowprim=C*h*I('.001')*A*A*(4+logpart)
    # Extremo superior. Vertical acotada tras una integración por partes.
    # Los logaritmos se aíslan en un factor pequeño para cualquiera de los dos signos.
    B0=I('.09');eps=I('.001')
    # |R| <= (B0+eps log(n/N0))/n. Uso separado de la vertical de d.
    lt(I('8e18')/N0+2*(I('4e-5')+I('5e-5')*iv.ln(N0*I('6e-15'))),'.09')
    d0=I('6.2e12')
    s2=L/(q-1)+L**2/((q-1)*(q-2))
    # log(n/N0)/n² <= (n/N0)^(.25)*1.5/n²
    s2log=I('1.5')/N0**I('.25')*(I(4)/3*(L/(q-1))**I('.75')+(L**2/((q-1)*(q-2)))**I('.875'))
    tv=d0*(B0*s2+eps*s2log)
    tail=I(0)
    for j in range(240):
        m=N0*2**j
        d=2*I('.01')*(2+iv.sqrt(2*iv.pi*iv.ln(m*I('6e-15'))))
        tail+=d*(B0+eps*(j+1))/iv.sqrt(m)
    tail+=I('1e-37')
    up=2*C*h*h*81*(tv+tail)
    upprim=C*h*I(100)/N0
    # Un arco alto y otro bajo tienen diferencia angular real > .07.
    # La suma del peso lineal con la rampa usa dos diferencias discretas.
    mixed=C*h*h*I('1e8')*I('1e-12')*I('1e-13')*1000
    # Para el prefijo del complemento completo usar |U|_1,|V|_1 <=100.
    prior=I('1e5')*N0**2*(L*N0)**q/fac(q)
    total=low+lowprim+up+upprim+mixed+prior
    lt(total,'9e-7')
    return dict(masa=bound(low),primitiva_masa=bound(lowprim),superior=bound(up),primitiva_superior=bound(upprim),
        cruces=bound(mixed),prefijo=bound(prior),maximo_M_por_pulso=bound(total))
if __name__=='__main__':
    z={str(M):common(M) for M in (2200000,2600000)}
    z['pruebas']=[phi_window(q,L) for q,L in [(32,I('2e-21')),(46,I('1e-20'))]]
    print(z);save(dest/'PHI.json',z)
