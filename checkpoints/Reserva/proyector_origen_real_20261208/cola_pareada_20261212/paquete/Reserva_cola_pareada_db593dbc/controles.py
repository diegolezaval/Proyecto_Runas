"""Controles locales de la prolongación compleja y de la resta con el reloj de cada pulso."""
import json,sys
from pathlib import Path
import mpmath as mp
mp.mp.dps=90
M=mp.mpf
i=mp.j
def transferencia():
    n=0
    for k in [M('.0000007'),M('.0000009'),M('.01'),M('.64')]:
        for j in [1,2,29,2400,63000,13000000]:
            def mu(t):return 1+1/(12*(M(t)+M('.5'))**2)
            a=1/mp.sqrt(1-1/(3*M(j)**2)+1/(9*M(j)**4))
            aj=(M(j)**2)/(M(j)**2-M('.25'))
            c=mp.cos(k)-1/(2*(3*M(j)**2+3*j+1))
            b=2+M('.5')/(j+M('.5'))**2
            assert abs(2*c-(4*mp.cos(k/2)**2-b/mu(j)))<M('1e-85')
            assert abs(a-aj/mp.sqrt(mu(j)*mu(j-1)))<M('1e-85')
            X=mp.mpc('1.28','-.7');Y=mp.mpc('.25','.24')
            def T(x,y):return abs(x)**2+abs(y-c*x)**2/(a*a-c*c)
            assert abs(T(X,Y)-T((2*c*X-Y)/a,a*X))<M('1e-72')
            n+=1
    return n
def laplace():
    # Primer iterado de la serie de Volterra. Evaluar los tres índices por separado.
    res=[];mp.mp.dps=70
    for p,J in [(mp.mpc('4e-9','-4e-9'),12500000),(mp.mpc('1.7','-5e-8'),64000),
            (mp.pi-mp.mpc('7e-7','3.5e-10'),14285715)]:
        for sign in (-1,1):
            e=4*mp.sin(p/2)**2;z=mp.exp(i*sign*p)
            def fun(v):
                t=v/J
                f=lambda c:(c*t+mp.expm1(-c*t))/c**2
                a=e*t/6-(2-e/3)*f(M('.5'))/4
                d=f(M('1.5'))/2
                return z*mp.exp(-t)/(-mp.expm1(-t)*(-mp.expm1(2*i*sign*p-t)))*(a+z*d)
            def vj(g):
                return mp.quad(lambda v:mp.exp(-v*(1+M(g)/J))*fun(v)/J,[0,M('.01'),1,10,60,200])
            v,w,x=map(vj,(-1,0,1))
            f=v/z-2*mp.cos(p)*w+z*x
            y=M(J)
            b=e/(6*y*y)-(2-e/3)/(4*y**2*(y+M('.5')))+z/(y**2*(2*y+3))
            err=abs((f-b)/b)
            assert err<M('1e-45')
            res.append(err)
    return len(res)
def alinear(dest):
    mp.mp.dps=80
    a=M('1.95096858037809361145e-12')
    d=M('.8')/mp.sqrt(9975)*a*a
    n=900000
    c=M('63209.155810178025')
    theta=2*mp.asin(M('.05'))
    val=2/mp.sqrt(mp.pi)*mp.quad(lambda v:mp.exp(-v*v)*mp.log(1-i*v*v/(d*n)),[0,mp.sqrt(d*n),1,mp.inf])
    G=4*mp.pi*60**2*40*mp.pi*M('.000001')*mp.sqrt(9975)
    P=mp.mpc('-2.73098e-10','3.2548e-11')
    def term(s):
        return -G*abs(1-s+s*mp.exp(-i*theta))**2*mp.re(P*(val-(c-s)/n))
    tabs=json.loads((dest/'RESTA.json').read_text())['resultados']
    result=[]
    for key,x in [('muestra',term(0)),('integrada',mp.quad(term,[0,1]))]:
        for t in tabs:
            lo,hi=map(M,t['modelo'][key]['referencia_total'])
            assert lo<x<hi
        result.append(mp.nstr(x,13))
    return result
if __name__=='__main__':
    dest=Path(sys.argv[1])
    r=dict(transferencias=transferencia(),ecuaciones_primer_iterado=laplace(),
           integral_del_modelo_sin_discretizacion=alinear(dest),validacion_de_cota_global=False)
    print(r)
    (dest/'CONTROLES.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
