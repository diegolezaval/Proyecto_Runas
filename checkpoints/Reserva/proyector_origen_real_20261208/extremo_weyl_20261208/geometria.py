from pathlib import Path
import ctypes as ct
import subprocess
import numpy as np
import mpmath as mp
from mpmath import iv
from larga import tails,I,lo,hi,B,mag
L=np.longdouble
BASE=Path(__file__).resolve().parent
def c_init():
 f=Path('regular.so').resolve()
 subprocess.run(['cc','-O2','-shared','-fPIC','-ffp-contract=off',str(BASE/'regular.c'),'-o',str(f),'-lm'],check=True)
 lib=ct.CDLL(str(f))
 a=np.ctypeslib.ndpointer(np.longdouble, flags='C_CONTIGUOUS')
 lib.reg.argtypes=[ct.c_int,a,a,a];lib.reg.restype=None
 return lib
def realdata(modes,n,pair=None):
 from datos import project_weights
 # Includes the entire compact source and the bulk of the short projection.
 r=c_init()
 nu=np.sqrt(L(192000))
 qp=np.empty(n,dtype=L);qs=np.empty_like(qp);np0=np.empty_like(qp);ns0=np.empty_like(qp)
 r.reg(n,np.array([nu,0],dtype=L),qp,np0)
 r.reg(n,np.array([0,40/nu],dtype=L),qs,ns0)
 assert abs(qp[1]/qp[0]-L(1)/3)<L('1e-17')
 # Reference homogeneous recurrence at r=60, and at the metric anchor.
 assert abs(qp[2399]/nu-L('0.01411686475047246607006'))<L('1e-16') and abs(qp[2400]/nu-L('0.01411604851865410415758'))<L('1e-16')
 assert np.max(np0)<=405 and np.max(ns0)<=L('.16')
 assert 224.20<np0[1024]<224.21 and .12604<ns0[1024]<.12606
 # A posteriori roundoff of the recurrence in the stable threshold metric
 # (<1e-5 in Y); early fixed anchor perturbation and later variation.
 j=np.arange(n,dtype=L)+1
 # For j through i=ceil(1/k), Y0 bound 405/.15; refined product
 # from 1024 is exp(.004+.78 (k*j)^2). For the first 1024,
 # exp(4*pi^2/6 + small) < 750 to the anchor; the
 # additional early margin 3000 also encloses propagation beyond it.
 rk=L('1e-6')
 delta= L('1.56')*rk*rk*(L('3000')*np.minimum(j,L(1025))**2/2+
         L('2.2')*np.maximum(0,j*j-L(1025)**2)/2)
 # Bound in coefficient Y with interval error; D at most twice delta
 # times extra product for variation (use 2.2).
 scale=np.array([405,.16],dtype=L)[:,None]
 erry=2*(L('1e-5')+scale*delta)/np.sqrt(j)
 dry=2*(L('1e-5')+scale*L('4.4')*delta)/np.sqrt(j)
 W,obs=project_weights(modes,n,symmetric=False)
 # use actual signed components for all terms up to j=10^6;
 # override long right + odd reflection using exact generating function.
 vec=[v['vec'][159:161] for v in modes]
 Dp=np.stack([qp,qs])
 lshort=W[0]@Dp.T; eshort=abs(W[0])@erry.T; dshort=abs(W[0])@dry.T
 b=modes[0];rho=abs(I(float(b['rho'])));r0=I(float(b['rho']));N=I(n)
 h=I(1)/40
 # Physical |q_j| <= C /sqrt(j) and k|q'_j| <= C(1+kj)/sqrt(j);
 # high-radius geometric tail starts beyond our recurrence.
 cl=abs(I(float(b['tip'][0]))*I(float(b['vec'][0]))/I('2240.5')/I(float(b['norm'])))
 cr=abs(I(float(b['tip'][1]))*I(float(b['vec'][-1]))/I('2479.5')/I(float(b['norm'])))
 power=cl*rho**(n+2241)+cr*rho**(n-2479)
 B0=power*(iv.sqrt(N+1)/(1-rho)+1/(1-rho)**I('1.5'))
 # For j>=n, √(j+1)*(1+k j) <= (j+1)*(1+k j) if using a
 # crude linear moment; use Jensen-Cauchy with exact geometric moments.
 h0=1/(1-rho); h1=rho/(1-rho)**2; h2=rho*(1+rho)/(1-rho)**3
 BD=power*iv.sqrt((N+1)*h0+h1)*iv.sqrt((1+I('1e-6')*N)**2*h0+
    2*(1+I('1e-6')*N)*I('1e-6')*h1+I('1e-12')*h2)
 # In physical coordinates u/sqrt(w), global p,s and Dp,Ds constants.
 # They include the inner segment and outward product before/after J.
 eshort+=np.array([float(hi(B0)*2100), float(hi(B0)*1.3)],dtype=L)
 dshort+=np.array([float(hi(BD)*52000), float(hi(BD)*33)],dtype=L)
 b=modes[1];rho=I(float(b['rho']));nrm=I(float(b['norm']))
 A=tails(rho)
 lL=I(float(b['tip'][0]))*I(float(b['vec'][0]))/I('2240.5')/nrm
 rL=I(float(b['tip'][1]))*I(float(b['vec'][-1]))/I('2479.5')/nrm
 # left and collar only, recomputed without including odd term, the total
 # odd term is evaluated by the signed generating function.
 w=np.zeros(2480,dtype=L);j2=np.arange(2480,dtype=L)
 w[:2240]=(L(hi(lL)))*(L(b['rho'])**(2240-j2[:2240]))*(j2[:2240]+L('.5'))
 w[2240:]=b['weights']*b['vec']/L(b['norm'])
 w[1::2] *= -1
 tailout=[]
 for j0,scale0 in [(0,iv.sqrt(I(192000))),(1,40/iv.sqrt(I(192000)))]:
  total,tr=A[2*j0],A[2*j0+1]
  left=w@Dp[j0,:2480];e=abs(w)@erry[j0,:2480];de=abs(w)@dry[j0,:2480]
  conv=lambda x:I(str(x))
  out=conv(left)+B(float(e)*1.000001+1e-24) + scale0*(rL*rho**(-2479)*tr[0]-lL*rho**2241*total[0])
  outd=B(float(de)*1.000001+1e-24)+scale0*(rL*rho**(-2479)*tr[1]-lL*rho**2241*total[1])
  tailout.append((out,outd))
 # The two faces share the same auxiliary overlaps exactly.
 # Precombine them before introducing interval uncertainties.
 from semieje import collar,Z
 K20=collar(Z(-1,0))[1].real
 combos=[]
 for jj in (0,1):
  i=2400;cf=1+K20; rr=I(str(Dp[jj,i]-Dp[jj,i-1]))+cf*I(str(Dp[jj,i-1]))
  Er=I(str((i+1)*erry[jj,i]/(i*i)))+abs(cf)*I(str(erry[jj,i-1]))+I('2e-13')
  Ed=I(str((i+1)*dry[jj,i]/(i*i)))+abs(cf)*I(str(dry[jj,i-1]))+I('2e-13')
  iw=I(str(lshort[jj]))+B(float(eshort[jj])*1.00001+5e-11)
  sd=B(float(dshort[jj])*1.00001+5e-11)
  f0=I(float(vec[0][1]))-K20*I(float(vec[0][0]))
  f1=I(float(vec[1][1]))-K20*I(float(vec[1][0]))
  combos.append((rr+B(hi(Er))-f0*iw-f1*tailout[jj][0], B(hi(Ed))-f0*sd-f1*tailout[jj][1]))
 Tp=[]; Td=[]
 for ii in (2399,2400):
  for jj in (0,1):
   sign=-1 if ii%2 else 1
   v=I(str(sign*Dp[jj,ii]))+B(float(erry[jj,ii])*1.00001)
   dd=B(float(dry[jj,ii])*1.00001)
   iw=I(str(lshort[jj]))+B(float(eshort[jj])*1.00001+5e-11)
   sd=B(float(dshort[jj])*1.00001+5e-11)
   x=v-I(float(vec[0][ii-2399]))*iw-I(float(vec[1][ii-2399]))*tailout[jj][0]
   d=dd-I(float(vec[0][ii-2399]))*sd-I(float(vec[1][ii-2399]))*tailout[jj][1]
   Tp.append(x);Td.append(d)
 return {
   "q_ref":Dp, "error_y":erry,"error_Dy":dry,"Wx":W,
   "caras":list(zip(Tp,Td)), "short":list(zip(lshort,eshort,dshort)),"long":tailout,"numeradores_collar_borde":combos}
