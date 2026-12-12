"""Salto complejo de d en masa a partir de los insumos auditados en db593dbc."""
import sys,os,json,hashlib
from pathlib import Path
repo=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]).resolve()
sub=Path("checkpoints/Reserva/proyector_origen_real_20261208")
audit=repo/sub/'complemento_flujo_20261212'
here_local=Path(__file__).resolve().parent
assert __debug__
for path,digest in json.loads((here_local/'ENTRADAS.json').read_text()).items():
    assert hashlib.sha256((repo/path).read_bytes()).hexdigest()==digest,path
sys.path.insert(0,str(audit/'adjunto'))
from masa import *
from prueba import global_check
mp.mp.dps=150;iv.dps=115
B=repo/sub
ev=B/'balance_B_corregido_20261212/evidencia'
rec=read(B/'residuos_abiertos_20261208/RESULTADO.json')['intervalos']['inferior']
src=read(ev/'FUENTES_LEJANAS.json')['datos']
h=I('.001');w0=100*iv.sqrt(1-I('.0025'));theta0=2*iv.atan2(I('.05'),iv.sqrt(1-I('.0025')))
beta=I('.8')/w0
r=I(rec['rho'])+disk(I('1e-64'));a=1-r
delta=beta*a*a
C=4*iv.pi*60**2*40;gamma=I('.5')
junit=Z(0,1)
def lt(x,lim):
    assert hi(x)<mp.mpf(str(lim)),(str(x),lim)
def gt(x,lim):
    assert lo(x)>mp.mpf(str(lim)),(str(x),lim)
def conj(z):return Z(z.real,-z.imag)
def jets():
    # Coeficientes de Taylor, sin factorial, de los pivotes en la raíz real.
    def inv(p):
        x,y,z=p
        return 1/x,-y/x**2,y*y/x**3-z/x**2
    step=I('.025')
    x=[(I('2240.5')+j)*step for j in range(241)]
    L=[(t-step/2)**2/(step**2*(t*t+step**2/12)) for t in x]
    U=[(t+step/2)**2/(step**2*(t*t+step**2/12)) for t in x]
    s=(1600*(r-1)**2/r,1600*(1-1/r**2),1600/r**3)
    def calc(ids,L,U,ratio):
        i=ids[0];p=s[0]+L[i]+U[i]-ratio*L[i]*r,s[1]-ratio*L[i],s[2]
        for j in ids[1:]:
            gt(p[0],0)
            u=inv(p);p=tuple(s[t]+(L[j]+U[j] if t==0 else 0)-L[j]*U[i]*u[t] for t in range(3));i=j
        gt(p[0],0)
        return tuple(U[i]*t for t in inv(p))
    k=calc(range(160),L,U,x[0]/(x[0]-step));b=calc(range(239,159,-1),U,L,x[239]/x[240])
    D=tuple((1 if t==0 else 0)-sum(k[i]*b[t-i] for i in range(t+1)) for t in range(3))
    assert lo(D[0])<0<hi(D[0])
    lt(D[1],-2)
    return k,b,D
K,B2,D=jets()
k=K[0];b=B2[0]
def reader(P,version):
    # H=(K1-T)/D, F=H*(K2-b), con el cero extraído en ambas hojas.
    R=I('.001');r0=I('.00025')
    d,d1,k1,k2,m1,m2,md=rk(r,R)
    t=r0/R
    den=abs(d1)-md*t/(R*(1-t));gt(den,1)
    v=I(0) if version=='constante' else I(read(dest/'CONTROL.json')['multiplicador']['v'])
    q=I('.0016')*v
    H=(K[1]-q*(1-1/r**2))/D[1]
    Hp=(K[2]-q/r**3-H*D[2])/D[1]
    Fp=H*B2[1]
    MH=(m1/(R*(1-t))+q*(abs(1-1/r**2)+r0/(r*r*(r-r0))))/den
    MF=MH*m2*t/(1-t)
    u=(a+P)/r0
    def change(H1,M):
        # Restos del valor y de la pendiente impar dividida por p.
        return abs(H1)*(a+P)+M*u*u/(1-u),abs(H1)*P**2/6+M/r0*(1/(1-u)**2-1)
    dh,eh=change(Hp,MH);df,ef=change(Fp,MF)
    t=(a+P)/R
    ed=iv.sqrt(2)*md*t/((1-t)*R*abs(d1))+P/2
    db=m2*t/(1-t);lt(ed,'.001')
    return H,Hp,Fp,dh,eh,df,ef,ed,db
def radial(P,z):
    M=z['M'];x=I(M)+I('.5')
    G=iv.exp(I('1.086')/M)
    eta=P+(P*P/(6*M)+I(1)/(2*M*M))*G/(2-G)
    lt(x*eta,'.22')
    c0=(x*eta+I(1)/(4*(M+1)**2))/(1-x*eta)+I(1)/M
    c1=P**2*((M+1)**2/(1-x*eta)+x*M)
    lt(c1,'.12')
    J=60000
    X=I(J)+I('.5');al=(J+1)**2/(X*(X+1))
    gj=iv.exp(I('1.086')/J)
    # W=a_(J+1)[(x+1)u_(J+1) F_J - x u_J F_(J+1)].
    # Se compara con exp(ipJ) * [1 + X(1-exp(ip))] en módulo.
    diff=P*P*(J*(J+1)/6+(X+1)*(J+1)/3)
    Gdiff=(P*P/(6*J)+I(1)/(2*J*J))*gj
    ew=(al-1)+al*((gj-1)+gj*diff+X*Gdiff+X*P*(gj-1+gj*P*P*J*(J+1)/6))
    ew+=al*X*(X+1)*P**2/2
    lt(ew,'.0001')
    # Para j>1/p, |u_j|<= |W| G_j / (x_j sin p), y para j<=1/p se usa el flujo radial.
    lt((1+ew)*iv.exp(I('1.086')*P)/(1-P*P/6),'1.001')
    obs=[];tail=I(0)
    for row,stats in zip(z['modos'],z['pesos']):
        rho,n,c1l,c1r,l0,r0,L,R=map(I,row)
        cl=c1l*l0/(I('2240.5')*n);cr=c1r*r0/(I('2479.5')*n)
        st=abs(cr*rho-cl*rho**4721)*abs(rho)**(M-2479)/(1-abs(rho))
        tail+=st
        st1=st*(x+1+abs(rho)/(1-abs(rho)))
        lt(abs(I(stats[1])),'1e-10');lt(I(stats[2]),30)
        obs.append((L,R,I('1e-10')+30*P**2*(M+1)/3+I('1.001')*st1))
    lt(tail,'1e-15')
    # Normalización regular para la cara izquierda y la diferencia W_R - b W_L.
    eL=P**2*2400**2/6+sum(abs(L)*u for L,R,u in obs)
    eN=abs(1-b)*P**2*2400**2/6+P**2*2400/3+sum(abs(R-b*L)*u for L,R,u in obs)
    return (x,G,c0,c1,tail,ew,eL,eN)
def columna(row,P,geo,dif=False):
    x,G,c0,c1,tail,ew,eL,eN=geo
    s,m,ab,amp,l,r0,il,ir=map(I,row)
    rho=2 if dif else 1
    S=abs(s)+rho*I('2e-16');m+=rho*I('2e-15')
    Q=(m+c0*S)/(1-c1);lt(Q,1)
    E=(c0*S+c1*Q)/x
    F=I('1e-17')*rho+2*I('1.001')*(I('1e-10')*E+30*P**2*Q)+I('1.001')*tail*(m+Q*G/(2-G))
    dL=E+F
    dN=abs(1-b)*E+P**2*Q+(1+abs(b))*F
    # Coeficiente de Im(verde)/p, por columna real.
    err=(rho*I('2e-16')+P*P*63000**2/6*(ab+I('1e-10'))+S*P**2/6)/(1-ew)**2+S*(1/(1-ew)**2-1)
    # En el polo inferior de la función del lector, A + mu es positivo.
    # Dominación por el Green estático y momento de masa resolvente.
    J=5*10**11;mu=a*a/r
    eps=(I(4)/3*mu*J+I(1)/J)*(ab+I('1e-10'))
    grad=I(4)/3*mu*(ab+I('1e-10'))
    proj=I('1e-17')*rho+I('1.001')*(2*(I('1e-10')*eps+30*grad)+tail*(ab+I('1e-10')))
    pole=abs(1-b)*eps+grad+(1+abs(b))*proj
    return dict(pole=pole,L=l,N=r0-b*l,Lini=il,Nini=ir-b*il,SL=s,SN=(1-b)*s,
       dL=dL,dN=dN,eL=err+(S+err)*eL,eN=abs(1-b)*err+(S+err)*eN)
def diffdata(z):
    # Diferencia solo de las columnas reales, en el mismo reloj físico.
    rows=[]
    for i,ab in [(2,'0.000014'),(5,'0.00083')]:
        A0,O=[list(map(I,z['datos'][p][i])) for p in ('adelantada','original')]
        t=[x-y for x,y in zip(A0,O)]
        # La solución armónica de la diferencia cumple máx x|q0| <= suma absoluta de masas.
        t[1]=t[2]=I(ab)
        rows.append(t)
    return rows
def checkdata(raw):
    # Cotejo de las cotas de la diferencia empleando las dos retomas con huella.
    out={}
    arr=[]
    a0=read(B/'residuos_abiertos_20261208/RESULTADO.json')['huellas_input']
    for key in ('adelantada','original'):
        fp=key+'/tau600.npz'
        assert sha(raw/fp)==a0[fp]
        with np.load(raw/fp) as data:
            arr.append(np.array([data[k0][2,1:] for k0 in ('q','v')],np.longdouble))
    assert np.finfo(np.longdouble).nmant>=63
    X,Y=arr
    t=np.arange(X.shape[1],dtype=np.longdouble)
    w=(t*t+t+np.longdouble(1)/3)/1600
    diff=X.copy();diff[:,:Y.shape[1]]-=Y
    for i,nm,lim in [(0,'q','0.000014'),(1,'v','0.00083')]:
        v0=np.sum(w*abs(diff[i]))
        ref=np.sum(w*abs(X[i]))+np.sum(w[:Y.shape[1]]*abs(Y[i]))
        assert ref<2 and v0+np.longdouble('1e-11')<np.longdouble(lim)
        out[nm]={'suma':str(v0),'techo':lim,'suma_individual':str(ref)}
    return out
def prueba_d(z,pulse,P,version):
    key=pulse+'/chi'
    geo=radial(P,z)
    H,Hp,Fp,dh,eh,df,ef,ed,db=reader(P,version)
    dif=pulse=='resta'
    ns=600000 if pulse!='adelantada' else 984000;dt=I('.801')*P**2/w0;dw=dt/h
    shift=ns-600000
    tm=ex(ns*theta0);move=ex(-shift*theta0)
    if dif:
        Lh,Rh=[ex(-384000*theta0)*cx(z['historia']['adelantada'][i])-cx(z['historia']['original'][i]) for i in (2,5)]
        q,v=[columna(u,P,geo,True) for u in diffdata(z)]
        st=[src[p+'/chi'] for p in ('adelantada','original')]
        projq,projv=[sum(I(s['modo'][i]) for s in st) for i in range(2)]
    else:
        Lh,Rh=[cx(z['historia'][pulse][i]) for i in (2,5)]
        q,v=[columna(z['datos'][pulse][i],P,geo) for i in (2,5)]
        st=[src[key]];projq,projv=map(I,st[0]['modo'])
    third=I('.02001')*(projq/2+1000*((w0+dw)*projq+projv)/6399)
    L1h=sum(I(tab[0][0]) for s in st for tab in s['prefijo'][:2])
    def cell(label,hh):
        init=q[label+'ini']
        T=init/2+1000*(v[label]-junit*w0*q[label])
        Z0=hh+tm*T
        # Media espacial de las dos hojas y parte impar dividida por p.
        zerr=I('3e-16')+third+ns*dt*(L1h+abs(T))+1000*(v['d'+label]+(w0+dw)*q['d'+label]+dw*abs(q[label]))
        S=1000*(v['S'+label]-junit*w0*q['S'+label])
        serr=1000*(v['e'+label]+(w0+dw)*q['e'+label]+dw*abs(q['S'+label]))+ns*dt*abs(S)
        return Z0,zerr,tm*S,serr
    L,zL,SL,eL=cell('L',Lh)
    N,zN,SN,eN=cell('N',Rh-b*Lh)
    dp=Hp*N+H*SN-Fp*L
    loss=eh*(abs(N)+zN)+abs(Hp)*zN+dh*(abs(SN)+eN)+abs(H)*eN+ef*(abs(L)+zL)+abs(Fp)*zL+df*(abs(SL)+eL)
    # d(theta0+y) = sqrt(y)*(Zc + bola). Cota hasta y=0.9999 beta P².
    # Recentrar en el instante de lanzamiento de la portadora para la prueba comparada.
    Zc=move*dp/(iv.pi*iv.sqrt(beta))
    err=(loss+(abs(dp)+loss)*I('1e-10'))/(iv.pi*iv.sqrt(beta))
    y=I('.9999')*beta*P*P
    lt(P**2/6+1600*P**2/(w0*w0),'1e-12')
    # La fase adicional e^(-i shift*y) está incluida en la pérdida de 1e-10.
    lt((shift+1)*y,'1e-11')
    Nmax=abs(N)+zN+db*(abs(L)+zL)+P*(abs(SN)+eN+db*(abs(SL)+eL))
    Rmax=iv.sqrt(beta)*Nmax/(iv.pi*abs(D[1])*(1-ed))
    supL=(abs(k)+I('.001'))*Rmax
    # Archivo en el polo y corrección regular de la línea 3, ambas caras.
    # En la raíz se recomputa el numerador usando la positividad de A+mu.
    dang=I('.801')*a*a/(r*w0);dwstar=dang/h
    eNstar=I('4e-16')+third+984000*dang*(L1h+abs(N)+abs(Rh-b*Lh)+1)+1000*(v['pole']+(w0+dwstar)*q['pole']+dwstar*abs(q['N']))
    A=-move*N*iv.sqrt(beta)/(iv.pi*D[1])
    ep=eNstar*iv.sqrt(beta)/(iv.pi*abs(D[1]))
    if not dif:
        pole=cx(rec['ramas'][pulse]['canales']['100']['1']['numerador'])
        for part,c in ((N.real,pole.real),(N.imag,pole.imag)):
            assert lo(c)<lo(part-eNstar) and hi(c)>hi(part+eNstar)
    A+=Z(disk(ep),disk(ep))
    # Verificación de las cotas usadas fuera del núcleo de masa.
    if not dif:
        global_check(B,key)
        # L1 más estrecha fuera del arco de masa para chi.
        jet=read(B/'extremo_weyl_20261208/TERMINAL.json')['pulsos'][pulse]['chi']
        cc=read(ev/'BANDA_COTAS.json')['controles_terminal']
        gap=I(read(B/'tercer_modo_fisico_20261210/RESULTADO.json')['delta_lambda'])
        mode=projq/2+1000*(130*projq+projv)/gap
        for sg in ('-1','1'):
            X=I(jet[sg]['X_amplitud_sup'])+mode*I(cc['sup_Im_R_modo'])/iv.pi
            dr=I(jet[sg]['d_sobre_raiz_x'])+I('1.037')*mode*I(cc['sup_R_modo'])/(iv.pi*iv.sqrt(I('.006')))
            lt(2*I('6e-15')*130*(3*X+dr*iv.sqrt(I('6e-15'))),'1e-12')
        for sg in ('-1','+1'):
            for t in read(ev/'PROPIO.json')['maximos'][pulse]['chi_'+sg]:lt(I(t),'1e-9')
    else:key='original/chi'
    j0=read(ev/'LEJANO_4.json')['filas'][key]['J_V_U_X']
    lt(I(j0[0]),'.001');lt(I(j0[1]),'.0001')
    lt(abs(A),'1.1e-6');lt(Rmax,'1.1e-6')
    # W=R+L-(1+k)A. En la masa |W| <= 5e-6 / sqrt(y).
    lt(Rmax+supL+(1+abs(k))*abs(A)*I('1.001'),'5e-6')
    lt(err/abs(Zc),'.08')
    rep=dict(N=cbox(N),radio_polo=bound(eNstar),radio_N=bound(zN),L=cbox(L),radio_L=bound(zL),SN=cbox(SN),radio_SN=bound(eN),
          Z=cbox(Zc),radio_Z=bound(err),error_relativo=bound(err/abs(Zc)),A=cbox(A),
          y_minimo_del_exterior=down(y),W_error_modulo=bound(geo[5]),R_sobre_inversa_raiz=bound(Rmax),
          errores_partes=list(map(bound,[eh*(abs(N)+zN),abs(Hp)*zN,dh*(abs(SN)+eN),abs(H)*eN,ef*(abs(L)+zL),abs(Fp)*zL,df*(abs(SL)+eL)])))
    return Zc,err,A,y,shift,rep
if __name__=='__main__':
    for M in (2200000,2600000):
        z=read(dest/f'ESTATICO_{M}.json')
        for version in ('constante','tres_muestras'):
            for p in ['original','adelantada']:
                q=prueba_d(z,p,I('1e-8'),version)
                print(M,version,p,q[-1]['Z'],q[-1]['radio_Z'],q[-1]['A'])
