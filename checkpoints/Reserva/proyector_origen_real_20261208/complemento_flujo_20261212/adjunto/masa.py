"""Prueba de descarte de la norma completa y estimación firmada de un perfil auxiliar."""
from estatico import *
import mpmath as mp
from mpmath import iv
from decimal import Decimal,localcontext,ROUND_CEILING,ROUND_FLOOR
I=iv.mpf;Z=iv.mpc
def hi(z):return mp.mpf(z._mpi_[1])
def lo(z):return mp.mpf(z._mpi_[0])
def maxb(z):return I(hi(abs(z)))
def bound(z,up=True):
    s,a,e,d=z._mpi_[1 if up else 0]
    with localcontext() as c:
        c.prec=20;c.rounding=ROUND_CEILING if up else ROUND_FLOOR
        return f'{Decimal((-1 if s else 1)*(a<<max(0,e)))/Decimal(1<<max(0,-e)):.19e}' if a else '0'
def box(z):return [bound(z,False),bound(z)]
def cbox(z):return [box(z.real),box(z.imag)]
def down(z):return bound(z,False)
def disk(e):return I([-hi(e),hi(e)])
def cx(z):return Z(I(z[0]),I(z[1]))
def mid(z):
    return Z(I(mp.nstr((hi(z.real)+lo(z.real))/2,28)),I(mp.nstr((hi(z.imag)+lo(z.imag))/2,28)))
def ex(t):return Z(iv.cos(t),iv.sin(t))
def rk(r,R):
    h=I(1)/40
    x=[60+(j-I('159.5'))*h for j in range(241)]
    l=[(xx-h/2)**2/(h*h*(xx*xx+h*h/12)) for xx in x]
    b=[(xx+h/2)**2/(h*h*(xx*xx+h*h/12)) for xx in x]
    # Center at the exact root and a complex perturbation of radius R.
    s=1600*(r-1)**2/r
    ds=1600*(1-1/r**2)
    eps=1600*R*(abs(1-1/r**2)+R/(r*r*(r-R)))
    out=[]
    for ids,L,U,g in [(range(160),l,b,x[0]/(x[0]-h)),(range(239,159,-1),b,l,x[239]/x[240])]:
        j=ids[0];p=s+L[j]+U[j]-L[j]*g*r;dp=ds-L[j]*g;E=eps+L[j]*g*R
        for y,j in zip(ids,ids[1:]):
            assert lo(p-E)>0
            v=L[j]*U[y]
            E=eps+v*E/(p*(p-E));dp=ds+v*dp/p**2;p=s+L[j]+U[j]-v/p
        assert lo(p-E)>0
        out.append((U[j]/p,-U[j]*dp/(p*p),U[j]*E/(p*(p-E))))
    (k,dk,u),(b,db,v)=out
    return 1-k*b,-dk*b-k*db,k,b,u,v,abs(k)*v+abs(b)*u+u*v
def lector(inf,P):
    r=I(inf['rho'])
    # The two historical bisection endpoints are rounded. Add outward padding.
    r+=disk(I('1e-64'))
    R=I('2e-5')
    D,dp,k,b,u,v,M=rk(r,R)
    assert lo(rk(I(lo(r)),I(0))[0])>0 and hi(rk(I(hi(r)),I(0))[0])<0 and hi(dp)<-1
    a=1-r
    t=(a+P)/R
    d1=u*t/(1-t);d2=v*t/(1-t)
    # |rho-r|<=a+p and sqrt(a^2+p^2)>= (a+p)/sqrt(2).
    err=iv.sqrt(I(2))*M*t/(1-t)/(R*abs(dp))+P/2
    assert hi(err)<mp.mpf('1e-4')
    return (a,dp,k,b,d1,d2,err),dict(a=box(a),Dprima=box(dp),K1=box(k),K2=box(b),R=bound(R),variaciones_en_disco=list(map(bound,[u,v,M])),error_D_relativo=bound(err),cambios_K=list(map(bound,[d1,d2])))
def geometry(z,P):
    M=z['M'];assert 2200000<=M<=3000000
    x=I(M)+I('.5')
    tails=[]
    for row,stats in zip(z['modos'],z['pesos']):
        r,n,a,b,v,w,l,u=map(I,row)
        cl=a*v/(I('2240.5')*n);cr=b*w/(I('2479.5')*n)
        t=abs(cr*r-cl*r**4721)*abs(r)**(M-2479)/(1-abs(r))
        tails.append(t)
        assert hi(abs(l))<mp.mpf('1.001') and hi(abs(u))<=1
        assert hi(I(stats[0]))<59 and hi(abs(I(stats[1])))<mp.mpf('1e-10') and hi(I(stats[2]))<30
    tail=sum(tails);assert hi(tail)<mp.mpf('1e-15')
    # Jost value and outgoing quotient at the exterior matching index.
    F=iv.exp(I('1.086')/M)
    eta=P+(P*P/(6*M)+I(1)/(2*M*M))*F/(2-F)
    assert hi(x*eta)<mp.mpf('.001')
    c0=(x*eta+I(1)/(4*(M+1)**2))/(1-x*eta)+I(1)/M
    c1=P**2*((M+1)**2/(1-x*eta)+x*M)
    assert hi(c1)<mp.mpf('.001')
    return x,F,eta,c0,c1,tail
def component(row,geo,P,b,db):
    x,F,eta,c0,c1,tail=geo
    S,m,ab,amp,l,r,il,ir=map(I,row)
    assert hi(ab)<8000 and hi(amp)<10
    # Static solve includes the leading terms of the infinite harmonic tail.
    S=abs(S)+I('2e-16');m+=I('2e-15')
    Q=(m+c0*S)/(1-c1)
    assert hi(Q)<1
    E=(c0*S+c1*Q)/x
    # Perturbation of either projected face. Combine the constant shift before taking norms.
    gerr=(1+abs(b))*(I('1e-17')+2*(I('1e-10')*E+30*P**2*Q)*I('1.001')+I('1.001')*tail*(m+Q*F/(2-F)))
    err=gerr+abs(1-b)*E+P**2*Q+db*(abs(l)+E+gerr)
    return r-b*l,err,ir-b*il,(1+abs(b))*I('1e-17')+db*(abs(il)+I('1e-17')),Q
def channel(z,geo,P,op,arch,src,f,pulse,sg):
    a,dp,k,b,dk,db,dd=op
    m=1 if f=='Phi' else 100
    n=984000 if pulse=='adelantada' else 600000
    h=I('.001');w=iv.sqrt(m*m*(1-I(m*m)/4000000));th=2*iv.atan2(h*m/2,iv.sqrt(1-(h*m/2)**2))
    j=Z(0,1)
    ix=[0,1] if m==1 else [2]
    comb=lambda v: v[0]+j*v[1] if m==1 else v[0]
    time=ex(sg*n*th)
    r=z['datos'][pulse]
    allc=[component(t,geo,P,b,db) for t in r]
    q,v=[comb([allc[i+g][0] for i in ix]) for g in (0,3)]
    eq,ev=[sum(allc[i+g][1] for i in ix) for g in (0,3)]
    q0=comb([allc[i][2] for i in ix]);eq0=sum(allc[i][3] for i in ix)
    hL,hR=[comb([Z(I(z['historia'][pulse][i+y][0]),sg*I(z['historia'][pulse][i+y][1])) for i in ix]) for y in (0,3)]
    H=hR-b*hL
    # Uniform angular and speed variations on 0<=p<=P.
    dtime=I('.801')*P**2/w; domega=dtime/h
    deltaH=I('8e-17')+db*(abs(hL)+I('1e-17'))+n*dtime*sum(I(tb[0][0]) for tb in src['prefijo'][:2])
    R=q0/2+1000*(v-j*sg*w*q)
    deltaR=eq0/2+1000*(ev+(w+domega)*eq+domega*abs(q))+n*dtime*abs(R)
    a3,v3=map(I,src['modo'])
    delta3=I('.02001')*(a3/2+1000*((w+domega)*a3+v3)/6399)
    center=mid(H+time*R)
    e=deltaH+deltaR+delta3+abs(H+time*R-center)
    # Historical value is only a comparison, never used to force the result.
    past=arch['ramas'][pulse]['canales'][str(m)][str(sg)]
    dbox=cx(past['numerador']);hg=cx(past['historia'])
    overlap=all(lo(c)<=hi(d)+hi(e) and lo(d)-hi(e)<=hi(c) for c,d in [(dbox.real,center.real),(dbox.imag,center.imag)])
    return center,e,dict(N0=cbox(center),radio_N=bound(e),relativo=bound(e/abs(center)),radio_historia=bound(deltaH),radio_retoma=bound(deltaR),radio_proyeccion_3=bound(delta3),historia_en_masa=cbox(H),distancia_historia_al_polo=bound(abs(H-hg)),distancia_numerador_al_intervalo_del_polo=bound(abs(center-dbox)),interseccion_con_caja_del_polo=overlap)
def main(repo,out,M):
    mp.mp.dps=140;iv.dps=112
    B=repo/base;N=B/'balance_B_corregido_20261212'
    z=read(out/f'ESTATICO_{M}.json')
    rec=read(B/'residuos_abiertos_20261208/RESULTADO.json')['intervalos']['inferior']
    src=read(N/'evidencia/FUENTES_LEJANAS.json')['datos']
    P=I('1.57e-11')
    op,L=lector(rec,P);a=op[0]
    assert hi(8*a)<lo(P)
    geo=geometry(z,P)
    doc={'p_max':bound(P),'lector':L,'pesos_cola':bound(geo[-1]),'filas':{}}
    for f in ('Phi','chi'):
     for pulse in ('adelantada','original'):
      key=pulse+'/'+f
      row=doc['filas'][key]={}
      for sg in (-1,1):
       v,e,d=channel(z,geo,P,op,rec,src[key],f,pulse,sg)
       row[str(sg)]=d
       print(key,sg,d['N0'][0][0],d['N0'][1][0],d['relativo'],d['interseccion_con_caja_del_polo'])
    save(out/f'MASA_{M}.json',doc)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
