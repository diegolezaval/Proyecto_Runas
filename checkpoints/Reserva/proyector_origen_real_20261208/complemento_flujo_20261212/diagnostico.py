"""Reconstruct the complete free-continuum integrand at diagnostic nodes.
No time evolution and no inference of an infinite-time bound from a mesh."""
import ctypes as ct, json, math, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from scipy.fft import fft,ifft
from scipy.special import roots_legendre
here=Path(__file__).resolve().parent
H=.001; C=4*np.pi*60**2*40; CENTER=63.209155810178025
A0=np.longdouble("1.95096858037809361145e-12")
RHO0=1-A0
K0=np.longdouble("1.0004167534911323")
KU=np.longdouble("-1.00043662499050680545")
V=np.longdouble("312.63334038775610758")
base=Path('checkpoints/Reserva/proyector_origen_real_20261208')
def data(p): return json.loads(p.read_text())
def rat(os, f):return os[0]+1j*os[1] if f=='Phi' else os[2]+0j
def observer(x,mode):
 z=np.longdouble(mode['rho']); n=np.longdouble(mode['norm'])
 l,r=map(np.longdouble,mode['tip']); v=mode['vec'].astype(np.longdouble)
 l=l*v[0]/(np.longdouble('2240.5')*n);r=r*v[-1]/(np.longdouble('2479.5')*n)
 j=np.arange(len(x))
 w=-l*z**(2241+j)
 w[:2240]+=l*z**(2240-j[:2240])
 w[2240:2480]+=mode['weights'].astype(np.longdouble)*v/(n*x[2240:2480])
 w[2480:]+=(r*z-l*z**4721)*z**(j[2480:]-2480)+l*z**(2241+j[2480:])
 return w
def geom(repo,J):
 sys.path[:0]=[str(repo/base.parent/x) for x in ('proyector_espacial_20261207','calibracion_ciega_lector_20261207')]
 from modos import all_modes
 modes=all_modes()
 mats=np.asarray([b['vec'][159:161] for b in modes],dtype=float)
 x=np.arange(J+1,dtype=np.longdouble)+.5
 w=np.asarray([observer(x,b) for b in modes],dtype=float)
 return mats,np.ascontiguousarray(w),np.array([b['rho'] for b in modes]),np.ascontiguousarray(w[:,-1])
def gains(p):
 # Exact divided differences of both scalar recurrences from the lower zero.
 # This avoids subtracting nearly identical K and D at mass.
 x=np.arange(2240,2481,dtype=np.longdouble)+.5
 wl=1600*(x-.5)**2/(x*x+1/12);wr=1600*(x+.5)**2/(x*x+1/12)
 r=np.exp(1j*p.astype(np.clongdouble))
 dr=2j*np.sin(p/2)*np.exp(.5j*p)+A0
 dd=1600*(dr-2*A0-A0*dr+A0*A0)/(r*RHO0)
 s0=1600*A0**2/RHO0
 hs=[];ds=[];zs=[]
 for inds,L,R,scale in [(range(160),wl,wr,x[0]/(x[0]-1)),(range(239,159,-1),wr,wl,x[239]/x[240])]:
  i=inds[0]
  a=s0+L[i]+R[i]-L[i]*scale*RHO0
  d=dd-L[i]*scale
  for j in inds[1:]:
   ad=a+d*dr
   c=L[j]*R[i]
   d=dd+c*d/(ad*a)
   a=s0+L[j]+R[j]-c/a
   i=j
  A=a+d*dr
  zs.append(R[i]/a);hs.append(R[i]/A);ds.append(-R[i]*d/(A*a))
 k,b=hs;k0,b0=zs;dk,db=ds
 D=-dr*(dk*b0+k*db)
 # T' with respect to rho as a divided difference.
 res=(dk-V*H**2*dd)/(-(dk*b0+k*db))
 return np.asarray([k,b,D,res],np.complex128)
def cutoff(p,m):
 k=np.pi-p
 e=lambda z:2*np.arcsin(.0005*np.sqrt(m*m+6400*np.cos(z/2)**2))
 # Stable angular fraction when both angles agree in leading digits.
 a=2.5e-5;b=5e-5
 s=np.sin(k/2);sa=np.sin(a/2);sb=np.sin(b/2)
 u=(s*s-sa*sa)/(sb*sb-sa*sa)
 on=(u>0)&(u<1)
 # λ to θ Jacobian varies by <2e-9 relatively on B; use long double.
 if np.any(on):
  q=k[on].astype(np.longdouble);mm=np.longdouble(m*m)
  a,b=map(np.longdouble,('2.5e-5','5e-5'))
  e=lambda z:2*np.arcsin(np.longdouble('.0005')*np.sqrt(mm+6400*np.cos(z/2)**2))
  u[on]=(e(a)-e(q))/(e(a)-e(b))
 t=np.clip(4*np.minimum(u,1-u),0,1)
 return 1-t*t*(3-2*t)
def load(raw,pulse,f,mat,J):
 q=np.load(raw/pulse/'cara_r60.npy')
 px=np.load(raw/pulse/'proyeccion_aux.npy')
 if pulse=='adelantada':
  with np.load(raw/pulse/'empalme.npz') as x:
   assert np.array_equal(px[384000],x['pre'][6:12]); px[384000]+=x['salto_q'].T.ravel()
 r=px.reshape(-1,2,3)
 y=q-np.einsum('ml,nmg->nlg',mat,r)
 with np.load(raw/pulse/'tau600.npz') as x:
  assert np.array_equal(q[-1], x['q'][:,2400:2402].T)
  q,v=x['q'][:,1:],x['v'][:,1:]
 ids=[0,1] if f=='Phi' else [2]
 src=np.vstack((q[ids],v[ids]))
 a=np.arange(src.shape[1],dtype=float)+.5
 rhs=src*(a+1/(12*a))/1600
 y=y[:-1,:,ids].transpose(1,2,0)
 return np.ascontiguousarray(rhs),y
def points(theta,p,m,s,pr,kdata,Hist,init,ns,qv,faces):
 k,k2,D,res=kdata
 lam=6400*np.sin(p/2)**2
 omega=np.sin(theta)/H
 # Resolvent templates for real columns. Conjugate only spatial coefficients
 # on the second sheet, not the complex Phi field or the time carrier.
 n=pr.shape[1]//2
 ans=[]
 for sheet in (1,-1):
  gg=pr if sheet==1 else pr.conj()
  old=gg[:,0] if n==1 else gg[:,0]+1j*gg[:,1]
  vel=gg[:,n] if n==1 else gg[:,n]+1j*gg[:,n+1]
  ss=lambda z:z if sheet==1 else z.conj()
  z=Hist+np.exp(1j*s*ns*theta)[:,None]*(init/2+(-1j*s*omega[:,None]*old+vel)/H)
  amp=qv[0]/2+(-1j*s*omega*qv[0]+qv[1])/(H*(6400+qv[2]-lam))
  z-=np.exp(1j*s*ns*theta)[:,None]*amp[:,None]*faces
  numer=z[:,1]-ss(k2)*z[:,0]
  R=numer/ss(D)
  # Residual constructed BEFORE the jump, using cancelled quotient.
  ans.append(np.array([R,ss(k)*R,ss(res)*numer]))
 return (ans[0]-ans[1])*s/(2j*np.pi)*cutoff(p,m)
def numeric(repo,raw,out,pulse,f,N,J):
 mat,w,rho,last=geom(repo,J); src,Y=load(raw,pulse,f,mat,J)
 ns=Y.shape[-1];m=1 if f=='Phi' else 100
 th=lambda p:2*np.arcsin(.0005*np.sqrt(m*m+6400*np.sin(p/2)**2))
 invth=lambda t:2*np.arcsin(np.sqrt(np.maximum(0,(2*np.sin(t/2)/H)**2-m*m))/80)
 # Full interior + independent tiny-edge mesh in p, with dtheta/dp.
 edge=.02
 a,b=th(edge),th(np.pi-edge)
 step=2*np.pi/N
 bins=np.arange(math.ceil(a/step), math.floor(b/step)+1)
 theta=step*bins
 lp,up=invth(np.array([theta[0]-.5*step,theta[-1]+.5*step]))
 nn=24 if N<=2**21 else 48
 z,wg=roots_legendre(nn)
 def grid(panels,upper):
  ab=np.asarray(panels);mid=(ab[1:]+ab[:-1])/2;rad=np.diff(ab)/2
  p=(mid[:,None]+rad[:,None]*z).ravel()
  w=(rad[:,None]*wg).ravel()
  if upper:p=np.pi-p
  t=th(p)
  return t,p,w*.0016*np.sin(p)/np.sin(t)
 lo=grid(np.r_[0., np.geomspace(1e-14,lp,65)],False)
 hi=grid(np.unique(np.r_[0.,2.5e-5,5e-5,np.geomspace(1e-10,np.pi-up,49)]),True)
 P=np.r_[invth(theta),lo[1],hi[1]].astype(float)
 Th=np.r_[theta,lo[0],hi[0]]
 measure=np.r_[np.full(len(theta),step),lo[2],hi[2]]
 m3=data(repo/base/'tercer_modo_fisico_20261210/RESULTADO.json')
 fsrc=data(repo/base/'balance_B_corregido_20261212/evidencia/FUENTES_LEJANAS.json')
 ivmid=lambda x:float((np.longdouble(x[0])+np.longdouble(x[1]))/2)
 qv=[ivmid(x) for x in m3['pulsos'][pulse]['proyecciones_firmadas_q_v']]
 qv=[rat(qv[:3],f),rat(qv[3:],f),ivmid(m3['delta_lambda'])]
 faces=np.array([ivmid(x) for x in fsrc['caras_modo_3']])
 pows=np.arange(ns)
 field=Y[:,0] if f=='chi' else Y[:,0]+1j*Y[:,1]
 def hist(s):
  # CZT for interior plus small Chebyshev interpolants of the history at
  # edge frequencies. Maximum phase across each interpolation panel <= 1.
  F=(ifft(field,n=N,axis=1,workers=1)[:,bins]*N if s==1 else fft(field,n=N,axis=1,workers=1)[:,bins])
  edges=Th[len(theta):]; ext=np.empty((2,len(edges)),complex)
  for j in range(0,len(edges),96):
   r=slice(j,min(j+96,len(edges)));v=edges[r]
   x0=v.min();x1=v.max();parts=max(1,math.ceil((x1-x0)*ns))
   for k in range(parts):
    mid=x0+(k+.5)*(x1-x0)/parts
    rr=(v>=x0+k*(x1-x0)/parts)&((v<x0+(k+1)*(x1-x0)/parts) if k+1<parts else (v<=x1))
    if not rr.any():continue
    phase=np.exp(1j*s*mid*pows)
    X=field*phase
    zarg=(v[rr]-mid)*ns
    power=np.ones(ns); coef=np.ones(len(zarg),complex); value=np.zeros((2,len(zarg)),complex)
    for j0 in range(14):
     value+=(X@power)[:,None]*coef[None,:]
     power*=pows/ns;coef*=1j*s*zarg/(j0+1)
    ext[:,j+np.flatnonzero(rr)]=value
  return np.c_[F,ext].T
 print(pulse,f,N,len(P),'prefijo',flush=True)
 histories=[hist(s) for s in (-1,1)]
 print('Green',flush=True)
 Arg=lambda t:np.ctypeslib.ndpointer(dtype=t,flags='C_CONTIGUOUS')
 with tempfile.TemporaryDirectory() as td:
  so=Path(td)/'open.so'
  subprocess.run(['cc','-O3','-fPIC','-shared','-ffp-contract=off',here/'abierto.c','-lm','-o',so],check=True)
  lib=ct.CDLL(str(so));g=lib.green
  g.argtypes=[ct.c_int]*4+[Arg(np.float64)]*5+[Arg(np.complex128)];g.restype=ct.c_int
  F=np.empty((len(P),src.shape[0],4),complex)
  assert g(J,src.shape[1],src.shape[0],len(P),P,src,w,rho,last,F)==1
 G=F[:,:,:2]-F[:,:,2:]@mat
 n=src.shape[0]//2
 # Initial-state projection is already the native last recorded face.
 q=np.load(raw/pulse/'cara_r60.npy')[-1];z=np.load(raw/pulse/'proyeccion_aux.npy')[-1].reshape(2,3)
 d=q-mat.T@z
 init=d[:,0]+1j*d[:,1] if f=='Phi' else d[:,2].astype(complex)
 ka=gains(P)
 vals=[points(Th,P,m,s,G,ka,hist0,init,ns,qv,faces) for s,hist0 in zip((-1,1),histories)]
 # Multiple complete continuum cuts, with adjacent native samples. Do not
 # use the periodic CZT trace as an all-time solution.
 ti=(900-(-384 if pulse=='adelantada' else 0))*1000
 idx=np.arange(ti-4,ti+132,dtype=int)
 rows=np.zeros((3,len(idx)),complex)
 for t in range(0,len(idx),10):
  jj=idx[t:t+10]; ans=0
  for s,Z in zip((-1,1),vals):
   phase=np.exp(-1j*s*Th[:,None]*jj)
   ans+=(Z*measure)@phase
  rows[:,t:t+10]=ans
 def evaluate(R,L,d,s):
  R,L,d=((1-s)*a[:-1]+s*a[1:] for a in (R,L,d))
  U=R-L;W=R+L;dr=(R[2:]-R[:-2])/(2*H);dw=(W[2:]-W[:-2])/(2*H)
  g0=K0+V*H**2*(m*m-1600*A0**2/RHO0)
  P=(1-g0)*np.real(R[:-1].conj()*R[1:])-.5*np.real(U[:-1].conj()*U[1:])-V*abs(np.diff(R))**2
  J0=V*np.imag(R[1:].conj()*R[:-1])
  E=np.real(U[1:-1].conj()*dw);Q=np.imag(L[1:-1].conj()*R[1:-1])
  rem=-2*np.real(d[1:-1].conj()*dr)
  Iq=np.imag(d[1:-1].conj()*R[1:-1])
  sl=slice(3,103);l=idx[1:-1]*H+(0 if pulse=='original' else -384)+s*H-CENTER
  w=l[sl]
  edge=w[-1]*P[102]-w[0]*P[2]
  pint=-np.diff(w)@P[3:102]
  prod=H*(w@rem[sl])
  norm = H*(w@E[sl])
  fac=C*(1 if f=='Phi' else .5)
  arr=[fac*x for x in (norm,edge,pint,prod)]
  q0=0 if f=='chi' else float(2*C*H*np.sum(Q[sl]))
  return dict(M=list(map(float,arr)), borde_inicial=float(-fac*w[0]*P[2]),borde_final=float(fac*w[-1]*P[102]),
      E=float(fac*H*np.sum(E[sl])), Q=q0,
      diferencia_E_muestra=float(fac*np.max(abs(E-np.diff(P)/H-rem))),
      diferencia_Q_muestra=float(2*C*np.max(abs(Q-np.diff(J0)-Iq))) if f=='Phi' else 0,
      error_identidad_d=float(np.max(abs(L-(g0*R+V*(np.r_[0,R[:-1]]-2*R+np.r_[R[1:],0]))-d)[1:-1])))
 results={str(t):evaluate(*rows,t) for t in (0,.125,.5,.875,1)}
 # Mass sonda needs equal signs and the limiting numerator, not sampling.
 spectral={}
 sections={'p_masa':P<1e-8,'p_antes_de_masa':(1e-8<=P)&(P<edge),'interior':(P>=edge)&(P<=np.pi-edge),'k_superior':P>np.pi-edge}
 for key,flag in sections.items():
  spectral[key]={'nodos':int(flag.sum()), 'max_por_signo_R_L_d':[np.max(abs(x[:,flag]),axis=1).tolist() for x in vals],
          'L1_por_signo_R_L_d':[(abs(x[:,flag])@measure[flag]).tolist() for x in vals]}
 res=dict(pulso=pulse,campo=f,N=N,J=J,history=ns,primer_indice=int(idx[4]),intervalo_native=[900,900.1],fracciones=results,espectro=spectral,
  cota_uniforme=False,evoluciones_fisicas=0,linea_3_cargo_nuevo=0)
 out.write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
 repo,raw,out=map(lambda x:Path(x).resolve(),sys.argv[1:4])
 pulse,f=sys.argv[4:6];N,J=map(int,sys.argv[6:8]);numeric(repo,raw,out,pulse,f,N,J)
