"""Conditional rigid-vs-radiative wall bound for the homogeneous linear u=rq lead."""
import sys,json,math
from pathlib import Path
import numpy as np
from scipy.special import logsumexp
from controles import DT,H,M0
from adquirir import RADS
A=(DT/H)**2
alpha=2.0e-4 # Per native step.
mu=float(np.arcsinh(np.sinh(alpha)/np.sqrt(A)))
def bound(d,name,fin):
    meta=json.loads((d/f'{name}_completo.json').read_text());rad=meta['radios']; t0=meta['inicio']
    z=np.load(d/f'{name}.npy',mmap_mode='r')[:round((fin-t0)/DT)]
    ta=t0+DT*np.arange(1,len(z)+1)
    rr=rad[-1]; dist=round((rr-(60+H/2))/H)
    w=rr*z[:,-1]
    ix=[RADS.index(r) for r in (59.9875,60.0125)]
    f=z[:,ix]; C=4*np.pi*60**2/H
    rmin=60-H/2
    def upper(s):
        n=np.arange(1,len(s)+1)
        if not np.any(s>0):return 0.
        l=np.full(s.shape,-np.inf);mask=s>0
        l[mask]=np.log(s[mask])-alpha*n[mask]
        # Transfer tiny during pre-travel; using absolute time norm, not FFT of the trajectory.
        # N→face: root^(D+2)/(1-root²) with a conservatively shorter path D.
        logG=-(dist*mu)-np.log(-np.expm1(-2*mu))
        return float(np.exp(logsumexp(l)+alpha*len(s)+logG)/rmin)
    phi_q,phi_v=upper(np.hypot(w[:,0],w[:,1])),upper(np.hypot(w[:,3],w[:,4]))
    chi_q,chi_v=upper(abs(w[:,2])),upper(abs(w[:,5]))
    qp=f[:,:,0]+1j*f[:,:,1];vp=f[:,:,3]+1j*f[:,:,4]
    qz=f[:,:,2];vz=f[:,:,5]
    dphi=C*(2*phi_v*np.max(abs(qp[:,1]-qp[:,0]))+2*phi_q*np.max(abs(vp.sum(axis=1)))+4*phi_q*phi_v)
    dchi=C*.5*(2*chi_v*np.max(abs(qz[:,1]-qz[:,0]))+2*chi_q*np.max(abs(vz.sum(axis=1)))+4*chi_q*chi_v)
    dq=2*C*(2*phi_q*np.max(abs(qp))+phi_q**2)
    elapsed=DT*max(0,len(z)-1)
    return {'δq_v_max_Phi_Chi':[phi_q,phi_v,chi_q,chi_v],
       'E_Q_momento_abs':[float((dphi+dchi)*elapsed),float(dq*elapsed),float((dphi+dchi)*elapsed*np.max(abs(ta-M0)))],
       'distancia_celdas':dist,'alpha':alpha,'mu_discreto':mu}
if __name__=='__main__':
    d=Path(sys.argv[1]); print(json.dumps({n:{str(t):bound(d,n,t) for t in (600,800,900)} for n in ('original','adelantada')},indent=2,
        sort_keys=True,allow_nan=False))
