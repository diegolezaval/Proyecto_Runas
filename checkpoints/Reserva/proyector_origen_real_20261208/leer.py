"""Blind reader. Input via explicit visible path only."""
import sys
from pathlib import Path
import numpy as np
from scipy.fft import fft,ifft,next_fast_len
from calibracion import t,factors
from lector_proyectado import bound
ROOT=Path(sys.argv[1])
c=np.searchsorted(t,231-1e-9)+2; e=np.searchsorted(t,240-1e-9)+2
Le=next_fast_len(int(2.45*e));alpha=19./Le
cache={}
def hist(q,m):
    if m not in cache:
        z=np.exp(-alpha-2j*np.pi*np.arange(Le)/Le)
        k1,k2,_=factors(z,m)
        den=1-k1*k2
        cache[m]=[k1,k2,den]
    k1,k2,den=cache[m]
    g=np.exp(-alpha*np.arange(len(q)))
    S=fft(q*g[:,None],n=Le,axis=0,workers=1)
    y=(S[:,1]-k2*S[:,0])/den
    a=ifft(np.c_[k1*y,y],axis=0,workers=1)[:len(q)]/g[:,None]
    return a if m==1 else a.real
for path in sorted(ROOT.glob('visible_*.npz')):
    res={}
    with np.load(path) as d:
        for i,m in enumerate((1,100)):
            q,s,q0,v0=[d[f'{k}_{i}'] for k in ('q','s','q0','v0')]
            if any(np.any(a) for a in (q,s,q0,v0)):
                p=hist(q-bound(s,q0,v0,m),m)
                p0=hist(q[:c]-bound(s[:c],q0,v0,m),m) if path.stem[-1] in 'AB' else p[:c]
            else:p=q;p0=q[:c]
            res[f'p_{i}']=p;res[f'c_{i}']=p0
    np.savez(str(path).replace('visible_','lectura_'),**res)
