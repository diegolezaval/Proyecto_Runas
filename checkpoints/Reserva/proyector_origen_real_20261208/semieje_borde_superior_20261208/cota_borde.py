"""Uniform terminal-band envelope (not small enough to certify mission budget)."""
import mpmath as mp
from mpmath import iv
import numpy as np
from semieje import I,Z,low,high,mag,collar
def uniform(pair,modes):
 # See PRUEBA.md for inequalities and change of coordinates.
 assert mp.exp(4*mp.pi**2/6+mp.mpf('2.51'))<10000
 assert mp.exp(mp.mpf('1.34'))<mp.exp(2)
 # Norm_G conversion and product/derivative parameters for j<=ceil(1/k).
 e0=mp.e**2
 assert e0*mp.mpf('.03')*4e6<1e6
 assert 2*mp.mpf('.999')*(mp.mpf('.03')/2000)*mp.exp(-2)>mp.mpf('1e-6')
 assert 4e6*mp.mpf('1e11')/mp.mpf('5e-7')**2+mp.mpf('1e11')/mp.mpf('5e-7')<mp.mpf('1e31')
 k0=I('0.0002')
 k1,k2,*_=collar(Z(-1,0))
 # Rational geometry. In the propagating arc the only imaginary terms
 # at the two outermost cells come from the outgoing roots.
 h=I(1)/40
 x=[60+(j-160+I(1)/2)*h for j in range(241)]
 r=[(q+h/2)**2/(h*h*(q*q+h*h/12)) for q in x]
 l=[(q-h/2)**2/(h*h*(q*q+h*h/12)) for q in x]
 slopes=[];ims=[];rad=I('.0003')
 for order,av,bv,u in [(list(range(160)),l,r,x[0]/(x[0]-h)),(list(range(239,159,-1)),r,l,x[239]/x[240])]:
  a=order[0];p=av[a]+bv[a]-6400+av[a]*u
  B=rad/(1-rad)/h**2+av[a]*u
  im=av[a]*u
  for i,j in zip(order,order[1:]):
   sep=abs(p)-rad*B
   assert low(sep)>0
   z=av[j]*bv[i]
   im*=z/(abs(p)+rad*B)**2
   B=rad/(1-rad)/h**2 +z*B/(abs(p)*sep)
   p=av[j]+bv[j]-6400-z/p
  slopes.append(bv[j]*B/(abs(p)*(abs(p)-rad*B)))
  ims.append(bv[j]*im/(abs(p)+rad*B)**2)
 small=I('.000001')
 DD=abs(1-k1*k2)-(abs(k1)*slopes[1]+abs(k2)*slopes[0]+slopes[0]*slopes[1]*small)*small
 assert low(DD)>mp.mpf('.000026')
 ID=I('.999')*((abs(k1)-k0*slopes[0])*ims[1]+(abs(k2)-k0*slopes[1])*ims[0])
 # |Im D(k)| >= jconst*k; round that constant down to a simple safe number.
 jconst=mp.floor(low(ID)*100)/100
 assert jconst>mp.mpf('.5')
 jconst=I(jconst)
 def gain(kmin,kmax):
  # Include D derivative using analyticity on the rigorous complex disk.
  if high(kmax)<=mp.mpf('1e-6'):
    D=I('.000026')
  elif low(kmin)>=mp.mpf('1e-6'):
    D=jconst*kmin
  else:
    D=I(min(mp.mpf('.000026'),low(jconst*small)))
  K=[abs(v)+kmax*g for v,g in zip((k1,k2),slopes)]
  G=[g/(1-kmax/rad)**2 for g in slopes]
  T=(1+K[0])*(1+K[1])/D
  DT=kmax*(G[0]*(1+K[1])+(1+K[0])*G[1])/D+T*kmax*(G[0]*K[1]+G[1]*K[0])/D
  return D,T,DT
 # Functional weights in symmetric coordinates, with polynomial envelope
 # (j+1)^2. Bound all geometric tails analytically.
 wsum=[]
 for b in modes:
  f=b['vec']; rho=abs(I(float(b['rho'])));N=abs(I(float(b['norm'])))
  l0=abs(I(float(b['tip'][0]))*I(float(f[0]))/I('2240.5'))
  r0=abs(I(float(b['tip'][1]))*I(float(f[-1]))/I('2479.5'))
  T=iv.sqrt(I(64000));G=(1+rho)/(1-rho)**3
  L=l0*T*(2240+1)**3
  R=r0*T*rho*(2480+1)**2*G
  mirror=l0*T*rho**2241*G
  A=sum(abs(I(float(w))*I(float(v)))*iv.sqrt(I(192000)/(3*j*j+3*j+1))*(j+1)**2 for j,(w,v) in enumerate(zip(b['weights'],f),2240))
  wsum.append((L+R+mirror+A)/N)
 face=[]
 for n in range(2):
  j=2399+n
  h=iv.sqrt(I(192000)/(3*j*j+3*j+1))*(j+1)**2
  h+=sum(abs(I(float(b['vec'][159+n])))*w for b,w in zip(modes,wsum))
  face.append(h)
 out={}
 tail=I('6e-15') # A single smooth cutoff, at or below both angular k_0 distances.
 # Per unit cutoff: endpoint derivative of compact C1 cubic taper costs <=3.
 def hd(C,b,s,dt):
  pow0=2*b-2*s+1
  assert low(pow0)>0
  l2=C*iv.sqrt(tail**(2*b+1)/(2*b+1))
  # Conservative upper for H^s squared; see PRUEBA.md.
  hs=C*iv.sqrt(100*(1+16)*tail**pow0/pow0)
  # Sum both signs on one trace via triangle inequality.
  return 2*l2,2*hs
 for n,(raw,aux,state) in pair.items():
  j=np.arange(state.shape[1],dtype=np.longdouble)
  D=3*j*j+3*j+1
  src=np.sum(abs(state.astype(np.longdouble))*np.sqrt(D/192000)*(j+1)**2,axis=1)
  A=I(str(np.max(src[:3])*np.longdouble('2.00001')))
  B=I(str(np.max(src[3:])*np.longdouble('2.00001')))
  P=I(str((np.sum(abs(raw),dtype=np.longdouble)+4*np.sum(abs(aux),dtype=np.longdouble))*np.longdouble('1.00001')))
  # x*d/dx <= k*d/dk. k theta' <= 1e-12 in the terminal core.
  # Including analytic phase factors in the complete native-clock prefactor.
  a=sum(face); N=I(len(raw))
  g0=a*I('1e26')*(A+B)
  gd=a*I('1e44')*(A+B)
  V=2*P+a*A+I(200000)*(g0+gd)*(1+N*I('1e-9'))
  # Both lips with exact projectors, their jump, and k times the derivative.
  # Evaluate the inner terminal band separately and tabulate each covering
  # interval in native angle (the analytic family below covers all its tails).
  d0,t0,dt0=gain(I(0),small)
  AR=2*(t0+dt0)*V
  Ad=I(100)*AR
  bands=[]
  lx=tail
  for ib in range(18):
   ux=2*lx
   mn=iv.sqrt(lx/I('.011'))
   mx=I(min(high(iv.sqrt(ux/I('.006'))),high(k0)))
   if low(mn)>=high(mx):break
   Db,Tb,Tdb=gain(mn,mx)
   F=2*(Tb+Tdb)*V
   Hd=I(1000)*F
   bands.append({"x_Verlet":[mp.nstr(low(lx),18),mp.nstr(high(ux),18)],
       "D_inferior":mp.nstr(low(Db)*mp.mpf('.999999999999'),11),"cota_X_y_x_dX":mp.nstr(high(F)*mp.mpf('1.000000001'),11),
       "cota_d_y_x_dd_sobre_raiz_x":mp.nstr(high(Hd)*mp.mpf('1.000000001'),11)})
   lx=ux
  Ax,dx=hd(AR,I(0),I('0.25'),None)
  Av,dv=hd(200*AR,I(0),I('0.25'),None)
  Dq,DDq=hd(Ad,I('.5'),I('.75'),None)
  Vd,DVd=hd(200*Ad,I('.5'),I('.75'),None)
  # Bound just the oblique continuum-continuum product, not the modal
  # crossing. Scientific moment has additional primitive contributions.
  tau=I('.001')
  M=4*iv.pi*3600*40*I('1.5')*(448*tau*(Ax*Vd+Av*Dq)+tau*tau*(dx*DVd+dv*DDq))
  out[n]={"cota_X_v_por_1_y_200":mp.nstr(high(AR),12),
    "cota_d_dv_por_sqrt_x_y_200sqrt_x":mp.nstr(high(Ad),12),
    "cota_M_oblicuo_terminal":mp.nstr(high(M)*mp.mpf("1.000001"),12),"bandas_Verlet_sobre_el_corte":bands}
 return {"validacion":"envolvente suficiente terminal, sin precisión de misión ni cota de cruce puntual",
  "k_max_mayorante":"0.0002","Im_D_div_k_min":str(low(jconst)),"x0_cutoff":"6e-15","D_min_en_k0":mp.nstr(low(DD),28),
  "X_y_k_derivada_exponente":0,"d_y_k_derivada_exponente_de_x":.5,"X_H":.25,"d_H":.75,
  "m_abs_max":"1e13","k_dm_abs_max":"1e31",
  "peso_funcionales_LR":[mp.nstr(high(x),10) for x in face],"pulsos":out}
