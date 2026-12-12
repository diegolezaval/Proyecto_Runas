"""Controles independientes de álgebra FV, reloj y núcleo de pares."""
from fractions import Fraction as F
from math import factorial
import json,sys
import mpmath as mp
from celdas import tiempos
mp.mp.dps=134; P=mp.mpf
def fv():
    count=0
    for z in (F(99,100),F(-9,10),F(9,10),F(-1)):
        e=2-z-1/z
        q=[F(1)]; U=[F(1,2)]; acc=F(0)
        W=(1+1/z)/2
        for j in range(300):
            x=F(2*j+1,2)
            # Matriz física: masa w_j y áreas de cara j^2.
            acc+=(x*x+F(1,12))*q[-1]
            q.append(q[-1]-e*acc/(j+1)**2)
            U.append((x+1)*q[-1])
            w=z**j*(U[-1]-z*U[-2])
            if j==0:
                assert q[1]==1-e/3 and w==W
                if z==-1:assert q[1]==F(-1,3)
            else:
                E=U[j+1]-(2-e)*U[j]+U[j-1]
                a=-e*q[j]/(12*x)-(q[j+1]-2*q[j]+q[j-1])/(4*x)
                b=(e/(6*j*j)+e/(12*j*j*x)-1/(2*j*j*x*(x+1)))*U[j]+(U[j+1]-U[j])/(j*j*(2*j+3))
                assert E==a==b and w-W==z**j*E
                count+=1
            W=w
    return count
def kernel():
    err=P(0); count=0
    for lam,q in ((P(0),1),(P('6e-18'),32)):
        for mu in map(P,('0','3e-22','-6.2e-15','.12825','-.201')):
            n=900003
            x=tiempos(n,q,lam,mu);y=tiempos(n+71,q,lam,mu)
            for (a,b),(w,m) in x.items():
                r=[mp.exp((mp.j*mu-lam)*i)*sum((lam*i)**j/factorial(j) for j in range(q))/((i+a)**2*(i+b)**2) for i in range(n,n+71)]
                for k,v in enumerate((w,m)):
                    term=[z*(n+i)**k for i,z in enumerate(r)]
                    delta=abs(v-y[a,b][k]-sum(term))/sum(map(abs,term))
                    count+=1;err=max(err,delta)
    assert err<P('1e-65')
    return count,mp.nstr(err,10)
def log_control():
    # Beta de segunda especie por regla independiente, u=t²/(1-t²),
    # no se usa la serie de logint en la integral.
    f=P('1.95096858037809361145e-12')
    h=P('.001');mass=P(100)
    th=2*mp.asin(h*mass/2);w=mp.sin(th)/h
    delta=P('.8')/w*f*f
    q=32;B=mp.beta(P('.5'),q);b=q+P('.5')
    out={}
    for l in map(P,('2e-21','6e-18','1e-13')):
        f=lambda t:2*(1-t*t)**(q-1)*mp.log(1-mp.j*l*t*t/(delta*(1-t*t)))/B
        a=mp.sqrt(delta/l)
        v=mp.quad(f,[0,a/8,a,a*8,P('.05'),P('.2'),P('.75'),1])
        z=mp.j*delta/l
        vc=mp.log(l/delta)-2*mp.log(2)-sum(1/P(j) for j in range(1,q))-mp.j*mp.pi/2+2*mp.pi*mp.sqrt(z)*(1+b*z/3)/B-2*q*z
        er=abs(vc-v);rad=P(2)*q*(q+1)*abs(z)**2/3
        assert er<rad
        out[mp.nstr(l,5)]=dict(integral=[mp.nstr(v.real,25),mp.nstr(v.imag,25)],radio=mp.nstr(rad,15),error_radio=mp.nstr(er/rad,10))
    return out
def green_scale():
    # (1-e^-t)(1-z²e^-t)/(ze^-t)
    # =4 sinh(t/2) sinh(t/2∓ip), en ambas hojas. Por tanto
    # |K|<=1/(2t |sin(Re p)|), incluso con Im p distinto de cero.
    # En el disco |p-u|<=sin(u)/8, seno es 1-Lipschitz.
    U=P('3.2e-6'); low=2-U*U/3
    high=P(7)/4
    assert high>P('1.74') and low>P('1.999')
    err=P(0)
    for v in (P(0),P('.002'),P('.11')):
        for u in map(P,('1e-6','.03','.85','1.57','3.14')):
            for sign in (1,-1):
                p=u+mp.j*v
                z=mp.exp(sign*mp.j*p)
                for t in map(P,('1e-9','.01','1','15')):
                    x=-mp.expm1(-t)*(1-z*z*mp.exp(-t))/(z*mp.exp(-t))
                    y=4*mp.sinh(t/2)*mp.sinh(t/2-sign*mp.j*p)
                    err=max(err,abs(x-y))
    assert err<P('1e-110')
    return dict(constante_cuena=mp.nstr(low,24),constante_disco=str(high),error_identidad=mp.nstr(err,10))
def alias():
    # Una malla mínima: exactamente la misma densidad por el código
    # independiente de saltos de pendiente y la suma agrupada.
    import numpy as np
    from scipy.fft import fft
    from cuadricula import infinite
    from celdas import integrar
    K=257;v=np.zeros((2,2,K),complex);res={}
    for s in (-1,1):
        v[0,0,s]=s*.00017+.0003j; v[0,1,s]=s*.00019+.00034j
        v[1,0,s]=s*.00017+.00033j; v[1,1,s]=s*.00019+.000349j
    a=[(2*mp.pi*j/K,*(mp.mpc(v[p,f,j]) for p in (0,1) for f in (1,0))) for j in range(-2,3)]
    both=integrar([a],'Phi',sector='todo')
    mat=fft(v*(2*np.pi/K),axis=-1,workers=1)
    got,rad=infinite(mat,K,'Phi')
    for i,lab in enumerate(('E','Q','M')):
        want=float(both[i]);err=abs(want-got[2,i])
        assert err<1e-9*abs(want)+1e-28, (i,want,got[2,i])
        res[lab]=dict(celdas=mp.nstr(both[i],19),abs_error=err)
    return res
if __name__=='__main__':
    out=dict(recurrencias_racionales=fv(),nucleo=kernel(),beta=log_control(),suma_alias=alias(),
             constante_fuera_de_escala_green=green_scale())
    open(sys.argv[1],'w').write(json.dumps(out,indent=2,sort_keys=True)+'\n')
