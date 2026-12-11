"""Scalar pivot disks and first derivative, on the upper cut."""
import mpmath as mp
from mpmath import iv
I=iv.mpf; Z=iv.mpc; j=Z(0,1)
def lo(x):return mp.mpf(x._mpi_[0])
def hi(x):return mp.mpf(x._mpi_[1])
def box(a):
 a=max(mp.mpf(0),hi(a));return I([-a,a])
def dz(a):
 u=box(a);return Z(u,u)
def expj(x):return Z(iv.cos(x),iv.sin(x))
def theta(k,m):
 s=I('.0005')*iv.sqrt(m*m+6400*iv.cos(k/2)**2)
 return 2*iv.atan2(s,iv.sqrt(1-s*s))
class J:
 def __init__(self,v,d=0):self.v=v;self.d=d
 def __add__(self,o):
  if not isinstance(o,J):o=J(o)
  return J(self.v+o.v,self.d+o.d)
 __radd__=__add__
 def __neg__(self):return J(-self.v,-self.d)
 def __sub__(self,o):return self+-to(o)
 def __rsub__(self,o):return to(o)+-self
 def __mul__(self,o):
  o=to(o)
  return J(self.v*o.v,self.d*o.v+self.v*o.d)
 __rmul__=__mul__
 def __truediv__(self,o):
  o=to(o)
  assert (lo(abs(o.v)) if hasattr(abs(o.v),'_mpi_') else abs(o.v))>0,'divisor'
  q=self.v/o.v
  return J(q,(self.d-q*o.d)/o.v)
 def real(self):
  return J(getattr(self.v,"real",0),getattr(self.d,"real",0))
 def imag(self):
  return J(getattr(self.v,'imag',0),getattr(self.d,'imag',0))
 def exp(self):
  z=expj(self.v)
  return J(z,j*z*self.d)
def to(x):return x if isinstance(x,J) else J(x)
class Reader:
 def __init__(self):
  dr=I(1)/40
  x=[60+(i-I('159.5'))*dr for i in range(241)]
  L=[(a-dr/2)**2/(dr**2*(a*a+dr*dr/12)) for a in x]
  R=[(a+dr/2)**2/(dr**2*(a*a+dr*dr/12)) for a in x]
  self.rows= [(list(range(160)),L,R,x[0]/(x[0]-dr)),
              (list(range(239,159,-1)),R,L,x[239]/x[240])]
  self.kap=self.gains(I(0))[0].v.real
 def gains(self,k):
  a,b=lo(k),hi(k); k0=I((a+b)/2);r=I(max(hi(abs(I(b)-k0)),hi(abs(I(a)-k0))))
  rho=-expj(-k0);rhod=-j*k0*rho
  s=-6400+6400*iv.sin(k0/2)**2;sd=3200*k0*iv.sin(k0)
  es=3200*iv.sin(I(b))*r; ed=3200*(iv.sin(I(b))+I(b))*r
  out=[]
  for idx,L,R,g in self.rows:
   i=idx[0];p=s+L[i]+R[i]-L[i]*rho*g; t=sd-L[i]*rhod*g
   u=es+L[i]*g*r;v=ed+L[i]*g*(1+I(b))*r
   for i,l in zip(idx,idx[1:]):
    z=I(lo(abs(p))); sep=z-u
    assert lo(sep)>0
    c=L[l]*R[i]
    v=ed+c*(v/sep**2+abs(t)*u*(2*abs(p)+u)/(sep*z)**2)
    u=es+c*u/(z*sep)
    t=sd+c*t/p**2
    p=s+L[l]+R[l]-c/p
   i=idx[-1];z=I(lo(abs(p)));sep=z-u;assert lo(sep)>0
   out.append(J(R[i]/p+dz(R[i]*u/(z*sep)),-R[i]*t/p**2+dz(R[i]*(v/sep**2+abs(t)*u*(2*abs(p)+u)/(sep*z)**2))))
  return out
 def rows_at(self,k):
  a,b=self.gains(k); den=1-a*b
  r=J(I(1))/den
  return [(-b*r,r),((a-self.kap)*(-b*r),(a-self.kap)*r)]
