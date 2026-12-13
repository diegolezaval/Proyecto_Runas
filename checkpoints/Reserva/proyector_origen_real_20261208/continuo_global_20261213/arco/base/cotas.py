"""Intervalos de una celda FV y columnas salientes reales, sin cierre de onda plana."""
import math,json,hashlib,sys
from functools import lru_cache
from pathlib import Path
import mpmath as mp
from mpmath import iv
mp.mp.dps=160
iv.dps=138
I,Z=iv.mpf,iv.mpc
M=mp.mpf
i=Z(0,1)
h=I('.001')
c=I('63.209155810178025')
C=4*iv.pi*60**2*40
labs=['original','adelantada']
def hi(z):return M(z._mpi_[1])
def lo(z):return M(z._mpi_[0])
def pt(x):return (lo(x)+hi(x))/2
def sup(x):return I(hi(abs(x)))
def err(x):return I([-hi(abs(x)),hi(abs(x))])
def ball(z,x):return z+Z(err(x),err(x))
def small(x,t):assert hi(abs(x))<M(t),(x,t)
def big(x,t):assert lo(x)>M(t),(x,t)
def conj(x):return Z(x.real,-x.imag)
def unit(x):return Z(iv.cos(x),iv.sin(x))
def snap(x,n=22,upper=True):
    a=hi(x) if upper else lo(x)
    if not a:return '0'
    b=M(10)**(int(mp.floor(mp.log10(abs(a))))-n+1)
    return mp.nstr(((mp.ceil(a/b)+1) if upper else (mp.floor(a/b)-1))*b,n+2)
def box(z,n=34):return [snap(z,n,False),snap(z,n)]
def pair(z,n=34):return [box(z.real,n),box(z.imag,n)]
def cx(a):return Z(I(a[0]),I(a[1]))
def save(f,d):Path(f).write_text(json.dumps(d,sort_keys=True,ensure_ascii=False,indent=2)+'\n')
def read(f):return json.loads(Path(f).read_text())
def sha(f):
    with Path(f).open('rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()
def theta(p,m):
    a=h*iv.sqrt(m*m+6400*iv.sin(p/2)**2)/2
    return 2*iv.atan2(a,iv.sqrt(1-a*a))
def G3(row):return I([str(row[0]),str(row[1])])+err(I('1e-15')*max(map(lambda a:I(abs(a)),row)))
@lru_cache(None)
def collar():
    x=[I('2240.5')+j for j in range(241)]
    l=[(v-I('.5'))**2/(v*v+I(1)/12) for v in x]
    r=[(v+I('.5'))**2/(v*v+I(1)/12) for v in x]
    return x,l,r
def lector(z,e):
    x,l,r=collar()
    out=[]
    for rr,L,R,scale in [(range(160),l,r,x[0]/(x[0]-1)),(range(239,159,-1),r,l,x[239]/x[240])]:
        prev=z*scale;act=Z(1,0)
        for j in rr:
            prev,act=act,((L[j]+R[j]-e)*act-L[j]*prev)/R[j]
        out.append(prev/act)
    a,b=out;D=1-a*b
    big(abs(D),'1e-5')
    return a,b,D
@lru_cache(None)
def kappa():

    # La raíz se encierra a partir de la misma recurrencia por los signos de D.
    x,l,r0=collar()
    def value(t):
        ans=[]
        e=-(1-t)**2/t
        for rr,L,R,g in [(range(160),l,r0,x[0]/(x[0]-1)),(range(239,159,-1),r0,l,x[239]/x[240])]:
            prev=t*g;act=I(1)
            for j in rr:prev,act=act,((L[j]+R[j]-e)*act-L[j]*prev)/R[j]
            ans.append(prev/act)
        return ans[0],1-ans[0]*ans[1]
    # Bisección con puntos, evaluar intervalo ancho por la cota de derivada de K1.
    t=I('0.99999999999804903141962190638855')
    width=I('1e-28')
    a,d=value(t-width);b,f=value(t+width)
    assert hi(d*f)<0
    return value(t)[0]+err(10*width)
def recurrence(z,e,J,n):
    # F_{J+l}=z^l P(J/(J+l)), mas el resto de Volterra.
    # Se anulan los términos de grado 2 a n+1 de la ecuación, algebraicamente.
    inv=I(1)/J
    a=[I(0),I(0),e/6*inv**2]+[-(2-e/3)/4*I('-.5')**(k-3)*inv**k for k in range(3,n+2)]
    d=[I(0)]*3+[I('.5')*I('-1.5')**(k-3)*inv**k for k in range(3,n+2)]
    co=[Z(1,0)];forward=[Z(1,0)]
    zi=conj(z)
    for t in range(2,n+2):
        g=sum(((zi+(-1)**(t-r)*z)*co[r]*math.comb(t-1,r-1)*inv**(t-r) for r in range(1,t-1)),Z(0,0))
        g-=sum(a[k]*co[t-k] for k in range(2,t+1))
        g-=z*sum((d[k]*forward[t-k] for k in range(3,t+1)),Z(0,0))
        co.append(-g*J/((t-1)*(zi-z)))
        forward.append(sum(co[r]*math.comb(t-2,r-1)*(-inv)**(t-1-r) for r in range(1,t)))
    # R(t) analítico en |t|<=1000. Los argumentos de P son <=1016.
    R=I(1000)
    big(I(J),63999)
    H=6*sum(abs(v)*1016**k for k,v in enumerate(co))
    s=z.imag
    big(s,'.0099')
    v0=iv.exp((e/(6*J)+I(1)/(2*J**2))/s)
    small(v0,'1.001')
    delta=H*J*v0/((1-1/R)*R**(n+2)*(n+1)*s)
    small(delta,'1e-32')
    base=sum(co);next_=z*sum(v*(I(J)/(J+1))**k for k,v in enumerate(co))
    big(abs(base),'.98')
    return co,ball(base,delta),ball(next_,delta),delta
def geometric(co,q,J,s,n):
    # Intercambio con Gamma(k,1) para cada potencia positiva. Taylor del cociente.
    w=[q/(1-q)]
    for k in range(1,n):
        w.append(-sum(w[k-b]/math.factorial(b) for b in range(1,k+1))/(1-q))
    ans=co[0]*w[0];ed=I(0)
    for k in range(1,len(co)):
        fac=I(1)
        for b in range(n):
            ans+=co[k]*w[b]*fac
            fac=fac*(k+b)/J
        ed+=abs(co[k])*fac*4/s*(2/s)**n
    return ball(ans,ed),ed
def borde(z,e,J,modos,grado=18):
    co,B,F1,d=recurrence(z,e,J,grado)
    tail=[Z(0,0),Z(0,0)]
    terr=I(0)
    for row in modos:
        rho,n,cL,cR,l,r,L,R=row
        amp=(cR*r*rho/(I('2479.5')*n)-cL*l*rho**4721/(I('2240.5')*n))*rho**(J-2480)
        gt,er=geometric(co,z*rho,J,z.imag,grado+8)
        correction=d/(1-abs(rho))
        terr+=abs(amp)*(er+correction)*I('1.001')
        for k,v in enumerate([L,R]):
            tail[k]-=v*amp*ball(gt,correction)
    small(terr,'1e-30')
    return [F1/B,tail[0]/B,tail[1]/B],d,terr
def descomp(m):return ('Phi',1) if m==1 else ('chi',I('.5'))
if __name__=='__main__':
    print(kappa())
