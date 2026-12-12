"""Control del autoaporte residual libre de chi. Ver demostración en CONTORNO.md."""
from cola import *
N0=I('1e20')
Psmall=I('1.9e-8')
Pjoin=I('5e-7')
Ktop=I('9e-7')
def exterior():
    # Transformada de Laplace del residuo de la columna de Jost para J >= 10/s.
    # s=sin p, |p'-p|<=s/8.
    b0=I('4.04')/6; b1=I('.72')
    mass=(b0+b1/10)/(I('1.74')*10)
    step=(b0+2*b1/10)/(I('1.74')*100)
    lt(mass,'.044')
    err=I('1.14')*step/(1-2*mass)
    lt(err,'.0061')
    slope=I('1.14')+err/I('.124')
    lt(slope,'1.3')
    # Transferencia superior en la base simétrica.
    beta0=iv.atan2(iv.sqrt(1-(I(13)/14)**2),I(13)/14)
    peak=iv.sqrt(2)*iv.exp(beta0);lt(peak,'2.1')
    # La misma suma de mu F² vale para el resto del espectro con las cotas de Volterra.
    lt((I(28)**2*4/3+I(8)**2*10*I('1.1'))/64000+I('1.25')**2*I('1.01'),'5')
    lt(1/(1-mass)**2,'1.10')
    # Variación resolvente con radio mínimo(6.5e-8, 0.0007 s).
    contraction=I('2.01')*5*I('.0071')+I('1.31')*I('.0007')*I('1.10')
    lt(contraction,'.073')
    lt(1/(1-contraction),'1.08')
    lt(I('1.08')*peak**2,'5')
    # Masa de los observadores sin F. El 1.2 reserva la prolongación de la cola geométrica.
    ob=read(ev/'FUENTES_LEJANAS.json')['observadores'][0]
    lt(I('.1054')+I('1.001')*I('1.2')*(I(ob['corto'])+I(ob['largo'])),'.401')
    # Transferencia en los dos brazos del lector.
    mu=I('.669')/2240**2
    q=iv.exp(mu*160*161*I('1.04')/2)
    rr=160*mu*q*I('1.05')/(2-q)
    lt(rr,'.000024')
    lt((I('1.000417')-1)*I('1.001')+I('1.001')*rr,'.0005')
    lt(I('1.001')+I('.0005')/I('.000099'),'7')
    lt(1/(1/I('.505')-15*I('.0007')),'.52')
    return dict(operador_Laplace=bound(mass),derivada_cociente=bound(slope),columna_alta=bound(peak),
      contraccion_Green=bound(contraction),desviacion_lector_antes_de_geometria=bound(rr))
def umbral(z):
    u=Pjoin
    # J=ceil(.05/u), p=u-i v, 0<=v<=u. Cocientes normalizados por u y u².
    m=(3*u*u/6+20*u)/(I('1.999')*I('.05')*u)
    step=(3*u*u/6+40*u)/(I('1.999')*I('.05')**2*u)
    lt(m,202);lt(step,8020)
    eta=I('1.415')+I('1.00001')*step*u/(1-2*m*u);lt(eta,'1.421')
    xu=I('.050001')
    c0=(xu*eta+100*u*u)/(1-xu*eta)+20*u
    c1=I('2.001')*xu*xu*(1+1/(1-xu*eta))
    Q=(1+c0)/(1-c1)
    E=(c0+c1*Q)/I('.05')
    lt(Q,'1.1');lt(E,'1.93')
    # Variaciones desde la estática, con las dos proyecciones, divididas por u.
    U=Psmall
    left=E; W=abs(1-b)*E+I('2.001')*U*Q
    for idx,(row,stats) in enumerate(zip(z['modos'],z['pesos'])):
        rho,n,cL,cR,l0,r0,L,R=map(I,row)
        cl=cL*l0/(I('2240.5')*n);cr=cR*r0/(I('2479.5')*n)
        J=z['M']
        # El observador debe caber en el dominio si u <= U.
        lt(I(J)*U,'.05000001')
        mass=abs(cr*rho-cl*rho**4721)*abs(rho)**(J-2479)/(1-abs(rho))*(I(J)+I('1.5')+abs(rho)/(1-abs(rho)))
        lt(mass,'4e-11' if idx==0 else '2.7e-5')
        d=I('1e-10')*E+30*I('2.001')*U*Q+mass*(20*(4*Q+1)+E)
        left+=abs(L)*d;W+=abs(R-b*L)*d
    lt(W,'.00082');lt(left,2)
    # Datos de chi en las dos ramas.
    for pulse in ('original','adelantada'):
        for j,lim in [(2,'.009'),(5,'.73')]:
            S,mx,ab=map(I,z['datos'][pulse][j][:3]);lt(abs(S),lim);lt(mx,lim)
            lt(ab,'.01' if j==2 else '.74')
        ss=prueba_d(z,pulse,I('1e-8'),'tres_muestras')[-1]
        lt(abs(cx(ss['N']))+I(ss['radio_N']),'.000071')
        lt(abs(cx(ss['L']))+I(ss['radio_L']),'.18')
    data=I(1000)*(I('.73')+I('100.01')*I('.009'))
    # Cambio temporal: fase del reloj, prefijo, velocidad y denominador regular del modo 3.
    tmp=I('1e6')*I('.0161')*U*I('.4')+I('1e-5')
    lt(tmp,'.0002')
    leftmax=I('.18')+(left*data+tmp)*U
    change=W*data+tmp+I('1.416')*I('1.001')*leftmax
    lt(change,'1.7')
    # Cota en el polo respecto al valor exacto a p=0.
    e0=I('2.4')*(I('.74')+100*I('.01'))*1000*abs(1-b)+I('1.001')*I('.18')+I('.003')
    lt(e0,'2')
    # D/(rho-rho*) y H. Verificación con los mismos discos de los jets.
    R0=I('.001');dd,d1,k1,k2,m1,m2,md=rk(r,R0)
    t=I('1.42')*Pjoin/R0
    Dlo=abs(d1)-md*t/(R0*(1-t));gt(Dlo,'1.99')
    lt(abs(B2[1])+m2/R0*(1/(1-I('3e-5'))**2-1),'1.001')
    # Para la derivada del inverso del cociente se usa Taylor hasta orden dos.
    ts=I('3e-5')
    lt((abs(D[2])+md/R0**2*(1/(1-ts)**2-1))/(Dlo**2),'1')
    H,Hp,Fp,dh,eh,df,ef,ed,db=reader(I('3e-8'),'tres_muestras')
    lt(abs(H)+dh,'.51');lt(abs(Hp)+eh,'3')
    # |rho-r|/(a+u) >= .44 a lo largo de p=u-iu.
    lt((I('.44')+2*U)*iv.sqrt(I(5)),1)
    # Se usan 3.5 (u+a) para N-N_* y 2.5 u para N-N(1).
    rx=(I('3.5')/(I('.44')*Dlo)+I('.001'))/iv.pi
    dx=(I('2.5')*I('.51')+3*I('1.416')*I('.000071'))/iv.pi+I('.001')
    lt(rx,'1.28');lt(dx,'.41')
    # Dos arcos, jacobiano y exponente cuadráticos sobre la diagonal.
    Rn=2*rx*I('.0321')/(2*I('.01599'))
    Dn=2*dx*I('.0321')*iv.sqrt(iv.pi)/(4*I('.01599')**I('1.5'))
    lt(Rn,'2.6');lt(Dn,6)
    return dict(Q_relativo=bound(Q),variacion_q_por_u=bound(E),variacion_numerador_por_u=bound(change),
        variacion_al_polo_por_a=bound(e0),coef_r=bound(Rn),coef_d=bound(Dn))
def vertical():
    # Reutilizar la potencia 10 y sus diez correcciones en el entorno del extremo superior.
    ss=I('8.99e-7')
    corr=I(0);sup=I(0)
    terms=[]
    for pulse in ('original/chi','adelantada/chi'):
        row=src[pulse]
        pref=I(0)
        for table in row['prefijo'][:2]:
            b0=I(table[-1][0])
            for S,E in table[-2::-1]:b0=(I(E)+b0)/I('.12')
            pref+=I('1.01')*b0
        vals=[]
        for what in ('q','v'):
            arr=row[what]
            corr=sum(sum(map(I,e['obs'])) for e in arr[:10])/6399
            source=I(arr[10]['S'][0])
            vals.append(I('1.001')*(I('.401')*5/ss/1600*source+corr))
        q3,v3=map(I,row['modo'])
        third=I('.0201')*(q3/2+1000*(130*q3+v3)/I('7e-7'))
        initial=sum(map(I,row['q'][0]['obs']))/2
        num=I('1.01')*(pref+I('2.01')*1000*(130*vals[0]+vals[1])+third+initial)
        lt(num,'4e-8')
        terms.append(bound(num))
    # Los controles de 1/D valen para los k reales terminales. La variación se añade.
    lt(1/(1/I('34710')-15*I('.0007')*I('1e-6')),'36000')
    rx=I('36000')*I('4e-8')/iv.pi
    dx=rx*I('1.1e-6')
    lt(rx,'.00046');lt(dx,'5.1e-10')
    # Radio 1e-10 en p alrededor de la vertical, derivación de Cauchy.
    dVert=2*dx/I('1e-10')*(1/I('1.07e-8'))/iv.sqrt(N0)
    lt(dVert,'.2')
    # Cota de los extremos de B en la base q y v. Anchura angular > 10^-11.
    lt(I('.52')*I('4e-8')/(I('2.49e-5')*iv.pi),'.001')
    lt(8*I('.001')*1000*2/(I('1e-11')**2*N0**I('1.5')),'1e-6')
    # Resto de los contornos y la vertical de unión.
    lt(N0**I('1.5')*I('1e21')*iv.exp(-I(140)),'1e-8')
    return dict(numeradores=terms,cara_vertical=bound(rx),d_vertical=bound(dx),coef_d_borde=bound(dVert))
def upper():
    terminal=read(B/'extremo_weyl_20261208/TERMINAL.json')
    ctr=read(ev/'BANDA_COTAS.json')['controles_terminal']
    lt(I(ctr['sup_inv_D']),34710);gt(I(terminal['x_igual_a_uno_hasta']),'5.5e-15')
    # Reservas para la línea 3. Q y V de la proyección son valores absolutos.
    for p in ('original','adelantada'):
        for sig in ('1','-1'):
            row=terminal['pulsos'][p]['chi'][sig]
            for f in ('X_amplitud_sup','X_D_sup'):lt(I(row[f]),'3e-9')
            for f in ('d_sobre_raiz_x','D_d_sobre_raiz_x'):lt(I(row[f]),'2e-7')
        q,v=map(I,src[p+'/chi']['modo'])
        h3=q/2+1000*(130*q+v)/I('7e-7')
        lt(h3,'2e-10')
        lt(13*I('1.04')*I('.01')*h3,'1e-9')
    # Bloques temporales para la derivada del extremo, ver CONTORNO.
    # Se dejan 1e-7 para X, 1e-4 para d/raiz(x) y sus respectivas derivadas escaladas.
    return dict(cota_x_Xprima='1e-7',cota_raiz_x_dprima='1e-4')
def late(q,L):
    # Para n>=N0, en cada cara residual: |r| y |l| <= B(n)/n, |delta r|<=130 B(n)/n.
    # Se absorben las dos hojas, cambio de reloj y factores fraccionarios.
    # Densidad en la parte terminal de d: el resto tras IBP se suma por bloques en L2.
    # 5+1e-5 log(n/N0) permite el crecimiento de la integral de 1/x en el término terminal.
    eps=I('1e-5')
    # Principal: sum W(n)n^(-3/2) <= 2.001 sqrt(L/(q-1)).
    # La integral decreciente arranca en el umbral aleatorio de la rampa. Para la
    # corrección por el primer punto se usa E[X^-3/2] <= (E[X^-2])^(3/4).
    pw=2*iv.sqrt(L/(q-1))+(L**2/((q-1)*(q-2)))**I('.75')
    # Usar la cota puntual completa desde N0 para el logaritmo residual.
    logtail=I(6)/iv.sqrt(N0)
    # Cota del resto vertical en bloques de M a 2M-1.
    terminal=I(0)
    for j in range(240):
        M=N0*2**j
        d=2*I('1e-4')*(2+iv.sqrt(2*iv.pi*iv.ln(M*I('6e-15'))))
        terminal+=d*(5+eps*(j+1))/iv.sqrt(M)
    terminal+=I('1e-38')
    prod=2*C*gamma*h*h*130*(I(8)*(5*pw+eps*logtail)+terminal)
    # P es menor de 1500 B(n)^2/n^2. Retener los dos extremos y las diferencias de peso.
    prim=C*gamma*h*I('1e6')/N0
    prior=I('1e4')*N0**2*(L*N0)**q/fac(q)
    total=prod+prim+prior
    lt(total,'7e-7')
    return dict(ponderado_d_velocidad=bound(prod),primitiva=bound(prim),primer_tramo=bound(prior),
       suma_max=bound(total))
def main():
    out={'exterior':exterior(),'vertical':vertical(),'terminal':upper(),
         'masa':{str(M):umbral(read(dest/f'ESTATICO_{M}.json')) for M in (2200000,2600000)}}
    out['resultados']=[]
    for q,L in [(32,I('2e-21')),(46,I('1e-20'))]:
        ans=late(q,L)
        out['resultados'].append(dict(q=q,Lambda=box(L),por_pulso=ans))
        print(q,ans)
    save(dest/'RESTO.json',out)
if __name__=='__main__':main()
