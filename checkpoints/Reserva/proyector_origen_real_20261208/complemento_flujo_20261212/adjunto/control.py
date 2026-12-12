"""Identidades exactas y controles independientes de la sonda y de los extremos."""
from masa import *
from fractions import Fraction as F
import math
def plus(x,y):return (x[0]+y[0],x[1]+y[1])
def scale(w,x):return (w*x[0],w*x[1])
def sub(x,y):return plus(x,scale(-1,y))
def dot(x,y):return x[0]*y[0]+x[1]*y[1]
def im(x,y):return x[0]*y[1]-x[1]*y[0]
def sq(x):return dot(x,x)
h=F(1,1000)
def diff(x,n):return scale(1/(2*h),sub(x[n+1],x[n-1]))
def proof(R,L,g,v,start):
    ns=range(1,len(R)-1)
    U=[sub(x,y) for x,y in zip(R,L)]
    W=[plus(x,y) for x,y in zip(R,L)]
    D={n:sub(L[n],plus(scale(g,R[n]),scale(v,plus(sub(R[n+1],R[n]),sub(R[n-1],R[n]))))) for n in ns}
    p={n:(1-g)*dot(R[n],R[n+1])-dot(U[n],U[n+1])/2-v*sq(sub(R[n+1],R[n])) for n in range(len(R)-1)}
    J={n:v*im(R[n+1],R[n]) for n in range(len(R)-1)}
    X={n:dot(U[n],diff(W,n)) for n in ns}
    Y={n:im(L[n],R[n]) for n in ns}
    Z={n:-2*dot(D[n],diff(R,n)) for n in ns}
    for n in ns:
        assert X[n]==(p[n]-p[n-1])/h+Z[n]
        assert Y[n]==J[n]-J[n-1]+im(D[n],R[n])
    a,b=2,len(R)-3
    t={n:(start+n*h)*({a:F(3,11),b:F(7,13)}.get(n,1)) for n in range(a,b+1)}
    inner=-sum((t[n+1]-t[n])*p[n] for n in range(a,b))
    edges=t[b]*p[b]-t[a]*p[a-1]
    assert h*sum(t[n]*(X[n]-Z[n]) for n in t)==inner+edges
    assert edges!=0 and t[b]*p[b]!=0 and t[a]*p[a-1]!=0
    return X,Y,p,Z
def check():
    k=F('1.000416753491132283')
    ku=F('-1.000436624990506805')
    a=F('1.9509685803780936e-12');t0=-(a*a)/(4*(1-a))
    v=(k-ku)/(F('.0064')*(1-t0))
    def test(j,n):return F(((n*n*(j+1)+n*11+j*j)%37)-17,17+j+n)
    def gen(j):return [(test(j,n),test(j+1,n)) for n in range(23)]
    def mix(x,w):return [plus(scale(1-w,z),scale(w,y)) for z,y in zip(x,x[1:])]
    count=checks=0
    for m in [1,100]:
        g=k+v*h*h*(m*m+6400*t0)
        assert g-v*h*h*(m*m+6400)==ku
        assert g-v*h*h*(m*m+6400*t0)==k
        for w in [F(0),F(1,7),F(1,2),F(9,10),F(1)]:
            R,L,A=[mix(gen(j),w) for j in (1,3,5)]
            X=[scale(k,x) for x in A]
            Rt=list(map(plus,R,A));Lt=list(map(plus,L,X))
            for ga,va in [(g,v),(k,0)]:
                start=F(900)-F('63.209155810178025')+h*w
                full,fullq,_,_=proof(Rt,Lt,ga,va,start)
                residual,qr,_,_=proof(R,L,ga,va,start)
                prof,qa,pa,za=proof(A,X,ga,va,start)
                checks+=3
                if va==0:
                    W=list(map(plus,R,L))
                    d=[sub(l,scale(k,r)) for l,r in zip(L,R)]
                    cp=[(1-k)*(dot(A[n],W[n+1])+dot(W[n],A[n+1]))/2 for n in range(len(A)-1)]
                    for n in full:
                        assert qa[n]==za[n]==0
                        assert pa[n]==(1-k*k)*dot(A[n],A[n+1])/2
                        assert full[n]-residual[n]-prof[n]==(cp[n]-cp[n-1])/h-2*dot(d[n],diff(A,n))
                        assert fullq[n]-qr[n]==im(d[n],A[n])
                        count+=1
    return dict(ventanas_racionales=checks,instantes_por_ventana=20,cruces_racionales=count,
        fracciones=['0','1/7','1/2','9/10','1'],regresion_borde_izquierdo_y_derecho=True)
def gain(repo):
    # K1(-1) from exact rational radial elimination.
    P=None
    for j in range(160):
        i=2240+j; x=F(2*i+1,2)
        l=1600*i**2/(x*x+F(1,12));r=1600*(i+1)**2/(x*x+F(1,12))
        P=-6400+l+r+(l*x/(x-1) if j==0 else -l*prev/P)
        assert P<0
        prev=r
    q=r/P
    top=I(q.numerator)/I(q.denominator)
    B=repo/base
    src=read(B/'residuos_abiertos_20261208/RESULTADO.json')['intervalos']['inferior']
    r=I(src['rho'])+disk(I('1e-64'))
    radius=I('2e-5');_,dp,k,_,u,_,M=rk(r,radius)
    t0=-(1-r)**2/(4*r);v=(k-top)/(I('.0064')*(1-t0))
    assert hi(v)<313 and lo(v)>312
    table={}
    for P in [I('1.57e-11'),I('1e-6')]:
        t=(1-r+P)/radius
        den=abs(dp)-M*t/(radius*(1-t))
        assert lo(den)>0
        val=(u/(radius*(1-t))+I('.0016')*v*(1-r+P)/r)/den
        assert hi(val)<mp.mpf('.57')
        table[bound(P)]=bound(val)
    inv=I(read(B/'balance_B_corregido_20261212/evidencia/BANDA_COTAS.json')['controles_terminal']['sup_inv_D'])
    upper=(I('1.037')+I('.0016')*v*I('1e-6'))*inv
    assert hi(upper*I('1e-6'))<mp.mpf('.0361')
    return dict(K_superior=box(top),v=box(v),t_polo=box(t0),
       g={str(m):box(k+v*I('1e-6')*(m*m+6400*t0)) for m in (1,100)},
       ganancia_por_hoja_masa_hasta_p=table,ganancia_superior_dividida_por_k_hasta_1e_6=bound(upper))
def beta_control():
    mp.mp.dps=70
    for b in ['.05','.1']:
        x=mp.mpf(b)
        for sg in (-1,1):
            val=mp.quad(lambda t:t**2/(1+sg*mp.j*t*t/x)**12,[0,mp.sqrt(x),1,mp.inf])
            exact=x**mp.mpf('1.5')/2*mp.beta(mp.mpf('1.5'),mp.mpf('10.5'))*mp.exp(-3*mp.j*mp.pi*sg/4)
            assert abs(val/exact-1)<mp.mpf('1e-55')
    return dict(cuadraturas_de_contraste=4,desviacion_relativa_menor_que='1e-55')
def main(repo,out):
    mp.mp.dps=140;iv.dps=112
    result={'identidad':check(),'multiplicador':gain(repo)}
    for M in [2200000,2600000]:
        a=read(out/f'PRUEBA_{M}.json');b=read(out/f'MASA_{M}.json')
        assert len(a['filas'])==len(b['filas'])==4
        for d in b['filas'].values():
            for sign in ('-1','1'):
                assert d[sign]['interseccion_con_caja_del_polo']
        assert lo(I(a['balance']['cota_CS_al_menos_E_tau']))>mp.mpf('1.7413e9')
        phi=I(a['filas']['adelantada/Phi']['mejor_min_gamma_U_V'])
        assert lo(phi/I(a['balance']['producto_CS_maximo_de_referencia']))>33140000
        assert hi(I(a['balance']['perfil']['M_firmado']))<mp.mpf('5.382e-10')
    result['sonda']=beta_control()
    print(result)
    save(out/'CONTROL.json',result)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
