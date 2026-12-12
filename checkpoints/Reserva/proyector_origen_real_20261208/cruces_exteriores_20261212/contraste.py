"""Contraste por aritmética racional. Evita restas de ángulos y no usa el integrador principal."""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import sys,json
def sqrt_up(x):
    d=10**46
    return F(isqrt((x.numerator*d*d)//x.denominator)+1,d)
def show(x):
    s=10**32
    return str((x.numerator*s+x.denominator-1)//x.denominator)+'e-32'
def load(f):return json.loads(f.read_text())
def main(repo,target):
    assert __debug__
    coef=load(repo/'checkpoints/Reserva/proyector_origen_real_20261208/cruces_banda_20261211/RESULTADO.json')['interior']
    ref=load(target/'RESULTADO.json'); checks={}
    for side,name in [('izquierda','RECINTOS.json'),('derecha','DERECHA.json')]:
        data=load(target/name);sums=[F(0),F(0)]
        # omega=sin(theta)/h. For k<=1e-4, lambda>=6400-1600e-8 by sin(x)<=x.
        for key,c in coef.items():
            p,f=key.split('/')
            m=1 if f=='Phi' else 100
            zlo=m*m+6400-F('0.000016');zhi=m*m+6400
            om_low=F('79.94') if m==1 else F('127.79')
            om_high=F('80.01') if m==1 else F('128.07')
            assert om_low**2<zlo*(1-F(zhi,4000000)) and om_high**2>zhi
            u=v=F(0)
            for r in data:
                a,b=map(F,r['k'])
                assert 0<a<b<=F('.0001')
                # |theta'| <= 1.6 k/omega_min. Use the full first cell, including the small overlap.
                w=F('.8')*(b*b-a*a)/om_low
                for sign in ['-1','+1']:
                    x,d=map(F,r['pulsos'][p][f+'_'+sign]['caps'])
                    u+=w*(F('2.000436625')*x+d)**2
                    v+=w*(om_high*(F('.000436625')*x+d))**2
            U,V=[sqrt_up(F('.006284')*z) for z in (u,v)]
            mainrow=ref[side]['puente_por_campo'][key]
            assert U>=F(mainrow['L_U']) and V>=F(mainrow['L_V'])
            alpha,beta=map(F,c['coef_temporal'])
            sums[0]+=alpha*V;sums[1]+=beta*U
        nominal=F(ref[side]['puente_por_pulso']['ambos']['M_total'])
        assert nominal<=sum(sums)<F('1.05')*nominal
        checks[side]=dict(M_B_R=show(sums[0]),M_R_B=show(sums[1]),M_total=show(sum(sums)))
    (target/'CONTRASTE.json').write_text(json.dumps(checks,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
