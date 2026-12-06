"""Check the frozen finite envelope against held-out native archive, without fitting."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.fft import fft,ifft,rfft,irfft,next_fast_len
from lector import transfer
from controles import DT,H,x,left,right,flux
from adquirir import RADS
C0=63.20915581
def read(raw,velocity_last,factor):
    M=len(raw);N=next_fast_len(round(factor*(M+2)));alpha=23/N
    wfull=np.exp(-alpha-2j*np.pi*np.arange(N)/N);ew=np.exp(-alpha*np.arange(M+2))
    obs=[]
    for k,m in ((0,1),(1,100)):
        q=raw[:,:,0]+1j*raw[:,:,1] if k==0 else raw[:,:,2]
        v=velocity_last[:,3]+1j*velocity_last[:,4] if k==0 else velocity_last[:,5]
        qp=np.concatenate((np.zeros((1,2)),q,(q[-2]+2*DT*v)[None,:]),axis=0)
        w=wfull if k==0 else wfull[:N//2+1]
        FFT,inv=(fft,ifft) if k==0 else (rfft,irfft)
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
        obs.extend((qin[1:-1].copy(),(qin[2:]-qin[:-2])/(2*DT)))
    return obs
def add(a,b):return [z+w for z,w in zip(a,b)]
def subtract(a,b):return [z-w for z,w in zip(a,b)]
def split(a):
    p,v,z,w=a
    return p[:,0],p[:,1],v.sum(1),p[:,1]-p[:,0],w.sum(1),z[:,1]-z[:,0]
def norm(s,weight):
    return np.sqrt(np.trapezoid(weight*abs(s)**2,dx=DT))
def bound(a,b,wt):
    C=4*np.pi*60**2/H
    ap,ar,av,ad,azv,azd=(norm(z,wt) for z in split(a))
    bp,br,bv,bd,bzv,bzd=(norm(z,wt) for z in split(b))
    return C*np.array([av*bd+.5*azv*bzd,2*ap*br])
def f(a):return flux(*a)
def cut(a,sl):return [x[sl] for x in a]
def moments(g,t):
    Z=np.ascontiguousarray(np.column_stack((g,(t-C0)*g[:,0])).T)
    return np.trapezoid(Z,dx=DT,axis=1),np.trapezoid(abs(Z),dx=DT,axis=1)
def run(d,out):
    result={}
    ids=[RADS.index(r) for r in (59.9875,60.0125)]
    for name,t0 in [('original',0),('adelantada',-384)]:
        print('leyendo',name,flush=True)
        old=np.load(d/f'{name}.npy',mmap_mode='r')[:,ids,:].copy()
        start=round((600-t0)/DT)
        free=np.load(out/f'{name}_libre.npy')
        assert len(old)-start==len(free)
        linear=old.copy();linear[start:]=free
        H1=read(linear,linear[-1],2.10)
        F1=read(old,old[-1],2.10)
        H2=read(linear,linear[-1],2.60)
        F2=read(old,old[-1],2.60)
        err_prefix={}
        for k,arr in enumerate(subtract(H1,F1)):
            err_prefix[str(k)]=float(np.max(abs(arr[:start-1])))
        R1=subtract(F1,H1)
        ret={}
        for lo in (600,700,800):
            sl=slice(round((lo-t0)/DT)-1,round((lo+100-t0)/DT))
            t=t0+DT*np.arange(sl.start+1,sl.stop+1)
            h,r,v=cut(H1,sl),cut(R1,sl),cut(F1,sl)
            fH,fR,fT=f(h),f(r),f(v)
            entries={'observado':fT,'libre':fH,'residuo_cuadratico':fR,'interferencia':fT-fH-fR}
            rr={k:{j:a.tolist() for j,a in zip(('firmado','L1'),moments(y,t))} for k,y in entries.items()}
            rules=lambda wt:[bound(h,h,wt),bound(h,r,wt)+bound(r,h,wt),bound(r,r,wt)]
            b,c=rules(np.ones(len(t))),rules(t-C0)
            B=np.array([[b0[0],b0[1],c0[0]] for b0,c0 in zip(b,c)])
            rr['cauchy_E_Q_M_por_termino']=B.tolist()
            rr['cauchy_E_Q_M_total']=B.sum(0).tolist()
            measured=rr['observado']['L1']
            rr['cubre_L1_total']=bool(np.all(B.sum(0)>=measured))
            rr['contraste_de_contorno_total']=abs(moments(f(cut(F2,sl)),t)[0]-moments(fT,t)[0]).tolist()
            rr['contraste_de_contorno_libre']=abs(moments(f(cut(H2,sl)),t)[0]-moments(fH,t)[0]).tolist()
            ret[str(lo)]=rr
        t=t0+DT*np.arange(1,len(old)+1)
        sums=moments(f(F1),t)[0]
        result[name]={'tramos':ret,'total_900_E_Q_M':sums.tolist(),'centroide_propio':float(C0+sums[2]/sums[0]),
          'max_cambio_prefijo_al_sustituir_despues_de_600':err_prefix}
    (out/'CONTRASTE.json').write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
