"""Cota en norma FV para todo el proyector >=6400 antes del lector."""
import numpy as np
from pathlib import Path
import json, sys
def projection(pair):
 L=np.longdouble
 eps=L(2)**(-63)
 assert np.finfo(L).nmant>=63
 h=L(1)/40
 result={}
 for name,(_,_,rv) in pair.items():
  A=np.pad(rv.astype(L),((0,0),(0,64)))
  ii=np.arange(A.shape[1],dtype=L)
  DD=3*ii*ii+3*ii+1
  A*=np.sqrt(DD/192000)
  # coefficients for B=A_phys/6400 in unitary FV coordinates.
  di= L('.75')*(2*ii*ii+2*ii+1)/DD
  off=-L('.75')*ii[1:]**2/np.sqrt(DD[1:]*DD[:-1])
  la=L(7000)/6400
  # First two rows <7000; subsequent rows by monotonic bounds
  # diag <= 3200+1600/19, off <= 1600/sqrt(1-1/12).
  assert max(di[:2]+np.r_[0,-off[0]]-off[:2])*6400<7000
  assert 3200+L(1600)/19+2*1600/np.sqrt(1-L(1)/12)<7000
  norm=lambda a: np.sqrt(np.sum(a*a,axis=1,dtype=L))
  margin=L(64)*A.shape[1]*eps
  def up(a):return np.nextafter(a*(1+margin),np.inf)
  rnd=64*eps*up(norm(A))
  res={}
  for i in range(1,65):
   nn=up(norm(A))
   Y=A*di
   Y[:,:-1]+=A[:,1:]*off
   Y[:,1:]+=A[:,:-1]*off
   rnd=up(la*(rnd+64*eps*nn))
   A=Y
   if i in (8,16,24,32,40,48,56,64):
    res[str(i)]=up(up(norm(A))+rnd)
  best=np.min(np.stack(list(res.values())),axis=0)
  C=np.sqrt(L(6401)*(1-L(7000+10000)/4000000))
  def pad(x):return [float(np.nextafter(float(y),np.inf)) for y in x]
  result[name]={"por_grado_q_y_v_PhiRe_PhiIm_chi":{p:pad(a) for p,a in res.items()},"minimos":pad(best),
         "sup_norma_radial_q_tau":pad(best[:3]+best[3:]/C),
         "sup_norma_radial_v_tau":pad(best[:3]*np.sqrt(L(17000))+best[3:]),
         "sup_q_por_celda_LR": [pad((best[:3]+best[3:]/C)/np.sqrt(L(3*j*j+3*j+1)/192000)) for j in (2399,2400)]}
 return result

def after_reader(raw,gap,basis,geo,gain):
 """A packet bound uniform in time, not a time-integrated modal bound."""
 if gap["cota_sup_norma_T"] is None:return None
 L=np.longdouble
 h=L(1)/40
 roots=[]
 for j,b in enumerate(basis):
  rho=abs(L(b['rho']));f=b['vec']; n=L(b['norm'])
  r=lambda i:(L(i)+L('.5'))*h
  cL=abs(L(b['tip'][0])*L(f[0])/r(2240)/n)
  cR=abs(L(b['tip'][1])*L(f[-1])/r(2479)/n)
  stem=np.arange(2240,2480,dtype=L)
  wm=h*(r(stem)**2+h*h/12)
  core=np.sqrt(np.sum((b['weights'].astype(L)*f.astype(L)/n)**2/wm,dtype=L))
  tails=(cL*rho+cR*rho+cL*rho**2241)/np.sqrt(h*(1-rho*rho))
  # Stored rounded modal components are data. Bound arithmetic in assembly
  # and norm evaluation; exact unrounded geometric tails treated separately.
  roots.append((core+tails)*L('1.00001'))
 fac=np.array([1/np.sqrt(h*(r(i)**2+h*h/12)) for i in (2399,2400)],dtype=L)
 for j,b in enumerate(basis):fac+=roots[j]*np.abs(b['vec'][159:161])
 tm=L(gap["cota_sup_norma_T"])
 kb=max(abs(L(x)-L(y)) for x in geo['kappa'] for y in gain)
 result={}
 for n,b in raw.items():
  # Bound the whole physical subset [6400,6400.001], even if clustered.
  # Apply rowwise B_L/B_R with bounded multipliers by the spectral theorem.
  # |R| and |L| <= ||T||*(||B_L||+||B_R||)*initial packet envelope.
  q=tm*np.sum(fac)*np.array(b['sup_norma_radial_q_tau'],dtype=L)
  v=tm*np.sum(fac)*np.array(b['sup_norma_radial_v_tau'],dtype=L)
  def pad(v):return [float(np.nextafter(float(x*L('1.000001')),np.inf)) for x in v]
  result[n]={"sup_q_por_cara":pad(q),"sup_v_por_cara":pad(v),
              "sup_d":pad(q*kb),"sup_dvel":pad(v*kb)}
 return {"cota_observadores_aux_en_FV":list(map(float,roots)),
         "cota_observadores_caras_proyectadas":list(map(float,fac)),
         "cota_abs_K1_menos_kappa_cluster":float(kb*L('1.000001')),
         "amplitudes_uniformes_modos_fisicos":result}
