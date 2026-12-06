"""Two-way native FV control, from a larger exact spectrum cropped at finite endpoints."""
import json,time,sys
from pathlib import Path
import numpy as np
from scipy.fft import ifft
from controles import DT,H,x,dx,port,flux,wave,forced
from lector_reloj import IP,fsum,do

NF=640000
omega=2*np.pi*np.arange(NF//2)*1./(DT*NF)
class Fixture:
    origin=60
    fin=240
    truth_origin=-80
    def __init__(self):
        ti=np.round((self.origin-self.truth_origin)/DT).astype(int)
        tf=np.round((self.fin-self.truth_origin)/DT).astype(int)
        self.indices=np.arange(ti+1,tf+1)
        self.t=self.truth_origin+DT*self.indices
        phase=lambda j,peak: np.exp(-1j*omega[j]*(peak-self.truth_origin))
        slow=np.flatnonzero((omega>1.0002)&(omega<1.116))
        pulse=np.flatnonzero(abs(omega-3.2)<.28)
        fc=np.flatnonzero(abs(omega-2.14)<.35)
        self.profile0=np.exp(-((dx-1.20)/.22)**2); self.profile0[(dx<.57)|(dx>1.9)]=0
        self.profile1=np.exp(-((dx-.55)/.35)**2); self.profile1[abs(dx)>1.55]=0
        S=(np.exp(-.5*((omega[slow]-1.024)/.018)**2)*phase(slow,180)*np.exp(.7j))
        U=(np.exp(-.5*((omega[pulse]-3.2)/.071)**2)*phase(pulse,231))
        SF=(np.exp(-.5*((omega[slow]-1.033)/.023)**2)*phase(slow,184)*np.exp(1.2j))
        CF=(np.exp(-.5*((omega[fc]-2.14)/.09)**2)*phase(fc,231)*np.exp(.8j))
        D=np.stack([a*wave(omega[j])[:,0] for j,a in zip(slow,S)])
        B=np.stack([a*wave(omega[j])[:,1] for j,a in zip(pulse,U)])
        P=np.stack([forced(omega[j],1,self.profile0*a,'independent') for j,a in zip(slow,SF)])
        C=np.stack([forced(omega[j],100,self.profile1*a,'independent') for j,a in zip(fc,CF)])
        def traces(j,amps,real=False):
            tmp=np.zeros((NF,amps.shape[1]),complex)
            tmp[j]=amps
            q=ifft(tmp,axis=0,workers=1)[self.indices]
            tmp[j]*=(1j*np.sin(omega[j]*DT)/DT)[:,None]
            v=ifft(tmp,axis=0,workers=1)[self.indices]
            return (2*q.real,2*v.real) if real else (q,v)
        def read(j,a,cj=None,ca=None):
            q,v=traces(j,a[:,port]); z,w=traces(cj,ca[:,port],True) if cj is not None else (np.zeros(q.shape),)*2
            zf=flux(q,v,z,w)
            v=fsum(zf,self.t,self.t[0],self.fin)
            v['centroide']=63.209155810178025+v['firmado'][2]/v['firmado'][0]
            return v
        D*=np.sqrt(1.31e-8/read(slow,D)['firmado'][0])
        B*=np.sqrt(.338/abs(read(pulse,B)['firmado'][0]))
        scale=np.sqrt(2e-9/read(slow,P)['firmado'][0])
        P*=scale; SF*=scale
        # Subthreshold Chi has a measured nonzero force, but contributes no propagating Chi input.
        C*=20.; CF*=20.
        p,v=traces(slow,(D+P)[:,IP])
        q,w=traces(pulse,B[:,IP])
        z,wz=traces(fc,C[:,IP],True)
        self.traces=(p+q,v+w,z,wz)
        def cut(i):
            tv=i  # Index is absolute on the larger reference.
            qp=(np.exp(2j*np.pi*tv*slow/NF)@(D+P)+np.exp(2j*np.pi*tv*pulse/NF)@B)/NF
            z=2*(np.exp(2j*np.pi*tv*fc/NF)@C).real/NF
            return np.array([qp.real,qp.imag,z])
        self.before,self.first,self.last,self.after=map(cut,[ti,ti+1,tf,tf+1])
        self.s0=traces(slow,SF[:,None])[0].ravel()
        self.s1=traces(fc,CF[:,None],True)[0].ravel()
        self.truth={'libre':read(slow,D),'fuente_exterior_sola':read(slow,P),
                    'incluye_fuente_exterior_propagante':read(slow,D+P),'salida_retorno':read(pulse,B),
                    'Phi_banda_entrada':[float(omega[slow[0]]),float(omega[slow[-1]])],
                    'chi_forzada_max_q':float(np.max(abs(z))),'chi_forzada_max_v':float(np.max(abs(wz))),
                    'campos_extremos_norma':[float(np.max(abs(y))) for y in (self.before,self.last)]}
    def source(self,k,j):
        return self.profile1[j,None]*self.s1[None,:] if k else self.profile0[j,None]*self.s0[None,:]

if __name__=='__main__':
    ti=time.monotonic()
    f=Fixture()
    results=do(None,'control_finito',0,[(640000,0),(640000,1)],fixture=f)
    y=np.array(f.truth['incluye_fuente_exterior_propagante']['firmado'])
    for d in results.values():
        a=d['60.001_240']['entrada_incl_fuente_propagante']
        x=np.array(a['firmado'])
        a['sesgo_firmado_frente_a_verdad']=(x-y).tolist()
        a['error_centroide']=float(x[2]/x[0]-y[2]/y[0])
    Path(sys.argv[1]).write_text(json.dumps(dict(verdad=f.truth,lectura=results,
        segundos=time.monotonic()-ti),indent=2,sort_keys=True,allow_nan=False)+'\n')
