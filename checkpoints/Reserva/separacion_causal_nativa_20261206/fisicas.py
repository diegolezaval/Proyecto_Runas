"""Causal zero-state transfer for physical archives and comparison with measured r62."""
import json,sys,time,os
from pathlib import Path
import numpy as np
from scipy.fft import fft,ifft,rfft,irfft,next_fast_len
from controles import DT,H,x,left,right,port,flux
from adquirir import RADS,initial,OFF
from lector_reloj import unpack,fsum
from lector import transfer

def run(folder,name,verify):
    t0=0 if name=='original' else -384
    trace=np.load(folder/(name+'_traza.npy'),mmap_mode='r')
    force=np.load(folder/(name+'_fuerza.npy'),mmap_mode='r')
    fpath=folder/(name+'_fuerza_por_sonda.npy')
    trans=np.load(fpath,mmap_mode='r') if fpath.exists() else None
    M=len(trace); N=next_fast_len(round(1.72*(M+2))); jj=np.arange(N); alpha=float(os.getenv("CAUSAL_ALPHA_N","23"))/N
    ids=[RADS.index(r) for r in (59.9875,60.0125,61.9875,62.0125)]
    cl=np.arange(1,len(x)+1)+OFF
    # Recall native q,v at the actual launch, including the advanced collar on the exterior side.
    q0,v0=initial(name); a0=q0[:,cl]
    r2=a0[0]**2+a0[1]**2
    f0=np.stack((-(198*r2+np.sqrt(2e6)*a0[2]+50*a0[2]**2)*a0[0],
                 -(198*r2+np.sqrt(2e6)*a0[2]+50*a0[2]**2)*a0[1],
                 -100*r2*a0[2]-np.sqrt(2e6)*r2))
    acc0=right*(q0[:,cl+1]-a0)-left*(a0-q0[:,cl-1])-np.array([1.,1.,1e4])[:,None]*a0+f0
    rem0=v0[:,cl]/DT+f0-.5*acc0
    t=t0+DT*np.arange(1,M+1)
    ea=np.exp(-alpha*np.arange(M+2)); wa=np.exp(-alpha-2j*np.pi*jj/N)
    ans=[]; wa_result=[]
    for case in (0,1):
        b=0 if not case else 2
        q,v,z,w=unpack(trace,b)
        rec=[]
        for rfield in (0,1):
            m=100 if rfield else 1
            W=wa[:N//2+1] if rfield else wa
            FF=rfft if rfield else fft
            II=irfft if rfield else ifft
            root=transfer(W,m)
            # Algebraic symbol for dt^-2 times second centered difference.
            A=(1/W+W-2)/DT**2+m*m
            qphys,vphys=(z,w) if rfield else (q,v)
            ini=q0[2] if rfield else q0[0]+1j*q0[1]
            qf0=ini[cl[0]+np.array([159,160,239,240])]
            qp=np.concatenate((qf0[None,:],qphys[:,ids],(qphys[-2,ids]+2*DT*vphys[-1,ids])[None,:]),axis=0)
            T=FF(qp*ea[:,None],n=N,axis=0,workers=1)
            def re(X):return II(X,n=N,axis=0,workers=1)[:M+2]/ea.reshape((-1,)+(1,)*(X.ndim-1))
            d=A+left[0]+right[0]-left[0]*root*x[0]/(x[0]-H)
            for j in range(1,160):d=A+left[j]+right[j]-left[j]*right[j-1]/d
            KL=right[159]/d
            d160=A+left[160]+right[160]-right[160]*root*x[160]/x[161]
            d=A+left[239]+right[239]-right[239]*root*x[239]/x[240]
            rhs=right[239]*(T[:,3]-root*x[239]/x[240]*T[:,2])
            # The same outer-face term uses only the two native probes at r62.
            def fr(j0,j1):
                j=slice(j0,j1)
                if trans is not None:
                    s=trans[case,2,j] if rfield else trans[case,0,j]+1j*trans[case,1,j]
                else:
                    s=(force[:,case,j,2] if rfield else force[:,case,j,0]+1j*force[:,case,j,1]).T
                return FF(np.ascontiguousarray(s*ea[None,:M]),n=N,axis=1,workers=1).T*W[:,None]
            dface62=None
            if verify:
                l0=a0[2] if rfield else a0[0]+1j*a0[1]
                l1=rem0[2] if rfield else rem0[0]+1j*rem0[1]
                for e in range(240,160,-8):
                    table=fr(e-8,e)
                    for j in range(e-1,e-9,-1):
                        if j<239:
                            rhs=right[j]*rhs/d
                            d=A+left[j]+right[j]-right[j]*left[j+1]/d
                        rhs+=table[:,j-(e-8)]+(1/W-1)*l0[j]/DT**2+l1[j]
                dface62=d.copy()
            else:
                for j in range(238,159,-1):d=A+left[j]+right[j]-right[j]*left[j+1]/d
            KR=left[160]/d
            KR0=left[160]/d160
            R0=np.array(x[port])
            KRcal=root*R0[0]/R0[1]
            KLcal=root*R0[1]/R0[0]
            pairs=[(KL,KR),(KL,KR0),(KLcal,KRcal)]
            def start(kL,kR):
                aR=(T[:,1]-kR*T[:,0])/(1-kL*kR)
                aL=kL*aR
                return re(np.c_[aL,aR])
            fields=[start(pl,pr) for pl,pr in pairs]
            cellcheck={}
            if verify:
                RR=rhs/dface62
                direct62=RR/(1-KR*KL)
                predicted=(re(np.c_[KL*direct62,direct62]))
                cellcheck={'r62_desde_cara_menos_desde_r60_qmax':float(np.max(abs((predicted-fields[0])[:-1]))),
                           'r62_desde_cara_menos_desde_r60_vmax':float(np.max(abs((predicted[2:]-predicted[:-2]-fields[0][2:]+fields[0][:-2])/(2*DT))))}
                fields.append(predicted)
            cellcheck['velocidad_guardada_menos_centrada_ambas_caras_max']=float(np.max(abs(vphys[:,ids]-(qp[2:]-qp[:-2])/(2*DT))))
            rec.append((fields,cellcheck))
        z0=np.zeros((M,2))
        def syn(z):return z[1:-1],(z[2:]-z[:-2])/(2*DT)
        ph,ch=rec[0][0],rec[1][0]
        values=[]
        f0sig=None
        Qp,Vp,Zp,Wp=syn(ph[0])[0],syn(ph[0])[1],syn(ch[0])[0],syn(ch[0])[1]
        p_in=flux(Qp,Vp,Zp,Wp)
        measured=flux(q[:,ids[:2]],v[:,ids[:2]],z[:,ids[:2]],w[:,ids[:2]])
        p_out=flux(q[:,ids[:2]]-Qp,v[:,ids[:2]]-Vp,z[:,ids[:2]]-Zp,w[:,ids[:2]]-Wp)
        for p,c in zip(ph,ch):
            qp,vp=syn(p);qz,vz=syn(c)
            f=flux(qp,vp,qz,vz); fc=flux(z0,z0,qz,vz)
            win=lambda sig:{str(lo):fsum(sig,t,lo,t[-1]) for lo in (float(t[0]),125,156) if lo<t[-1]}
            values.append({'total_causal':win(f),'chi_sola_causal':win(fc),'diferencia_del_metodo_base':win(f-p_in)})
        ans.append(dict(definiciones=['r62_desde_r60','r60_desde_r60','plana_calibrada','r62_cara_fuerzas'][0:len(values)], resultados=values,
                    comprobacion=dict(Phi=rec[0][1],chi=rec[1][1]),cruce_causal=win(measured-p_in-p_out)))
    return {'inicio':t0,'fin':float(t[-1]),'N':N,'amortiguamiento':alpha,'caras_y_fuerzas':bool(verify),'ramas':ans}
if __name__=='__main__':
    t0=time.monotonic(); a=run(Path(sys.argv[1]),sys.argv[2],bool(int(sys.argv[3])))
    a['segundos']=time.monotonic()-t0
    Path(sys.argv[4]).write_text(json.dumps(a,indent=2,sort_keys=True,allow_nan=False)+'\n')
