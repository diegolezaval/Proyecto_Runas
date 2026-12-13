"""Salto complejo de d en masa a partir de los insumos auditados en db593dbc con retomas extendidas a 80000 celdas."""
import sys,os,json,hashlib
from pathlib import Path
repo=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]).resolve()
sub=Path("checkpoints/Reserva/proyector_origen_real_20261208")
audit=repo/sub/'complemento_flujo_20261212'
here_local=Path(__file__).resolve().parent
assert __debug__
sys.path.insert(0,str(audit/'adjunto'))
from masa import *

mp.mp.dps=150;iv.dps=115
B=repo/sub
ev=B/'balance_B_corregido_20261212/evidencia'
rec=read(B/'residuos_abiertos_20261208/RESULTADO.json')['intervalos']['inferior']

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
    assert version=='constante'
    v=I(0)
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
    err=(rho*I('2e-16')+P*P*80000**2/6*(ab+I('1e-10'))+S*P**2/6)/(1-ew)**2+S*(1/(1-ew)**2-1)
    # En el polo inferior de la función del lector, A + mu es positivo.
    # Dominación por el Green estático y momento de masa resolvente.
    J=5*10**11;mu=a*a/r
    eps=(I(4)/3*mu*J+I(1)/J)*(ab+I('1e-10'))
    grad=I(4)/3*mu*(ab+I('1e-10'))
    proj=I('1e-17')*rho+I('1.001')*(2*(I('1e-10')*eps+30*grad)+tail*(ab+I('1e-10')))
    pole=abs(1-b)*eps+grad+(1+abs(b))*proj
    return dict(pole=pole,L=l,N=r0-b*l,Lini=il,Nini=ir-b*il,SL=s,SN=(1-b)*s,
       dL=dL,dN=dN,eL=err+(S+err)*eL,eN=abs(1-b)*err+(S+err)*eN)

names=['original','adelantada']
def prueba(g,part,num,P):
    # Columnas 0 y 1 o resta 2 en idéntico reloj. Los desplazamientos se aplican
    # antes de restar las historias. Las retomas tienen la misma fase de 900.
    H,Hp,Fp,dh,eh,df,ef,ed,db=reader(P,'constante')
    geo=radial(P,dict(part,modos=g['modos']))
    dt=I('.801')*P**2/w0;dw=dt/h
    tm=ex(900000*theta0)
    def pref(i,j):
        return ex(-384000*i*theta0)*cx(g['historia'][names[i]][j])
    ix=[num] if num!=2 else [0,1]
    rows=[list(map(I,t)) for t in part['datos']]
    def row(i):
        if num!=2:return rows[2*num+i]
        v=[x-y for x,y in zip(rows[2+i],rows[i])]
        v[1]=v[2]=I(g['dif_ab'][str(i)])
        return v
    Lh,Rh=[pref(num,j) if num!=2 else pref(1,j)-pref(0,j) for j in [0,1]]
    q,v=[columna(row(i),P,geo,num==2) for i in (0,1)]
    pr,pv,history=[sum(I(g['p3'][names[i]][j]) for i in ix) for j in range(3)]
    # La proyección 3 se mantiene como columna regular de error, incluida su historia estricta.
    # Cada cara pesa menos de 0.001. La combinación R-bL se paga en valor absoluto.
    lt(abs(b),'1.01')
    f3=read(ev/'FUENTES_LEJANAS.json')['caras_modo_3']
    for t in f3:lt(abs(I(t)),'.001')
    third=I('.003')*(history+pr/2+1000*((w0+dw)*pr+pv)/6399)
    L1h=sum(I(g['L1'][names[i]]) for i in ix)
    def cell(label,hh):
        T=q[label+'ini']/2+1000*(v[label]-junit*w0*q[label])
        Z0=hh+tm*T
        zerr=I('4e-16')+third+1284000*dt*(2*L1h+abs(T))+1000*(v['d'+label]+(w0+dw)*q['d'+label]+dw*abs(q[label]))
        S=1000*(v['S'+label]-junit*w0*q['S'+label])
        serr=1000*(v['e'+label]+(w0+dw)*q['e'+label]+dw*abs(q['S'+label]))+900000*dt*abs(S)
        return Z0,zerr,tm*S,serr
    L,zL,SL,eL=cell('L',Lh)
    N,zN,SN,eN=cell('N',Rh-b*Lh)
    dp=Hp*N+H*SN-Fp*L
    loss=eh*(abs(N)+zN)+abs(Hp)*zN+dh*(abs(SN)+eN)+abs(H)*eN+ef*(abs(L)+zL)+abs(Fp)*zL+df*(abs(SL)+eL)
    Zc=dp/(iv.pi*iv.sqrt(beta))
    err=(loss+(abs(dp)+loss)*I('1e-10'))/(iv.pi*iv.sqrt(beta))
    y=I('.9999')*beta*P*P
    lt(P**2/6+1600*P**2/(w0*w0),'1e-12')
    dang=I('.801')*a*a/(r*w0);dwstar=dang/h
    eNstar=I('5e-16')+third+1284000*dang*(2*L1h+abs(N)+abs(Rh-b*Lh)+1)+1000*(v['pole']+(w0+dwstar)*q['pole']+dwstar*abs(q['N']))
    A=-N*iv.sqrt(beta)/(iv.pi*D[1])
    ep=eNstar*iv.sqrt(beta)/(iv.pi*abs(D[1]))
    A+=Z(disk(ep),disk(ep))
    return dict(N=cbox(N),radio_polo=bound(eNstar),radio_N=bound(zN),L=cbox(L),radio_L=bound(zL),SN=cbox(SN),radio_SN=bound(eN),
          Z=cbox(Zc),radio_Z=bound(err),A=cbox(A),tercero=bound(third),y_minimo_del_exterior=down(y),W_error_modulo=bound(geo[5]))
def calc():
    g=read(dest/'ESTATICO.json');out=[]
    for part in g['retomas']:
        bands=[]
        for j in (-12,-10,-8,-6,-4,-3,-2,-1,0,1,2,3,4):
            P=I('4e-9')*I(2)**j
            xo,xa,xd=[prueba(g,part,i,P) for i in (0,1,2)]
            bands.append(dict(j=j,P=bound(P),l=down(I('1.28e-19')*I(4)**j),
                  original=xo,adelantada=xa,resta=xd))
            if j in (-12,0,4):print(part['M'],j,[(q['Z'][0][0],q['A'][0][0],q['radio_Z']) for q in [xo,xa,xd]],flush=True)
        out.append(dict(M=part['M'],franjas=bands))
    save(dest/'SALTO.json',out)
if __name__=='__main__':calc()
