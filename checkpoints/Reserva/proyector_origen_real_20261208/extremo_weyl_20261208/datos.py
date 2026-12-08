import numpy as np
from pathlib import Path
L=np.longdouble
def project_weights(modes,n,symmetric=True):
 # Reference weights from exact geometry frozen scalars. All compact sources
 # have 24 extra zero cells to include the support of the high-pass filter.
 j=np.arange(n,dtype=L); D=3*j*j+3*j+1
 sqrtw=np.sqrt(D/192000); alt=np.where(np.arange(n)%2,-L(1),L(1))
 d=(L('.5')+L('.25')/D)
 z=L(1)/(3*j[1:]**2)
 off=L('.25')/np.sqrt(1-z+z*z)
 co=[]
 for b in modes:
  f=b['vec'].astype(L);rho=L(b['rho'])
  cl=L(b['tip'][0])*f[0]/L('2240.5')
  cr=L(b['tip'][1])*f[-1]/L('2479.5')
  w=-cl*rho**(2241+j)*(j+L('.5'))
  w[:2240]+=cl*rho**(2240-j[:2240])*(j[:2240]+L('.5'))
  w[2240:2480]+=b['weights'].astype(L)*f
  w[2480:]+=cr*rho**(j[2480:]-2479)*(j[2480:]+L('.5'))
  co.append(w/L(b['norm'])*(alt/sqrtw if symmetric else alt))
 W=np.stack(co)
 K=np.array([b['vec'][159:161] for b in modes],dtype=L).T
 obs=-K@W
 obs[0,2399]+=alt[2399]/sqrtw[2399] if symmetric else alt[2399]
 obs[1,2400]+=alt[2400]/sqrtw[2400] if symmetric else alt[2400]
 return W,obs
def prepare(pair,modes):
 out={}
 n=max(v[2].shape[1] for v in pair.values())+24
 j=np.arange(n,dtype=L); D=3*j*j+3*j+1
 sqrtw=np.sqrt(D/192000); alt=np.where(np.arange(n)%2,-L(1),L(1))
 d=(L('.5')+L('.25')/D)
 z=L(1)/(3*j[1:]**2)
 off=L('.25')/np.sqrt(1-z+z*z)
 W,obs=project_weights(modes,n)
 wn=np.linalg.norm(obs,axis=1)
 for name,(_,_,r) in pair.items():
  A=np.pad(r.astype(L),((0,0),(0,n-r.shape[1])))*sqrtw*alt
  norm=np.sqrt(np.sum(A*A,axis=1,dtype=L))
  poly=[obs@A.T]
  eps=L(2)**-63; err_norm=norm*64*eps
  # Products between signed face functionals and all filter stages.
  # |A/6400|<=7000/6400; protect every stage with conservative accumulation.
  for q in range(24):
   err_norm=L('1.1')*(err_norm+64*eps*np.sqrt(np.sum(A*A,axis=1,dtype=L)))
   B=A*d
   B[:,1:]+=off*A[:,:-1]; B[:,:-1]+=off*A[:,1:]
   A=B
   poly.append(obs@A.T)
  # Bounds from per-stage weighted L2 IEEE longdouble error,
  # then Cauchy at the output. Compact support includes 24 ghost cells.
  eps=L(2)**-63
  eps_poly=wn[:,None]*norm[None,:]*L('1e7')*eps
  eps_comp=err_norm*np.sqrt(np.sum(j+1,dtype=L))
  comp=np.sum(np.abs(A)*np.sqrt(j+1),axis=1,dtype=L)+eps_comp
  out[name]=(poly,eps_poly,comp,norm,A,err_norm,obs,sqrtw,alt)
 return out
