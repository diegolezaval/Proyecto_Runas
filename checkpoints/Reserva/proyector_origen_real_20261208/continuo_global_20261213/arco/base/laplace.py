"""Prolongación de la condición abierta hasta p o pi-p=1e-4.
Transformada de Laplace. Integración por series con discos complejos de radio explícito.
El radio es l1, en enteros a escala 2^400. Los redondeos de las divisiones son hacia abajo.
"""
from cotas import *
P=400
Q=2**P
class T:
    __slots__='a','b','r','m'
    def __init__(self,a=0,b=0,r=0):
        self.a=a;self.b=b;self.r=r;self.m=abs(a)+abs(b)
    def __neg__(v):return T(-v.a,-v.b,v.r)
    def __add__(v,w):return T(v.a+w.a,v.b+w.b,v.r+w.r)
    def __sub__(v,w):return T(v.a-w.a,v.b-w.b,v.r+w.r)
    def __mul__(v,w):
        if isinstance(w,int):return T(v.a*w,v.b*w,v.r*abs(w))
        return T((v.a*w.a-v.b*w.b)>>P,(v.a*w.b+v.b*w.a)>>P,3+((v.r*(w.m+w.r)+v.m*w.r)>>P))
    def __truediv__(v,d):
        assert isinstance(d,int) and d>0
        return T(v.a//d,v.b//d,3+v.r//d)
    def inv(v):
        m=v.m
        assert 4*v.r<m
        d=v.a*v.a+v.b*v.b
        return T((v.a<<(2*P))//d,((-v.b)<<(2*P))//d,3+((v.r<<(2*P+3))//(m*m)))
    def iv(self):return Z(I([self.a-self.r,self.a+self.r])/Q,I([self.b-self.r,self.b+self.r])/Q)
def t(v):
    if isinstance(v,int):return T(Q*v)
    a,b=v.real*Q,v.imag*Q
    A=int(mp.floor(pt(a)));B=int(mp.floor(pt(b)))
    return T(A,B,int(mp.ceil(hi(abs(a-A)+abs(b-B)))))
def dot(u,w):
    a=b=r=0
    assert len(u)==len(w)
    for v,x in zip(u,w):
        a+=v.a*x.a-v.b*x.b
        b+=v.a*x.b+v.b*x.a
        r+=v.r*(x.m+x.r)+v.m*x.r
    return T(a>>P,b>>P,3+(r>>P))
def moments(a,h,alpha,N):
    x=alpha*h
    lo0=t(h*iv.exp(-alpha*(a+h)))
    n=2*N+144
    top=h*iv.exp(-alpha*a)/(n+1)
    prev=t(I([0,hi(top)]))
    H=t(x)
    weights=[]
    for j in range(n-1,-1,-1):
        prev=(lo0+H*prev)/(j+1)
        if j<=N:weights.append(prev)
    return weights[::-1]
def ray(z0,e0,J,modos,N=180):
    # y=Jt. Tres primitivas, dos de ellas de orden tres.
    s=z0.imag
    big(s,'.00009999');big(I(J),63999)
    z=t(z0);zi=t(conj(z0));e=t(e0);one=t(1)
    rho=[row[0] for row in modos]
    qs=[z*t(b) for b in rho]
    state=[T(),one,T(),T(),one,T(),T(),one]
    coef=[e/6,(e/3-t(2))/(4*J),z/(2*J)]
    total=[one,one]+[q*(one-q).inv() for q in qs]
    a=I(0)
    # En todo disco: |y|<300 y |g|<.1 exp(.1|y|).
    major=I('1e28')
    rem=(I(1)/3)**(N+1)*I('1.5')*major
    small(rem,'1e-56')
    qerr=T(0,0,int(mp.ceil(hi(rem)*Q)))
    for step in range(25):
        h=I(1) if not step else a/4
        big(I(301),hi(a+h*3))
        H=t(h)
        Ep=[t(iv.exp(a/J))];Em=[t(iv.exp(-a/J))]
        for j in range(1,N+2):
            Ep.append((H*Ep[-1])/(j*J));Em.append((-H*Em[-1])/(j*J))
        D=[(zi*ep+z*em)*J*J for ep,em in zip(Ep,Em)]
        D[0]=D[0]-(zi+z)*J*J
        # En el primer intervalo se quita el cero común de orden 1.
        sh=int(step==0)
        den=D[sh].inv()
        denq=[(Ep[0]-q).inv() for q in qs]
        seq=[[v] for v in state]
        g=[];prod=[[] for _ in qs]
        for j in range(N+1):
            B=H/(j+1)
            for k in [0,2,3,5,6]:seq[k].append(B*seq[k+1][j])
            val=coef[0]*seq[0][j+sh]+coef[1]*seq[2][j+sh]+coef[2]*seq[5][j+sh]
            G=den*(val-dot(g,D[j+sh:sh:-1]))
            g.append(G)
            seq[1].append(B*G)
            seq[4].append(B*(G-seq[4][j]/(2*J)))
            seq[7].append(B*(dot(g,Em[j::-1])-seq[7][j]*3/(2*J)))
            for q,v,r in zip(qs,prod,denq):
                v.append(r*(q*G-dot(v,Ep[j:0:-1])))
        state=[sum(row[:N+1],qerr) for row in seq]
        w=moments(a,h,I(1),N);w1=moments(a,h,1+I(1)/J,N)
        for j,v in enumerate([g,g]+prod):total[j]=total[j]+dot(v,w1 if j==1 else w)+qerr*60
        a+=h
    big(a,211)
    # Volterra con peso exp(-y/2). La masa residual es <.13 exp(-211/2).
    b=(e0/6+I('1.5')/J)/(s*J)
    small(b/(1-b),'.13')
    delta=I('.13')*iv.exp(-a/2)
    f=ball(total[0].iv(),delta);f1=z0*ball(total[1].iv(),delta)
    big(abs(f),'.8')
    a1=1+I('.25')/((J+1)**2-I('.25'))
    inv=a1*(conj(f)*f1).imag
    assert lo(inv)<=hi(s) and hi(inv)>=lo(s)
    tails=[Z(0),Z(0)]
    for row,U in zip(modos,total[2:]):
        rho,n,cL,cR,l,r,L,R=row
        amp=(cR*r*rho/(I('2479.5')*n)-cL*l*rho**4721/(I('2240.5')*n))*rho**(J-2480)
        S=amp*ball(U.iv(),delta*J/a)/f
        for j,v in enumerate((L,R)):tails[j]-=v*S
    return [f1/f,*tails],delta,delta*J/a
