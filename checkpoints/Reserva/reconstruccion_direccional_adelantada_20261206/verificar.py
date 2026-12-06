"""Relectura sin evolución. Comprueba reflejos de control en modos de Verlet."""
from pathlib import Path
import json, sys
import numpy as np
from barrer import diagnostic, fp, h, dt
def known():
    # Center the known-direction packets 35 units before the port, in each direction.
    n=28800; k=2*np.pi*np.fft.fftfreq(n,h); t=np.arange(0,180.2,.2)
    d=np.array([-.5,.5])*h; out={}
    for field,m2,k0,sigma in [('Phi_lenta',1,.41909,.035),('Phi_portadora',1,3.04006,.12),('chi_libre',1e4,30,.12)]:
        for sign in [-1,1]:
            s=np.exp(-.5*((k-sign*k0)/sigma)**2); J=s>1e-14; K=k[J]
            omega=2/dt*np.arcsin(.5*dt*np.sqrt(m2+(2/h*np.sin(K*h/2))**2))
            assert all(np.sign(K)==sign)
            U=s[J,None]*np.exp(1j*K[:,None]*(d[None,:]-35*sign))/n
            ex=np.exp(1j*t[:,None]*omega)
            q=ex@U; v=ex@(U*1j*np.sin(omega[:,None]*dt)/dt)
            if field=='chi_libre':q=q.real;v=v.real # real massive field; same transported direction
            F=((v[:,0]+v[:,1]).conj()*(q[:,1]-q[:,0])).real
            A=np.trapezoid(abs(F),x=t);assert A>1e-14
            out[f'{field}_{sign}']={'porcion_sentido_previsto':sign*np.trapezoid(F,x=t)/A,'tau_maximo':float(t[np.argmax(abs(F))])}
    return out
def validate(folder):
    meta=json.loads((folder/'RESULTADO.json').read_text())
    X=known();res={}
    for name in ['original','adelantada']:
        p=folder/(name+'.npy')
        assert fp(p)==meta[name]['sha']
        tr=np.load(p,mmap_mode='r');t=meta[name]['t0']+dt*np.arange(len(tr))
        x=diagnostic(t,tr)
        assert x==meta[name]['ventanas'],name
        res[name]=fp(p)
    print(json.dumps({'controles_modales_independientes':X,'reproduccion_ventanas_identicas':res},indent=2,sort_keys=True))
if __name__=='__main__':
    validate(Path(sys.argv[1]))
