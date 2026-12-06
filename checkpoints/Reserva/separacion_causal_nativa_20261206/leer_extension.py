"""Read R1024 intact vacuum pair after archive acquisition; does not integrate M2."""
import sys,time,json,os
from pathlib import Path
import numpy as np
from scipy.fft import fft,ifft,rfft,irfft,next_fast_len
from controles import DT,H,x,left,right,port,flux,M0
from adquirir import RADS,NPROBE
from lector import transfer
def fsum(v,t,start,end):
    # Summing columns contiguously gives pairwise reduction: tiny tail terms
    # otherwise disappear when added in sequence onto the large carrier budget.
    i=(t>=start-1e-9)&(t<=end+1e-9)
    z=np.ascontiguousarray(np.column_stack([v[i],(t[i]-M0)*v[i,0]]).T)
    return dict(firmado=np.trapezoid(z,dx=DT,axis=-1).tolist(),
                L1=np.trapezoid(abs(z),dx=DT,axis=-1).tolist())
CUTS=(105,125,156,240,260,280,300,400,540,600,700,800,900)

def read(dir,name,old):
    meta=json.loads((dir/f'{name}_completo.json').read_text()); R=float(meta['radio']); t0=int(meta['inicio'])
    raw=np.load(dir/f'{name}.npy',mmap_mode='r')
    M=len(raw); t=t0+DT*np.arange(1,M+1)
    trace=np.load(old/f'{name}_traza.npy',mmap_mode='r')
    delta=0.;s=0;exact=True
    for i in range(0,len(trace),12000):
        a=np.asarray(raw[i:i+12000,:NPROBE]); b=trace[i:i+12000,:NPROBE*6].reshape(-1,NPROBE,6)
        delta=max(delta,float(np.max(abs(a-b))))
        s+=len(a);exact=exact and np.array_equal(a,b)
    result={'meshes_prefix':dict(rows=s,eq_exacto=exact,max_campo_y_velocidad=delta)}
    # Native envelope near wall, along three independent far probes.
    outer=np.asarray(raw[:,-3:])
    P=np.linalg.norm(outer[...,:3],axis=-1); V=np.linalg.norm(outer[...,3:],axis=-1)
    masks={'hasta_0':(t<=0),'hasta_100':(t<=100),'hasta_240':(t<=240),'hasta_600':(t<=600),'hasta_900':(t<=900)}
    result['guardas_magnitud']={key:{'r':meta['radios'][-3:],'q':np.max(P[ts],axis=0).tolist(),
                               'v':np.max(V[ts],axis=0).tolist()} for key,ts in masks.items() if np.any(ts)}
    segs=[(t[0],c) for c in CUTS]+[(240,300),(300,540),(540,600),(600,700),(700,800),(800,900),(600,900)]
    def tables(z):
        return {f'{lo:.3f}_{hi}':fsum(z,t,lo,min(hi,t[-1])) for lo,hi in segs}
    ex=[]
    for factor,damp in ((2.60,23.),(2.10,23.)):
        N=next_fast_len(round(factor*(M+2)));alpha=damp/N
        angle=2*np.pi*np.arange(N)/N
        wfull=np.exp(-alpha-1j*angle); ew=np.exp(-alpha*np.arange(M+2))
        ids=[RADS.index(u) for u in (59.9875,60.0125)]
        ras=[]
        for k,m in ((0,1),(1,100)):
            q,v=(raw[:,ids,0]+1j*raw[:,ids,1],raw[:,ids,3]+1j*raw[:,ids,4]) if k==0 else (raw[:,ids,2],raw[:,ids,5])
            qp=np.concatenate((np.zeros((1,2)),q,(q[-2]+2*DT*v[-1])[None,:]),axis=0)
            w=wfull if k==0 else wfull[:N//2+1]
            FFT=fft if k==0 else rfft
            inv=ifft if k==0 else irfft
            Z=FFT(qp*ew[:,None],n=N,axis=0,workers=1)
            root=transfer(w,m)
            a=(1/w+w-2)/DT**2+m*m
            dl=a+left[0]+right[0]-left[0]*root*x[0]/(x[0]-H)
            for j in range(1,160):dl=a+left[j]+right[j]-left[j]*right[j-1]/dl
            K1=right[159]/dl
            dr=a+left[239]+right[239]-right[239]*root*x[239]/x[240]
            for j in range(238,159,-1):dr=a+left[j]+right[j]-right[j]*left[j+1]/dr
            K2=left[160]/dr
            z=(Z[:,1]-K2*Z[:,0])/(1-K1*K2)
            qin=inv(np.c_[K1*z,z],n=N,axis=0,workers=1)[:M+2]/ew[:,None]
            ras.append((qin[1:-1],(qin[2:]-qin[:-2])/(2*DT),q,v))
        (q,v,qtot,vtot),(zz,ww,ztot,wtot)=ras
        y=flux(q,v,zz,ww)
        echi=flux(np.zeros_like(q),np.zeros_like(v),zz,ww)
        F=flux(qtot,vtot,ztot,wtot); O=flux(qtot-q,vtot-v,ztot-zz,wtot-ww)
        st=(t>=300)&(t<=540)
        vest={'qPhi_max':float(np.max(abs(q[st]))),'vPhi_max':float(np.max(abs(v[st]))),
              'qChi_max':float(np.max(abs(zz[st]))),'vChi_max':float(np.max(abs(ww[st]))),
              'qPhi_L2_dt_max_por_celda':float(np.max(np.sqrt(np.trapezoid(abs(q[st])**2,dx=DT,axis=0)))),
              'vPhi_L2_dt_max_por_celda':float(np.max(np.sqrt(np.trapezoid(abs(v[st])**2,dx=DT,axis=0))))}
        ex.append(dict(entrada=tables(y),chi=tables(echi),cruce=tables(F-y-O),N=N,damp=damp,
                       sondas_intervalo_lectura=vest))
    result['resultados']=ex
    result['nota_guarda']='Las sondas exteriores observan magnitudes, no una cota del eco no lineal ni de la cola infinita.'
    return result
if __name__=='__main__':
    ti=time.monotonic()
    d,name,o=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    f=read(d,name,o);f['segundos']=time.monotonic()-ti
    Path(sys.argv[4]).write_text(json.dumps(f,indent=2,sort_keys=True,allow_nan=False)+'\n')
