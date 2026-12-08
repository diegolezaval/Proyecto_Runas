"""Independent finite reference for the Green pairing, plus held-out ledger."""
import json,sys
from pathlib import Path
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
a=1600/np.sqrt(1-1/(3*np.arange(1,N+1,dtype=float)**2));d=3200+1600/D
L=6400-6400*np.sin(k/2)**2
raw=np.zeros((N,2));raw[:2501]=bits[:2].T
t=np.sqrt(D/192000)*np.where(i%2,-1,1)
rhs=t[:,None]*raw
m=np.zeros((3,N),complex);m[1]=d-L
m[0,1:]=a[:-1];m[2,:-1]=a[:-1]
m[1,-1]+=a[-1]*np.exp(1j*k)
G=solve_banded((1,1),m,rhs,check_finite=False)/t[:,None]
from par import weights
w=np.stack(weights(N,True)[4:6]);vec=np.array([a['vec'][159:161] for a in amp])
D=G[2399:2401]-vec.T@(w@G)
# Add full analytic plane tails (the r/sqrt(w) variation is tiny here)
# independently using a direct sum for the fast-decaying root and a
# summation-by-parts remainder for the root too close to 1.
for h,b in enumerate(amp):
 rho=b['rho']
 cR=b['tip'][1]*b['vec'][-1]/2479.5/b['norm']
 cL=b['tip'][0]*b['vec'][0]/2240.5/b['norm']
 SymJ=G[-1]*t[-1]*np.exp(1j*k)
 beta=-rho*np.exp(1j*k)
 Q=(cR*rho**(N-2479)-cL*rho**(N+2241))*((-1)**N)
 D-=vec[h,:,None]*(Q*np.sqrt(64000)*SymJ/(1-beta))[None,:]
checks=[]
for j in range(2):
 for h in range(2):
  a,b=M[j][0][h]; z=a+b
  val=D[h,j]
  assert low(z.real)<=val.real<=high(z.real) and low(z.imag)<=val.imag<=high(z.imag),(h,j,complex(val),z)
  checks.append({"cara":h,"fuente":j,"valor_independiente":[float(val.real),float(val.imag)]})
data=json.load(open(sys.argv[2]))
fold={}
for n,q in data.items():
 fold[n]={k:v["cierre_EQM"] for k,v in q["bloques"].items() if k in ("600_700","700_800","800_899.999")}
out={"Green_archivado_control_plane_en_intervalo_abierto":checks,
     "bloques_reservados_solo_control_de_identidad_finita":fold,
     "bloques_usados_para_constantes":False}
Path(sys.argv[3]).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
