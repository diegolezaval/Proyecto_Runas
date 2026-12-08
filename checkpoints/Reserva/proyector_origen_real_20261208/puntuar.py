import json
from pathlib import Path
from itertools import combinations
import numpy as np
from calibracion import t,face,integ
ROOT=Path('datos')
MAX=np.array([3.275e-9,4.30e-9,1.69e-6])
def read(f,k):
    with np.load(ROOT/f'{f}.npz') as z:return tuple(z[f'{k}_{i}'] for i in (0,1))
def ff(a): return face(*a)
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def cross(a,b):
    q,z=a;p,s=b
    def d1(v):return v[1:-1,1]-v[1:-1,0]
    from calibracion import dt,C
    def vs(v):return (v[2:]-v[:-2]).sum(1)/(2*dt)
    E=(vs(q).conj()*d1(p)+vs(p).conj()*d1(q)).real+.5*(vs(z).real*d1(s).real+vs(s).real*d1(z).real)
    Q=2*(q[1:-1,0].conj()*p[1:-1,1]+p[1:-1,0].conj()*q[1:-1,1]).imag
    return C*np.c_[E,Q]
def one(R,n):
    ident=f'{R}_{n}'
    p=read('lectura_'+ident,'p'); q=read('lectura_'+ident,'c')
    d,f,o,g=[read('verdad_'+ident,k) for k in ('direct','forced','ret','null')]
    total=read('visible_'+ident,'q')
    parts=[d,f,o]; crossings=[cross(a,b) for a,b in combinations(parts,2)]
    bal=ff(total)-sum(map(ff,parts))-sum(crossings)
    if n=='B':
        dp=read(f'lectura_{R}_U','p'); fp=read(f'lectura_{R}_V','p')
    else:dp=d;fp=f
    def integCut(a,cut):return integ(a,t[:len(a)+2],(0,cut))
    def items(cut):
        I=lambda a:integCut(a,cut)
        return dict(lectura=I(ff(p)),verdad=I(ff(add(d,f))),entrada_directa=I(ff(d)),entrada_desde_fuerza=I(ff(f)),
            fuga_oraculo_retorno=I(ff(g)),retorno=I(ff(o)),cruces=[I(z) for z in crossings],
            interferencia_leida=I(cross(dp,fp)),error_interferencia=I(cross(dp,fp))-I(cross(d,f)),
            error_lectura=I(ff(p))-I(ff(add(d,f))),
            cambio_prefijo=I(ff(p))-I(ff(q)) if cut==231 else np.zeros(3))
    return {'balance_puntual_max':np.max(abs(bal),axis=0),'residuo_proyeccion_pico_por_banda':json.loads((ROOT/f'operador_{ident}.json').read_text()),
            'cortes':{cut:items(cut) for cut in (231,240)}}
s={R:{n:one(R,n) for n in ('A','B')} for R in (160,240)}
for n in ('A','B'):
    for c in (231,240):
        a,b=[s[R][n]['cortes'][c] for R in (160,240)]
        err=abs(b['error_lectura'])+abs(b['verdad']-a['verdad'])+abs(b['lectura']-a['lectura'])+abs(b['cambio_prefijo'])
        cross_err=abs(b['error_interferencia'])+abs(b['cruces'][0]-a['cruces'][0])+abs(b['interferencia_leida']-a['interferencia_leida'])
        b.update(error_con_contraste=err,error_cruce_con_contraste=cross_err,
            pasa=bool(np.all(err<=MAX) and np.all(cross_err<=MAX)))
print(json.dumps(s,indent=2,sort_keys=True,default=lambda a:a.tolist(),allow_nan=False))
