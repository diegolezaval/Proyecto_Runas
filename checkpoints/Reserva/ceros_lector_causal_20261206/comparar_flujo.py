"""Finite archive control of pole deflation; include its cross term with the remaining reader."""
import sys,json
from pathlib import Path
import numpy as np
from controles import flux,DT,H
from adquirir import RADS
from cotejar import read,moments
C=4*np.pi*60**2/H
def complex_pair(a):return np.clongdouble(a[0])+np.clongdouble(1j)*np.longdouble(a[1])
def pole_response(raw,phaseinfo):
    vals=[]
    n=np.arange(len(raw)+2,dtype=np.longdouble)
    for k,key in enumerate(('Phi','chi')):
        q=raw[:,:,0]+1j*raw[:,:,1] if k==0 else raw[:,:,2]
        v=raw[-1,:,3]+1j*raw[-1,:,4] if k==0 else raw[-1,:,5]
        # Match the exact endpoint convention in cotejar.read() solely for
        # reconstructing the archived finite trace. Not used for the pole projection.
        qp=np.concatenate((np.zeros((1,2)),q,(q[-2]+2*DT*v)[None,:]))
        p=np.zeros_like(qp,dtype=np.clongdouble)
        for d in phaseinfo[key]['polos']:
            theta=np.longdouble(d['theta'])
            osc=np.exp(np.clongdouble(1j)*theta*n)
            a=complex_pair(d['amplificador'])
            k1,k2=(np.longdouble(d[x]) for x in ('k1','k2'))
            y=a*osc.conj()*np.cumsum((qp[:,1]-k2*qp[:,0])*osc,dtype=np.clongdouble)
            p[:,0]+=k1*y;p[:,1]+=y
        if k:p=p.real
        vals.extend((p[1:-1],(p[2:]-p[:-2])/(2*DT)))
    return vals
def cross(l,k):
    q,v,z,w=l;p,s,x,y=k
    E=(v.sum(1).conj()*np.diff(p,axis=1)[:,0]+s.sum(1).conj()*np.diff(q,axis=1)[:,0]).real
    E+=.5*(w.sum(1)*np.diff(x,axis=1)[:,0]+y.sum(1)*np.diff(z,axis=1)[:,0])
    Q=2*(q[:,0].conj()*p[:,1]+p[:,0].conj()*q[:,1]).imag
    return C*np.column_stack((E,Q))
def calc(d,pol):
    out={}
    for name,t0 in (('original',0),('adelantada',-384)):
        raw=np.load(d/f'{name}.npy',mmap_mode='r')[:,[RADS.index(i) for i in (59.9875,60.0125)],:]
        rd=read(raw,raw[-1],2.10)
        p=pole_response(raw,pol['pulso'][name])
        rest=[a-b for a,b in zip(rd,p)]
        E=flux(*rd);P=flux(*p);R=flux(*rest);X=cross(p,rest)
        out[name]={'max_error_cierre':float(np.max(abs(E-(P+R+X)))),'tramos':{}}
        t=t0+DT*np.arange(1,len(raw)+1)
        for lo,hi in ((t[0],900),(240,540),(540,600),(600,700),(700,800),(800,900)):
            ss=(t>=lo-1e-9)&(t<=hi+1e-9)
            out[name]['tramos'][f'{lo:g}_{hi:g}']={}
            for key,F in (('total',E),('polos',P),('sin_polos',R),('interferencia_explicita',X),('cambio_por_polos',P+X)):
                s,nn=moments(F[ss],t[ss])
                out[name]['tramos'][f'{lo:g}_{hi:g}'][key]={'firmado':s.astype(float).tolist(),'L1':nn.astype(float).tolist()}
    return out
if __name__=='__main__':
    print(json.dumps(calc(Path(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text())),indent=2,sort_keys=True,allow_nan=False))
