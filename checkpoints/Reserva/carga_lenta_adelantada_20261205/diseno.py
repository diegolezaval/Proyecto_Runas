"""Prepare one slow-sideband/late-carrier pair. Spectral screening, not M2."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.integrate import simpson,cumulative_simpson
H=.025; DT=.001
PRE=-384; FOCUS=22.; PHASE=2.85739; CUT=125
A0=.010; C0=120.; NU0=3.2
TARGET=np.array([.33801702457011273,.10555751444458243,63.209155810178025])
def omega(k):return 2/DT*np.arcsin(.5*DT*np.sqrt(1+(2/H*np.sin(k*H/2))**2))
def k_sigma(w):
    w2=(2/DT*np.sin(w*DT/2))**2
    return 2/H*np.arcsin(H/2*np.sqrt(w2-1)),np.sin(w*DT)/DT
def spec(n):
    # Spectrum in native Verlet angular frequency, with C-infinity gates.
    w=np.linspace(1.012,1.27,n)
    def flat(z):
        # S-shaped C-infinity switch from 0 to 1.
        s=np.clip(z,0.,1.); a=np.exp(-1/np.maximum(s,1e-15)); b=np.exp(-1/np.maximum(1-s,1e-15))
        return a/(a+b)
    m=omega(np.sqrt(3.19748124607**2-1)-2*np.pi/2.4)
    f=np.exp(-.5*((w-m)/.024)**2)*flat((w-1.012)/.025)*flat((1.27-w)/.035)
    k,s=k_sigma(w)
    return w,k,s,f,m
def side_energy():
    # Norm of the previously diagnosed slow sideband's inward component.
    n=65536;r=(np.arange(n)+.5)*H;center=119.994582657;nu=3.19748124607
    u=r-center; ok=abs(u)<24.;k=np.sqrt(nu*nu-1); f=2*np.pi/2.4
    c=.025*.0099976581551*np.exp(1j*(k*u-f*(r-120.)-2.85739))
    B=np.where(ok,np.cos(np.pi*u/48.)**4,0.)
    Bp=np.where(ok,-np.pi/12*np.sin(np.pi*u/48.)*np.cos(np.pi*u/48.)**3,0.)
    q=c*B; v=c*(1j*(nu-k/nu*f)*B+k/nu*Bp)
    z=np.fft.fft(q)*H;d=np.fft.fft(v)*H;x=2*np.pi*np.fft.fftfreq(n,d=H)
    s=np.sin(omega(x)*DT)/DT
    I=np.arange(n//2);J=(-I)%n
    e=4*s[I]**2*(abs((z[I]+d[I]/(1j*s[I]))*.5)**2+abs((z[J]-d[J]/(1j*s[J]))*.5)**2)
    return float(simpson(e,x=x[I]))
def modes(n):
    w,k,s,f,m=spec(n)
    norm=np.sqrt(side_energy()/simpson(16*np.pi**2*s*np.sin(k*H)/H*f*f,x=w))
    return w,k,s,f*norm,m
def sample(xs,t,n=4097):
    w,k,s,f,m=modes(n)
    v=(w[1]-w[0])*np.exp(1j*(w*(t-FOCUS)+PHASE))*f
    out=np.empty((2,len(xs)),complex)
    for i in range(0,len(xs),256):
        x=xs[i:i+256]
        z=np.exp(1j*(x[:,None]-60.)*k[None,:])@np.c_[v,1j*s*v]
        out[:,i:i+len(x)]=(z/x[:,None]).T
    return out
def screen(n=4097):
    w,k,s,f,m=modes(n)
    E=simpson(16*np.pi**2*s*np.sin(k*H)*f**2/H,x=w);Q=simpson(16*np.pi**2*np.sin(k*H)*f**2/H,x=w)
    t=np.arange(PRE,500.025,.05)
    z=np.empty((len(t),4),complex); r=np.array([60-H/2,60+H/2])
    x=f[:,None]*np.exp(1j*(k[:,None]*(r-60.)+PHASE))/r
    v=(w[1]-w[0])*np.c_[x,1j*s[:,None]*x]
    for i in range(0,len(t),256):
        q=np.exp(1j*(t[i:i+256,None]-FOCUS)*w)@v
        z[i:i+len(q)]=q
    l,r,vl,vr=z.T
    e=(4*np.pi*60.**2/H)*(((vl+vr).conj()*(r-l))).real; q=(8*np.pi*60.**2/H)*(l.conj()*r).imag
    m0=cumulative_simpson(np.c_[e,q,t*e],x=t,axis=0,initial=0.)
    cuts=[-384,-180,-120,-60,0,22,90,105,125,140,156,180,240,300,360,500]
    return dict(total_spectral=[float(E),float(Q),FOCUS],centroide_r60=float(m0[-1,2]/m0[-1,0]),
         omega_central=m, k_bounds=[float(k[0]),float(k[-1])],
         ventanas={str(c):m0[round((c-PRE)/.05)].tolist() for c in cuts})
if __name__=='__main__':
    x=screen();r=(np.arange(round(576/H))+.5)*H
    y=sample(r,PRE)
    sh=(r<60)|(r>540)
    x['pre_max']=np.max(abs(y),axis=1).tolist()
    x['region_no_deseada_prelaunch']=np.max(abs(y[:,sh]),axis=1).tolist()
    x['pre_E_fuera_60_y_540_proxy']=float(4*np.pi*H*np.sum(r[sh]**2*np.sum(abs(y[:,sh])**2,axis=0))+4*np.pi/H*np.sum(r[:-1][sh[:-1]]**2*abs(np.diff(y[0])[sh[:-1]])**2))
    out=Path(sys.argv[1]);out.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
