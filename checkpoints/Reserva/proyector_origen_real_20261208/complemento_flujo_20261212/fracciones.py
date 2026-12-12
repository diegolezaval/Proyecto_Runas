"""Exact independent test of clipped arbitrary time cuts, beyond s fixed."""
from fractions import Fraction as F
import json,sys
from pathlib import Path
h=F(1,1000);g=F('1.0007293868315200391');v=F('312.63334038775610758')
c=F('63.209155810178025')
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(c,a):return tuple(c*x for x in a)
def sub(a,b):return add(a,mul(-1,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def wedge(a,b):return a[0]*b[1]-a[1]*b[0]
def integrate(f,a,b):
    # Exact Simpson 3/8: polynomial degree <= 3 on each segment.
    z=b-a
    return z*(f(a)+3*f(a+z/3)+3*f(a+2*z/3)+f(b))/8
def trial(seed,low,high):
 def arr(k):return [(F(((i*i*(seed+2)+3*i+k)%17)-8,11+i),F(((i*i*i+k*i+seed)%19)-9,12+i)) for i in range(26)]
 r,l=arr(2),arr(7)
 def prep(s):
    R=[add(mul(1-s,a),mul(s,b)) for a,b in zip(r,r[1:])]
    L=[add(mul(1-s,a),mul(s,b)) for a,b in zip(l,l[1:])]
    U=[sub(a,b) for a,b in zip(R,L)];W=[add(a,b) for a,b in zip(R,L)]
    δ=lambda x,n:mul(1/(2*h),sub(x[n+1],x[n-1]))
    d={n:sub(L[n],add(mul(g,R[n]),mul(v,add(sub(R[n-1],R[n]),sub(R[n+1],R[n]))))) for n in range(1,len(R)-1)}
    P=[(1-g)*dot(a,b)-dot(x,y)/2-v*dot(sub(b,a),sub(b,a)) for a,b,x,y in zip(R,R[1:],U,U[1:])]
    J=[v*wedge(b,a) for a,b in zip(R,R[1:])]
    ell=[900-c+h*(n+s) for n in range(len(R))]
    raw=[None]+[(h*dot(U[n],δ(W,n)),h*wedge(L[n],R[n]),h*ell[n]*dot(U[n],δ(W,n))) for n in d]
    resid=[None]+[(-2*h*dot(d[n],δ(R,n)),h*wedge(d[n],R[n])) for n in d]
    return P,J,ell,raw,resid
 A=4;B=17
 direct=[sum(integrate(lambda s:prep(s)[3][n][f],low if n==A else F(0),high if n==B else F(1))
             for n in range(A,B+1)) for f in range(3)]
 def grouped(s,a,b,f):
    P,J,ell,raw,res=prep(s)
    if f==0:return P[b]-P[a-1]+sum(res[n][0] for n in range(a,b+1))
    if f==1:return h*(J[b]-J[a-1])+sum(res[n][1] for n in range(a,b+1))
    edge=ell[b]*P[b]-ell[a]*P[a-1]
    inn=-sum((ell[n+1]-ell[n])*P[n] for n in range(a,b))
    return edge+inn+sum(ell[n]*res[n][0] for n in range(a,b+1))
 knots=sorted({F(0),low,high,F(1)})
 for f in range(3):
    chk=F(0)
    for a,b in zip(knots,knots[1:]):
        m=(a+b)/2
        first=A if m>=low else A+1
        last=B if m<=high else B-1
        chk+=integrate(lambda s:grouped(s,first,last,f),a,b)
    assert chk==direct[f]
def main(out):
 cuts=[(F(1,9),F(7,11)),(F(7,11),F(1,9)),(F(0),F(5,7)),(F(3,11),F(1)),(F(3,8),F(3,8))]
 for seed in (2,5,7,13):
    for a,b in cuts:trial(seed,a,b)
 z=dict(ventanas_con_extremos_fraccionales=4*len(cuts),igualdades_exactas=12*len(cuts),
   calculo_directo='integrar cada muestra recortada; energía y carga cuadráticas, momento cúbico',
   contraste='primero agrupar los índices para cada fracción; sumar por partes con ambos bordes; integrar',valida_cota_espectral=False)
 out.write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]))
