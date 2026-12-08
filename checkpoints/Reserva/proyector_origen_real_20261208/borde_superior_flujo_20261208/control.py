"""Controles independientes: kappa racional, prefijo puro y flujo nativo."""
import hashlib
import json
import sys
from fractions import Fraction as F
from pathlib import Path
import numpy as np
import mpmath as mp
from borde import transfer
src=open(sys.argv[2]); res=json.load(src); src.close()
h=F(1,40)
x=[60+(i-160+F(1,2))*h for i in range(241)]
l=[(a-h/2)**2/(h*h*(a*a+h*h/12)) for a in x]
r=[(a+h/2)**2/(h*h*(a*a+h*h/12)) for a in x]
p=l[0]+r[0]-6400+l[0]*x[0]/(x[0]-h)
for i in range(1,160):
 p=l[i]+r[i]-6400-l[i]*r[i-1]/p
exact=r[159]/p
lo,hi=(F(i) for i in res['geometria']['kappa'])
assert lo<=exact<=hi
hashint=lambda n:hashlib.sha256(abs(n).to_bytes((n.bit_length()+7)//8,'big')).hexdigest()
R=[]
for rho in (1j,-1j):
 k1,k2=transfer(rho)
 R.append(k1/(1-k1*k2))
jump=R[0]-R[1]
assert abs(jump-1.00041675349j)<1e-10
rng=np.random.default_rng(473)
N=125
me={}
K=float(exact)
for name,gamma in [('Phi',1),('chi',.5)]:
 a=rng.normal(size=(N,2))+1j*rng.normal(size=(N,2))
 if name=='chi':a=a.real
 x=a[:,1]; y=a[:,0]; d=y-K*x
 dt=.001
 v=(a[2:]-a[:-2])/(2*dt);dv=v[:,0]-K*v[:,1]
 X=x[1:-1]; D=d[1:-1]; VX=v[:,1]
 e=gamma*np.real(np.conj(v.sum(axis=1))*(X-y[1:-1]))
 q=2*np.imag(np.conj(y[1:-1])*X)
 B=gamma/2*np.real(np.conj(x[:-1])*x[1:]-np.conj(y[:-1])*y[1:])
 ob=gamma*np.real(np.conj(dv)*X-np.conj(VX)*D)
 ee=(B[1:]-B[:-1])/dt+ob
 qq=2*np.imag(np.conj(D)*X)
 errE=max(abs(e-ee)); errQ=max(abs(q-qq))
 moments=[]
 for aa,bb in [(1,3),(3,17),(19,116),(5,123)]:
  W=(np.arange(aa,bb+1)*dt+900-63.209155810178025)
  W[[0,-1]]*=.5
  discrete=W@((e*dt)[aa-1:bb])
  via=W[-1]*B[bb]-W[0]*B[aa-1]-(np.diff(W)@B[aa:bb])+W@(dt*ob[aa-1:bb])
  moments.append(abs(discrete-via))
 assert errE<1e-11 and errQ<1e-13 and max(moments)<1e-10
 me[name]={"error_E_normalizada_por_C":errE,"error_Q_normalizada_por_C":errQ,
           "error_max_M_normalizado_por_C_cortes_arbitrarios":max(moments)}
out={"kappa_racional_huella_modulos_num_den":[hashint(exact.numerator),hashint(exact.denominator)],
     "kappa_es_negativo":exact<0,"regresion_salto_prefijo_puro_izquierda":[float(jump.real),float(jump.imag)],
     "flujos_control":me}
if len(sys.argv)>4:
 old=json.load(open(sys.argv[4]))
 out["bloques_reservados_solo_control_closure_archivada"]={n:{k:v["cierre_EQM"] for k,v in rama["bloques"].items() if k in ("600_700","700_800","800_899.999")} for n,rama in old.items()}
Path(sys.argv[3]).write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
