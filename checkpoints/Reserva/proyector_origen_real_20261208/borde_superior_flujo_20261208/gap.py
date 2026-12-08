"""Certifica hueco del operador FV físico alrededor del polo artificial alto."""
import ctypes as ct
import subprocess
import tempfile
from pathlib import Path
import mpmath as mp
from mpmath import iv
D=Path(__file__).resolve().parent
I=iv.mpf
def edges(t):return [mp.mpf(x) for x in t._mpi_]
def mk(x):return mp.nstr(x,72).encode()
def gain(rho):
 h=I(1)/40
 x=[60+(j-160+I(1)/2)*h for j in range(241)]
 l=[(z-h/2)**2/(h*h*(z*z+h*h/12)) for z in x]
 r=[(z+h/2)**2/(h*h*(z*z+h*h/12)) for z in x]
 s=-6400+(rho+1)**2/rho/h**2
 vals=[]
 for inds,li,ri,g in [(list(range(160)),l,r,x[0]/(x[0]-h)),(list(range(239,159,-1)),r,l,x[239]/x[240])]:
  a=inds[0];p=s+li[a]+ri[a]-li[a]*rho*g
  for i,j in zip(inds,inds[1:]):
   assert edges(p)[1]<0
   p=s+li[j]+ri[j]-li[j]*ri[i]/p
  assert edges(p)[1]<0
  vals.append(ri[j]/p)
 k1,k2=vals
 return k1,k2,1-k1*k2

def rigorous_gap(prev):
 with tempfile.TemporaryDirectory() as temp:
  so=Path(temp)/'sturm.so'
  subprocess.run(['cc','-O2','-fPIC','-shared','-ffp-contract=off',str(D/'sturm.c'),'-o',str(so),'-lquadmath','-lm'],check=True)
  f=ct.CDLL(str(so)).sturm; f.argtypes=[ct.c_int]+[ct.c_char_p]*4; f.restype=ct.c_int
  tests=[]
  for width in ('0.0000004','0.00000015','0.00000005','0.000000015'):
   ns=[]
   for n in (320000,480000):
    counts=[]; roots=[mp.mpf('-.9999856157203378397624676894357')+sign*mp.mpf(width) for sign in (-1,1)]
    for rr in roots:
     rho=I(rr); gap=I(1600)*(rho+1)**2/-rho; lam=6400+gap
     gl,gu,_=prev.boundary(rho,lam,n)
     # endpoints separately; monotone rank-one Schur perturbation.
     count=[f(n,*map(mk,edges(gap)),mk(g),mk(g)) for g in (gl,gu)]
     counts.append(count)
    ns.append(counts)
   tests.append({'semi_ancho_rho':width,'inercia_negativa_por_corte_y_R':[480000,320000][::-1],'conteos':ns})
   if min(x for a in ns for b in a for x in b)>=0 and len({x for a in ns for b in a for x in b})==1:
    d0=gain(I(roots[0]))[2]; d1=gain(I(roots[1]))[2]
    assert edges(d0)[1]<0<edges(d1)[0]
    g=min(-edges(d0)[1],edges(d1)[0])
    b1,b2,_=gain(I(-1))
    # Up to lambda=6400.001, rho remains < -0.9992.
    assert edges(-1600*I('.0008')**2/I('-.9992'))[0]>mp.mpf('.001')
    # K1, K2 negative and increasing on [-1,-.9992]; D strictly increasing.
    K1=edges(abs(b1))[1];K2=edges(abs(b2))[1]
    tm=(1+K1*K1)*(1+K2*K2)
    return {'ensayos':tests,'bracket_rho':list(map(str,roots)),
            'cota_inf_abs_D_espectro_puntual_hasta_6400_001':float(g*.999999999999),
            'cota_sup_norma_T':float(mp.sqrt(tm)/g*1.000000000001)}
  return {'ensayos':tests,'cota_sup_norma_T':None}
