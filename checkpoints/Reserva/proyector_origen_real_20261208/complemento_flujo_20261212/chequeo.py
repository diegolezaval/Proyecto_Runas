"""Independent modes of verification for spectral point diagnostic."""
from diagnostico import *
import mpmath as mp
from fractions import Fraction
mp.mp.dps=72
def native(p):
 p=mp.mpf(p);r=mp.exp(mp.j*p);s=1600*(r-1)**2/r
 x=[mp.mpf(j)+mp.mpf('.5') for j in range(2240,2481)]
 L=[1600*(y-mp.mpf('.5'))**2/(y*y+mp.mpf(1)/12) for y in x]
 R=[1600*(y+mp.mpf('.5'))**2/(y*y+mp.mpf(1)/12) for y in x]
 ans=[]
 for ids,a,b,z in [(range(160),L,R,x[0]/(x[0]-1)),(range(239,159,-1),R,L,x[239]/x[240])]:
  i=ids[0];u=s+a[i]+b[i]-a[i]*z*r
  for j in ids[1:]:
   u=s+a[j]+b[j]-a[j]*b[i]/u;i=j
  ans.append(b[i]/u)
 return ans
def main(repo,out):
 xx=np.asarray([1e-14,1e-12,1e-10,1e-6,.01,.1,1.,2.,np.pi-.1,np.pi-1e-4,np.pi-1e-6,np.pi-1e-9])
 f=gains(xx)
 a=mp.mpf("1.95096858037809361145e-12");r=1-a
 # Read the high-precision endpoint K values from the independent attachment control.
 k0=mp.mpf("1.000416753491132283")
 v=mp.mpf("312.63334038775610758")
 maxerr=np.zeros(4);records=[]
 for i,p in enumerate(xx):
  P=mp.mpf(float(p));k,b=native(P);D=1-k*b
  lam=6400*mp.sin(P/2)**2;ts=-1600*a*a/r
  T=k0-v*mp.mpf('0.000001')*(lam-ts)
  res=(k-T)/D
  err=np.abs(f[:,i]-np.array(list(map(complex,[k,b,D,res]))))
  # The last comparison loses |K0-roundoff|/|D| near the lower pole;
  # enclose this term rather than treating the rounded K0 as exact.
  er=float(6e-17/abs(D))+2e-8
  assert np.max(err[:3])<1e-13,(p,err)
  assert err[3]<er,(p,err,er)
  maxerr=np.maximum(maxerr,err)
  records.append(dict(p=float(p),K1=list(map(float,[k.real,k.imag])),abs_D=float(abs(D)),abs_d_sobre_Z=float(abs(f[3,i])),error=err.tolist()))
 # Static FV Green for a unit point load. Verify each local equation with
 # exact rationals; the common infinite sum cancels out of every row.
 nf=0
 for l in (0,1,10,2399,2400):
  w=F(l*l+l,1)+F(1,3);S=w/1600
  for j in {0,max(0,l-1),l,l+1,2399,2400}:
   dm=-S/(j*j) if j>l else F(0)
   dp=-S/((j+1)**2) if j>=l else F(0)
   nf+=1
   assert 1600*(j*j*dm-(j+1)**2*dp)/(F(j*j+j)+F(1,3))==int(j==l)
 res=dict(puntos=records,errores_maximos=maxerr.tolist(),filas_estaticas_racionales=nf,solo_controles_puntuales=True)
 out.write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
F=Fraction
if __name__=='__main__': main(*[Path(s) for s in sys.argv[1:]])
