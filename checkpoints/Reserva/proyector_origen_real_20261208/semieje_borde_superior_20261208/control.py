"""Independent finite reference for the Green pairing, plus held-out ledger."""
import json,sys
from pathlib import Path
import ctypes as ct
from fractions import Fraction as Q
import numpy as np
import mpmath as mp
from scipy.linalg import solve_banded
from semieje import setup,stationary,all_modes,sizes,I,ends,end_angle,prefix,low,high
import semieje as S
# Born interval includes the unit plane reference at the matching section.
# On compact supports superposition and jump orientation can be checked
# independently of the long pulse history.
lib=setup();amp=all_modes();mp.mp.dps=110
N=4096  # use N >= 16/k for this outgoing control
k=.008
bits=np.zeros((12,2501));bits[0,91]=1e-6;bits[0,2400]=-2e-7;bits[1,2401]=1.3e-5
M,details=stationary(lib,I(str(k)),N,bits,sizes(amp),True)
i=np.arange(N);D=3*i*i+3*i+1
# Independent geometry assembly: neither diagonal nor link uses the formulas in C.
i_ext=np.arange(N+1,dtype=np.longdouble)
wFV=(3*i_ext*i_ext+3*i_ext+1)/192000
cFV=i_ext*i_ext/40
a=np.asarray(cFV[1:]/np.sqrt(wFV[:-1]*wFV[1:]),float)
d=np.asarray((cFV[:-1]+cFV[1:])/wFV[:-1],float)
# The deleted term is conspicuous at the origin; a comparison at r=60
# sees the accumulated phase change, even if the local links nearly match.
def fv_regular_at_face(lam):
 y=mp.mpf(1); previous=mp.mpf(0); out=[]
 for j in range(2401):
  if j in (0,1,2399,2400):out.append(y)
  x=mp.mpf(j)
  w=(3*x*x+3*x+1)/192000
  c0=x*x/40;c1=(x+1)**2/40
  nxt=y+(c0*(y-previous)-lam*w*y)/c1
  previous=y;y=nxt
 return out
def regular_enlace_retirado(lam):
 u=1/mp.sqrt(192000); prev=mp.mpf(0); av=mp.mpf(0); out=[]
 for j in range(2401):
  x=mp.mpf(j);g=3*x*x+3*x+1
  if j in (0,1,2399,2400):out.append((-1)**j*u/mp.sqrt(g/192000))
  bv=1600/mp.sqrt(1-1/(3*(x+1)**2))
  nex=((lam-3200-1600/g)*u-av*prev)/bv
  prev=u;u=nex;av=bv
 return out
origin=(Q(1,40)-6400*Q(1,192000))/Q(1,40)
assert origin==Q(-1,3)
lib.regular.argtypes=[ct.c_int,ct.c_char_p,ct.c_void_p]
face_audits=[]
for lam in ('6400','6399.99998400000001333333332888888888968254'):
 b_out=ct.create_string_buffer(4*64)
 lib.regular(2401,lam.encode(),b_out)
 got=S.get(b_out,4)
 ref=fv_regular_at_face(mp.mpf(lam))
 res=max(abs(v-w) for v,w in zip(got,ref))
 assert res<mp.mpf('1e-23'),(lam,res)
 face_audits.append({"lambda":lam,"q0_q1_q2399_q2400_masas_caras":[mp.nstr(t,24) for t in ref],
                    "error_max_absoluto_C_vs_independiente":mp.nstr(res,6),
                    "q0_q1_q2399_q2400_con_enlace_retirado":[mp.nstr(t,24) for t in regular_enlace_retirado(mp.mpf(lam))]})

L=6400-6400*np.sin(k/2)**2
raw=np.zeros((N,2));raw[:2501]=bits[:2].T
t=np.sqrt(D/192000)*np.where(i%2,-1,1)
rhs=t[:,None]*raw
m=np.zeros((3,N),complex);m[1]=d-L
m[0,1:]=a[:-1];m[2,:-1]=a[:-1]
m[1,-1]+=a[-1]*np.exp(1j*k)
rawG=solve_banded((1,1),m,rhs,check_finite=False)
Dl=-3200*k*np.sin(k);dM=-Dl*rawG
dM[-1]+=a[-1]*(1j*k)*np.exp(1j*k)*rawG[-1]
rawGD=solve_banded((1,1),m,-dM,check_finite=False)
G=rawG/t[:,None];GD=rawGD/t[:,None]
from par import weights
w=np.stack(weights(N,True)[4:6]);vec=np.array([a['vec'][159:161] for a in amp])
D=G[2399:2401]-vec.T@(w@G)
DD=GD[2399:2401]-vec.T@(w@GD)
# Add full analytic plane tails (the r/sqrt(w) variation is tiny here)
# independently using a direct sum for the fast-decaying root and a
# summation-by-parts remainder for the root too close to 1.
for h,b in enumerate(amp):
 rho=b['rho']
 cR=b['tip'][1]*b['vec'][-1]/2479.5/b['norm']
 cL=b['tip'][0]*b['vec'][0]/2240.5/b['norm']
 SymJ=rawG[-1]*np.exp(1j*k)
 SymJD=(rawGD[-1]+(1j*k)*rawG[-1])*np.exp(1j*k)
 beta=-rho*np.exp(1j*k)
 Qtail=(cR*rho**(N-2479)-cL*rho**(N+2241))*((-1)**N)
 D-=vec[h,:,None]*(Qtail*np.sqrt(64000)*SymJ/(1-beta))[None,:]
 DD-=vec[h,:,None]*(Qtail*np.sqrt(64000)*(SymJD/(1-beta)+SymJ*(1j*k)*beta/(1-beta)**2))[None,:]
checks=[]
for j in range(2):
 for h in range(2):
  a,b,u,v=M[j][0][h]; z=a+b; dz=u+v
  val=D[h,j]
  assert low(z.real)<=val.real<=high(z.real) and low(z.imag)<=val.imag<=high(z.imag),(h,j,complex(val),z)
  dv=DD[h,j]
  assert low(dz.real)<=dv.real<=high(dz.real) and low(dz.imag)<=dv.imag<=high(dz.imag),(h,j,complex(dv),dz)
  checks.append({"cara":h,"fuente":j,"valor_independiente":[float(val.real),float(val.imag)],
                 "k_derivada_independiente":[float(dv.real),float(dv.imag)]})
data=json.load(open(sys.argv[2]))
fold={}
for n,q in data.items():
 fold[n]={k:v["cierre_EQM"] for k,v in q["bloques"].items() if k in ("600_700","700_800","800_899.999")}
# Arbitrary final cuts in the mixed-mode kernel: exact complex rationals.
qadd=lambda a,b:(a[0]+b[0],a[1]+b[1])
qneg=lambda a:(-a[0],-a[1])
qsub=lambda a,b:qadd(a,qneg(b))
qmul=lambda a,b:(a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
qscale=lambda a,b:(a[0]*b,a[1]*b)
def qinv(a):
 d=a[0]**2+a[1]**2
 return a[0]/d,-a[1]/d
uno=(Q(1),Q(0));zero=(Q(0),Q(0));z=(Q(3,5),Q(4,5));den=qinv(qsub(uno,z))
ZP=[uno]
for i in range(141):ZP.append(qmul(ZP[-1],z))
cuts=[]
for a,b in ((1,7),(6,12),(3,78),(11,139)):
 # The finite geometric weighted kernel, including both ends. Trapezoid
 # at arbitrary indices (not at cycles) and the actual time center.
 c=Q('63.209155810178025');t0=900-c;dt=Q(1,1000)
 ker=qmul(qsub(ZP[a],ZP[b+1]),den)
 nker=qadd(qmul(qsub(qscale(ZP[a],a),qscale(ZP[b+1],b+1)),den),
           qmul(qmul(qsub(ZP[a+1],ZP[b+2]),den),den))
 raw=qadd(qscale(ker,t0),qscale(nker,dt))
 end=qscale(qadd(qscale(ZP[a],t0+a*dt),qscale(ZP[b],t0+b*dt)),Q(1,2))
 want=zero
 for j in range(a,b+1):
  weight=(t0+j*dt)*(Q(1,2) if j in (a,b) else 1)
  want=qadd(want,qscale(ZP[j],weight))
 assert qsub(raw,end)==want
 cuts.append([a,b])
out={"extremos_geometricos_cortes_finito_control_exacto":cuts,"enlace_FV_q1_exacta":str(origin),"regular_origen_y_cara_r60":face_audits,"Green_archivado_control_plane_en_intervalo_abierto":checks,
     "bloques_reservados_solo_control_de_identidad_finita":fold,
     "bloques_usados_para_constantes":False}
Path(sys.argv[3]).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
