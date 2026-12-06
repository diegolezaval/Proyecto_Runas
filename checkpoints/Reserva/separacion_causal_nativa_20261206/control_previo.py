"""Generator: common total histories are distinct from evaluator-only truth."""
import numpy as np
from scipy.fft import ifft
from control_finito import NF,omega,Fixture
from controles import DT,x,dx,port,flux,wave,forced
from lector_reloj import fsum
T0=-80.; I0=round((60-T0)/DT); I1=round((240-T0)/DT)
def make(null=False):
    win=np.arange(I0+1,I1+1)
    t=T0+DT*win
    phase=lambda j,peak: np.exp(-1j*omega[j]*(peak-T0))
    slow=np.flatnonzero((omega>1.0002)&(omega<1.116))
    pulse=np.flatnonzero(abs(omega-3.2)<.28)
    fc=np.flatnonzero(abs(omega-2.14)<.35)
    P0=np.exp(-((dx-1.20)/.22)**2); P0[(dx<.57)|(dx>1.9)]=0
    P1=np.exp(-((dx-.55)/.35)**2); P1[abs(dx)>1.55]=0
    S=np.exp(-.5*((omega[slow]-1.024)/.018)**2)*phase(slow,180)*np.exp(.7j)
    U=np.exp(-.5*((omega[pulse]-3.2)/.071)**2)*phase(pulse,231)
    SF=np.exp(-.5*((omega[slow]-1.033)/.023)**2)*phase(slow,184)*np.exp(1.2j)
    CF=np.exp(-.5*((omega[fc]-2.14)/.09)**2)*phase(fc,231)*np.exp(.8j)
    D=np.stack([a*wave(omega[j])[port,0] for j,a in zip(slow,S)])
    B=np.stack([a*wave(omega[j])[port,1] for j,a in zip(pulse,U)])
    P=np.stack([forced(omega[j],1,P0*a,'independent')[port] for j,a in zip(slow,SF)])
    C=np.stack([forced(omega[j],100,P1*a,'independent')[port] for j,a in zip(fc,CF)])
    def traces(j,amp,real=False):
        a=np.zeros((NF,amp.shape[1]),complex);a[j]=amp
        q=ifft(a,axis=0,workers=1)
        a[j]*=(1j*np.sin(omega[j]*DT)/DT)[:,None]
        v=ifft(a,axis=0,workers=1)
        return (2*q.real,2*v.real) if real else (q,v)
    def score(j,a,cut):
        q,v=traces(j,a); q,v=q[win],v[win]
        return fsum(flux(q,v,np.zeros(q.shape),np.zeros(q.shape)),t,t[0],cut)['firmado']
    D*=np.sqrt(1.31e-8/score(slow,D,240)[0])
    B*=np.sqrt(.338/abs(score(pulse,B,240)[0]))
    scale=np.sqrt(2e-9/score(slow,P,240)[0]); P*=scale; SF*=scale
    C*=20.;CF*=20.
    if null:D*=0;P*=0;SF*=0
    Q,V=traces(slow,D+P); a,b=traces(pulse,B)
    Z,W=traces(fc,C,True)
    F=traces(slow,SF[:,None]); J=traces(fc,CF[:,None],True)
    all_totals=np.column_stack([Q+a,V+b,Z,W,F[0],F[1],J[0],J[1]])
    past=all_totals[np.arange(I0-NF+1,I0+1)%NF]
    obs=all_totals[win]
    truth={str(c):score(slow,D+P,c) for c in (231,240)}
    truth['retorno']=score(pulse,B,240)
    truth['chi_forzada_vmax']=float(np.max(abs(W[win])))
    return t,past,obs,(P0,P1),truth
