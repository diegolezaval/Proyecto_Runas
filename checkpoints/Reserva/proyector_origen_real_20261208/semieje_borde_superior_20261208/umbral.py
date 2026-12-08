"""Prolongaciones auxiliares completas a lambda=6400 por dos cálculos."""
import mpmath as mp
from mpmath import iv
from fractions import Fraction as Q
import numpy as np
mp.mp.dps=120; iv.dps=102
I=iv.mpf; J=iv.mpc
beta=iv.sqrt(I(5)/12); s=J(I('-.5'),beta); a=1+s
def ep(v):return tuple(mp.mpf(t) for t in v._mpi_)
def upper(x):return max(map(abs,ep(x)))
def enc(x):
 l,r=ep(x); z=mp.mpf('1e-82')*max(1,abs(l),abs(r))
 return [mp.nstr(l-z,89), mp.nstr(r+z,89)]
def sym(v):return I([-v,v])
def fromq(v):return I(v.numerator)/v.denominator
def recur(n,exact=False):
 # Direct FV recurrence, with p_j=j^2(y_j-y_(j-1)).
 y=[Q(1) if exact else I(1)];p=Q(0) if exact else I(0);c=Q(2,3) if exact else I(2)/3
 for j in range(n):
  p-=c*y[-1]; y.append(y[-1]+p/(j+1)**2)
 return y
def series(z,which,n=350):
 # Two hypergeometric series (Pfaff and connection) have |c_(i+1)/c_i|<1.
 if which=='pfaff':
  coeff=lambda i:(i*i+i+I(2)/3)/(i+1)**2
  cj=I(1)
 else:
  coeff=lambda i:(i+a)**2/((i+2*a)*(i+1))
  cj=J(1)
 zpow=I(1); f=cj; d=cj*0
 for i in range(1,n+1):
  cj*=coeff(i-1); d+=i*cj*zpow;zpow*=z;f+=cj*zpow
 v=upper(abs(cj)); tail=v*upper(zpow*z/(1-z))
 dv=v*upper(zpow*((n+1)/(1-z)+z/(1-z)**2))
 return (f+sym(tail),d+sym(dv)) if which=='pfaff' else (f+J(sym(tail),sym(tail)),d+J(sym(dv),sym(dv)))
def pfaff(z):
 t=z/(z-1); H,Hp=series(t,'pfaff')
 return H/(1-z), H/(1-z)**2-Hp/(1-z)**3
def direct_half(y):
 z=I('.5');f=I(0);d=I(0)
 for j in range(len(y)-1,-1,-1):
  d=d*z+f;f=f*z+y[j]
 # From recurrence |y_j|<=j+1; majorize the ordinary series tails.
 n=len(y); err=upper(z**n*((n+1)/(1-z)+z/(1-z)**2))
 erd=upper(z**(n-1)*(n*(n+1)/(1-z)+(2*n+1)*z/(1-z)**2+z*(1+z)/(1-z)**3))
 return f+sym(err),d+sym(erd)
def conn_basis(z):
 w=1-z; G,Gp=series(w,'conn',800)
 W=iv.exp(s*iv.ln(w))
 return W*G,-W*(s/w*G+Gp)
def fun_pos(z,y):
 # Match two real equations at z=1/2; avoids an unverified complex Gamma call.
 f,d=direct_half(y[:351]);b,db=conn_basis(I('.5'))
 det=b.imag*db.real-b.real*db.imag
 assert ep(det)[0]*ep(det)[1]>0
 C=J(((-f*db.imag+d*b.imag))/(2*det),(b.real*d-db.real*f)/(2*det))
 wz,dz=conn_basis(z)
 return 2*(C*wz).real, 2*(C*dz).real
def euler(z):
 # Independent use of exact rational FV coefficients and Euler transform.
 # Transformed coefficients are finite differences of y. Their positive
 # ratio (n²+n+2/3)/(n+1)² follows by transforming the recurrence.
 table=recur(210,True); cf=[]
 while table:
  cf.append(table[0]);table=[k-j for j,k in zip(table,table[1:])]
 cf=[c*(-1)**j for j,c in enumerate(cf)]
 assert all(0<c<=1 for c in cf)
 t=z/(z-1); F=I(0); G=I(0)
 for c in cf[::-1]:
  G=t*G+F;F=t*F+fromq(c)
 n=len(cf)
 F+=sym(upper(t**n/(1-t)));G+=sym(upper(t**(n-1)*(n/(1-t)+t/(1-t)**2)))
 return F/(1-z),F/(1-z)**2-G/(1-z)**3
def prefix(z,y,jmax,fac=0):
 # fac=0 for weighted r q; all arithmetic in closed intervals.
 S=I(0)
 for j in range(jmax-1,-1,-1):S=z*S+(j+I('.5'))*y[j]
 return S
def report(modes):
 mp.mp.dps=120;iv.dps=102
 y=recur(2480)
 zz=I('-.9999999999980490')
 out={}
 for label,calc in [('FV_Euler_racional',euler),('hipergeometrica_Pfaff',pfaff)]:
  f,d=calc(zz);out[label]=enc(zz*d+f/2-prefix(zz,y,2480))
 a,b=out.values(); assert max(mp.mpf(a[0]),mp.mpf(b[0]))<=min(mp.mpf(a[1]),mp.mpf(b[1]))
 assert abs(mp.mpf(a[0])-mp.mpf('17.4198525856'))<mp.mpf('5e-11')
 # Check the connection at an independent, well-conditioned positive z
 # against the original coefficient series (no matching at this second point).
 z=I('.25'); b,db=fun_pos(z,y);d=I(0);f=I(0)
 for j in range(300,-1,-1):d=d*z+f;f=f*z+y[j]
 assert abs(mp.mpf((b-f).mid._mpi_[0]))<mp.mpf('1e-70')
 assert abs(mp.mpf((db-d).mid._mpi_[0]))<mp.mpf('1e-70')
 h=I(1)/40
 detail={}
 def exact(t):return I(float(t))
 for n,b in enumerate(modes):
  rho=exact(b['rho']);zt=-rho
  fun=pfaff if ep(zt)[1]<0 else lambda z:fun_pos(z,y)
  F,Fp=fun(zt);f=zt*Fp+F/2
  Sr=f-prefix(zt,y,2480)
  l=h*exact(b['tip'][0])*exact(b['vec'][0])/((2240+I('.5'))*h)
  r=h*exact(b['tip'][1])*exact(b['vec'][-1])/((2479+I('.5'))*h)
  # zt=-rho already includes the alternating regular solution.
  Sl=I(0)
  for j in range(2239,-1,-1):Sl=(-1/rho)*Sl+(j+I('.5'))*y[j]
  cL=l*rho**2240*Sl
  cR=r*rho**(-2479)*Sr
  cI=-l*rho**2241*f
  cC=sum(exact(w)*exact(v)*((-1)**j)*y[2240+j] for j,(w,v) in enumerate(zip(b['weights'],b['vec'])))
  nrm=exact(b['norm'])
  val=(cL+cR+cI+cC)/nrm
  detail[str(n)]={"rho64":float(b['rho']),"cola_geom_j2480":enc(Sr),
   "ext_izquierdo":enc(cL/nrm),"ext_derecho":enc(cR/nrm),"resta_impar":enc(cI/nrm),"collar":enc(cC/nrm),
   "solapamiento_geom_congelado":enc(val)}
 return {"control_suma":out,"prolongaciones":detail}
