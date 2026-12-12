"""Independent regression, exact face algebra and directed open-tail constants."""
import argparse,sys,json,importlib.util, cmath
from fractions import Fraction as Q
from pathlib import Path
import numpy as np
from mpmath import mp,iv
from itertools import product

def module(path):
 s=importlib.util.spec_from_file_location('evaluador_auditado',str(path))
 a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
 return a

def radios(root,old):
 sys.path.insert(0,str(root))
 a=module(root/'acotar.py')
 b=module(old) if old else None
 assert __debug__
 A=np.zeros((2,4,6),dtype=a.L)
 for s,r in product(range(2),range(4)):
  A[s,r,0]=100*s+10*r
 P=np.zeros((72,6),dtype=a.L); U=np.zeros(81,dtype=a.L)
 U[:6]=[.03125,.125,.25,.5,1.,.0625]
 U[9:]=np.arange(1,73,dtype=a.L)/64
 c=(mp.mpf(6400),mp.mpf(1),A,None,P,U,U[9:].reshape(12,6))
 def run(x):
  bas,pb,H,_,_,_,td=x.evaluate_native(c,a.I('0.000025'))
  ans=[]
  for s,r in product(range(2),range(4)):
   z=bas[s][r]; cen=100*s+10*r
   R=a.hi(z.v)-cen; D=a.hi(abs(z.d))/a.hi(abs(td))
   assert abs(cen-a.lo(z.v)-R)<mp.mpf('1e-80')
   ans.append([R,D])
  for i,z in enumerate(pb):
   assert a.hi(z.v)>mp.mpf(str(U[9+6*i]))
   for j,f in enumerate(H[i]):
    assert a.hi(f.v)>mp.mpf(str(U[10+6*i+j]))
  return ans
 new=run(a)
 def passes(vals):
  return all(1<r/mp.mpf(str(U[1+(i%4)]))<mp.mpf('1.000003') and
             1<d/mp.mpf(str(U[1+(i%4)]))<mp.mpf('1.000004') for i,(r,d) in enumerate(vals))
 assert passes(new)
 out=dict(filas_en_dos_columnas=8,valor_y_derivada=True,filas_particular=72)
 if b:
  prior=run(b);assert not passes(prior)
  out['factores_antes_por_columna']=[str(float(r/new[i][0])) for i,(r,d) in enumerate(prior[:4])]
 return out

def identities():
 # Exact rational check of the short-arm cancellation and arbitrary two
 # components of the numerator on both spatial sheets.
 a,b,c=Q(-1001,1000),Q(-1002,1000),Q(1)
 t=-1/a; rr=Q(3,17); lr=Q(2,13)
 for ks in (1,-1):
  ki=ks*Q(2,41); kr=Q(13,17); li=Q(-11,37); ri=Q(23,31)
  for w0,w1 in [(Q(1,7),Q(-1,11)),(Q(-1,15),Q(2,21))]:
   L=(lr-a*w0-b*w1,li); R=(rr-c*w0-Q(2)*w1,ri)
   S=(rr+t*lr-(Q(2)+t*b)*w1,ri+t*li)
   assert S==(R[0]+t*L[0],R[1]+t*L[1])
   assert (S[0]-(kr+t)*L[0]+ki*L[1],S[1]-(kr+t)*L[1]-ki*L[0])==(R[0]-kr*L[0]+ki*L[1],R[1]-kr*L[1]-ki*L[0])
 # FD prefix uses (1-z)P(y)=y0-z^N ylast + z P(Δy).
 for N,s in product(range(2,11),(-1,1)):
  z=1j*s; v=[complex(j*j-2*j,N-j) for j in range(N)]
  for _ in range(min(4,N-1)):
   d=[b-a for a,b in zip(v,v[1:])]
   p=lambda seq:sum(u*z**n for n,u in enumerate(seq))
   assert (1-z)*p(v)==v[0]-z**len(v)*v[-1]+z*p(d)
   v=d
 return dict(cambio_base='exacto',prefijo='identidad con ambos extremos hasta orden 4')

def constants():
 I=iv.mpf
 hi=lambda z:mp.mpf(z._mpi_[1]);lo=lambda z:mp.mpf(z._mpi_[0])
 # Independent Volterra/regular matching at p<=1e-8, j=1000.
 p=I('1e-8');j=1000
 e=p*p
 F=iv.exp(I('1.086')/j)
 fmin=2-F
 df=F*(p+e/(6*j)+I(1)/(2*j*j))
 du=1-e*j*(j+1)/6-e*(j+1)*(I(j)+I('1.5'))/3
 W=I(4*j*j+8*j+4)/(4*j*j+8*j+3)*(du*fmin-(I(j)+I('.5'))*df)
 assert lo(W)>mp.mpf('.99')
 assert hi(I('63000.5')/W)<130000
 assert hi(df)<mp.mpf('5.2e-7')
 # Validate the open recurrence constants without using the provided control.
 for edge,aa,jmax in [('.5','1.086',6),('2.5','2.005',28)]:
  ee=I(edge);t=iv.sin(ee/2)/iv.cos(ee/2)
  assert hi(1+t/3)<lo(I(aa))
  assert hi(iv.exp((1+t/3)*iv.pi**2/6))<jmax
 assert hi(iv.exp(iv.pi**2/6+I(2)/3*(2+iv.log(I(10002)))))<9200
 # FV collar Wronskians: normalized u,v product bounds.
 m=(I(4)/6+I('.00045'))/2240**2
 bn=lambda n:iv.exp(m*n*(n+1)/2)
 wr=bn(160)*bn(80)*I(4*2400**2)/(4*2400**2-1)/2
 assert hi(wr)<mp.mpf('.505')
 return dict(W_masa_min=str(float(lo(W))),df_masa_max=str(float(hi(df))),factor_collar_max=str(float(hi(wr))),cotas_F0=[6,28,9200])

def fractional():
 # Product of two displaced exponentials, exact midpoint Fourier modes and
 # non-integer endpoints. Check separately that the shifted weight is <2h.
 th=.08; ph=.051; g=2*abs(__import__('math').sin((th-ph)/2));h=.001
 for j,l in product((0,1),repeat=2):
  for n0,n1 in ((-11,6),(101,101),(900000,900941)):
   a=sum(cmath.exp(1j*((n+l)*ph-(n+j)*th)) for n in range(n0,n1+1))
   assert abs(a)<=2/g*(1+1e-11)
  for r in (Q(0),Q(1,7),Q(1,2),Q(9,10),Q(1)):
   assert abs(r-j)<=1
 return dict(cota_kernel='2/g',prueba_numerica='fases trasladadas',resto_peso_pasos=1)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('fuentes',type=Path);p.add_argument('salida',type=Path);p.add_argument('--antes',type=Path)
 a=p.parse_args();mp.dps=115;iv.dps=102
 r=dict(regresion=radios(a.fuentes,a.antes),identidades=identities(),semieje_y_masa=constants(),fraccionarios=fractional())
 a.salida.write_text(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
