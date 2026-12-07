"""Reads visible fixture only. Uses total FV initial projections and native total force."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.signal import lfilter
from scipy.fft import fft,ifft,next_fast_len
from calibracion import t,dt,factors
from modos import all_modes
M=all_modes();V=np.stack([j['vec'][159:161] for j in M])
def integrate(s,q,v,mu):
    a=2-dt**2*mu
    head=np.array([q, (a/2)*q+dt*v+.5*dt**2*s[0]],dtype=np.result_type(s,q,v))
    f,_=lfilter([dt**2],[1,-a,1],s[1:-1],zi=[a*head[1]-q,-head[1]])
    return np.r_[head,f]
def bound(s,q,v,m):
    return np.column_stack([integrate(s[:,i],q[i],v[i],b['aux'][str(m)]['mu']) for i,b in enumerate(M)])@V
def hist(q,m,Le):
    # Published historical/collar transfer, without the rejected pole-kernel deflation.
    # Hold contour fixed across comparisons. Padding is unobserved zero, not new history.
    alpha=19./Le
    z=np.exp(-alpha-2j*np.pi*np.arange(Le)/Le)
    k1,k2,_=factors(z,m)
    g=np.exp(-alpha*np.arange(len(q)))
    Z=fft(q*g[:,None],n=Le,axis=0,workers=1)
    y=(Z[:,1]-k2*Z[:,0])/(1-k1*k2)
    reading=ifft(np.c_[k1*y,y],axis=0,workers=1)[:len(q)]/g[:,None]
    return reading if m==1 else reading.real
def run(root,name):
    with np.load(root/f'visible_{name}.npz') as d:
        rows=[{k:d[f'{k}_{i}'] for k in ('q','s','q0','v0')} for i in (0,1)]
    c=np.searchsorted(t,231-1e-9)+2;e=np.searchsorted(t,240-1e-9)+2
    Le=next_fast_len(int(2.45*e))
    results={}
    for i,(m,obs) in enumerate(zip((1,100),rows)):
        b=bound(obs['s'][:e],obs['q0'],obs['v0'],m);p=hist(obs['q'][:e]-b,m,Le)
        ba=bound(obs['s'][:c],obs['q0'],obs['v0'],m);pa=hist(obs['q'][:c]-ba,m,Le)
        # Keep the one sample needed for centered native velocity at tau231.
        s2=obs['s'][:e].copy(); q2=obs['q'][:e].copy()
        s2[c:]+=4e-7; q2[c:]+=1e-7
        bp=bound(s2,obs['q0'],obs['v0'],m);pp=hist(q2-bp,m,Le)
        results.update({f'{k}_{i}':val for k,val in dict(b=b,p=p,pa=pa,pp=pp[:c],ba=ba,bp=bp[:c]).items()})
    np.savez(root/f'lectura_{name}.npz',**results)
if __name__=='__main__':
    for name in ('A','B'):run(Path('datos'),name)
