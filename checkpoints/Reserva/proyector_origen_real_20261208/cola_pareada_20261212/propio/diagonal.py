"""Quantify the spurious discrete diagonal, not a physical integral."""
from pathlib import Path
import json,sys
import mpmath as mp
import numpy as np
from pares_fisicos import load,C,h,dprod
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'paquete'/'Reserva_cola_pareada_db593dbc'))
from complementaria import par
mp.mp.dps=90
root,out=map(Path,sys.argv[1:3])
N=int(sys.argv[3]); n=900000
Λ=mp.mpf('2e-21')
K,M=par(32,Λ,0,inicio=n)
R=[]
for field in ('chi','Phi'):
 f=.5 if field=='chi' else 1
 th,k,Z=load(root,field,N)
 ra,la=Z.transpose(1,0,2)
 X=ra-la; V=(-1j*np.sin(th)/h)*(ra+la)
 norm=1-(1-np.cos(th))/3
 Xe=dprod(X,V).real*norm
 Xq=dprod(la,ra).imag*norm if field=='Phi' else np.zeros(len(th))
 pE=float(C*f*Xe.sum())
 pQ=float(2*C*Xq.sum())
 # For the full fraction, s averaged at fixed frequency is exactly 1/2.
 R.append(dict(field=field,prefactor_E=pE,prefactor_Q=pQ,contra_diagonal_E=mp.nstr(K*pE,15),
    contra_diagonal_Q=mp.nstr(K*pQ,15),
    contra_diagonal_M=mp.nstr((M+mp.mpf('.0005')*K)*pE,15),
    ratio_to_shared=mp.nstr(abs((M+mp.mpf('.0005')*K)*pE)/mp.mpf('6.53662e-6'),10)))
out.write_text(json.dumps(dict(serie_infinita_muestreada_no_es_integral=True,N=N,rows=R,K=mp.nstr(K,15),M=mp.nstr(M,15)),sort_keys=True,indent=2)+'\n')
