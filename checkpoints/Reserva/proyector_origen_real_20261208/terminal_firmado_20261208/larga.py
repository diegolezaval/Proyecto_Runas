"""Signed, untruncated long projector tails across the complete terminal arc."""
import mpmath as mp
from mpmath import iv
I=iv.mpf
mp.mp.dps=90;iv.dps=83
R=I('1e-8')
K=I('1e-6')
X=I([0,'1e-12'])
P=7
def lo(a):return mp.mpf(a._mpi_[0])
def hi(a):return mp.mpf(a._mpi_[1])
def mag(a):return max(abs(lo(a)),abs(hi(a)))
def B(v):return I([-v,v])
def show(a):return [mp.nstr(lo(a)-mp.mpf('1e-66'),72),mp.nstr(hi(a)+mp.mpf('1e-66'),72)]
def jet(z,y0,p0):
 t=z/(z-1)
 assert lo(t)>0 and hi(t)<mp.mpf('.5001')
 zero=[I(0)]*(P+1)
 c=zero.copy();c[0]=I(y0); c1=zero.copy();c2=zero.copy()
 H=zero.copy();Hd=zero.copy();tp=I(1)
 for n in range(361):
  for j in range(P+1):
   H[j]+=tp*c[j]
   Hd[j]+=n*tp/t*c[j]
  new=zero.copy()
  for j in range(P+1):
   new[j]=((I(n*n+n)+I(2)/3)*c[j]-(p0 if not j else 0))
   if j:new[j]+=(I(n*n+n)+I(1)/3)*c[j-1]-2*n*n*c1[j-1]+n*(n-1)*c2[j-1]
   new[j]/=(n+1)**2
  c2,c1,c=c1,c,new
  tp*=t
 # Analytic e-radius R: |c_n(e)| <= 4*(1+4R)^n. Cauchy in e.
 r=I('1.00000004')*t
 lag=4*r**361/(1-r)
 lagD=4*r**361/t*(361/(1-r)+r/(1-r)**2)
 full=[]
 for j in range(P+1):
  H[j]+=B(hi(lag/R**j));Hd[j]+=B(hi(lagD/R**j))
  # Y=(1-t) H, Y'= (1-z)^(-2)H -(1-z)^(-3) H'.
  full.append(z*((1-t)**2*H[j]-(1-t)**3*Hd[j])+(1-t)*H[j]/2)
 f=zero.copy();cur=zero.copy();fl=zero.copy();cur[0]=I(y0);fl[0]=I(p0)
 yp=[cur.copy()]
 for j in range(2479):
  new=fl.copy()
  for l in range(P+1):
   new[l]-=I(2)/3*cur[l]
   if l:new[l]-=(I(j*j+j)+I(1)/3)*cur[l-1]
  cur=[cur[l]+new[l]/((j+1)**2) for l in range(P+1)];fl=new;yp.append(cur.copy())
 for j in range(2479,-1,-1):
  f=[z*f[l]+(I(j)+I('.5'))*yp[j][l] for l in range(P+1)]
 return full,[a-b for a,b in zip(full,f)]
def ev(c,cap=I('1e9')):
 x=X;d=I(0); y=I(0)
 for a in c[::-1]:d=d*x+y;y=y*x+a
 q=I('1e-4');r=cap*q**(P+1)/(1-q)
 dr=cap/R*q**P*((P+1)/(1-q)+q/(1-q)**2)
 return y+B(hi(r)),I([0,'2e-12'])*(d+B(hi(dr)))
def tails(rho):
 Rg,rg=jet(-rho,1,0);Sg,sg=jet(-rho,0,1)
 return tuple(map(ev,(Rg,rg,Sg,sg)))
