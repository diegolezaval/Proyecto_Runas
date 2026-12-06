"""Manufactured FV--Verlet directional controls, with exact tridiagonal forced fields."""
import json
from pathlib import Path
import numpy as np
from scipy.linalg import solve_banded
from scipy.fft import ifft
H=.025;DT=.001;N=262144;T=N*DT
FACE=60.;M0=63.209155810178025
x=(np.arange(-160,160)+.5)*H+FACE
dx=x-FACE; il=159; ir=160
left=(x-H/2)**2/H/(H*(x*x+H*H/12))
right=(x+H/2)**2/H/(H*(x*x+H*H/12))
fit=np.searchsorted(x,[58.012499,59.512499,60.012499,61.512499])
held=np.searchsorted(x,[57.587499,58.987499,60.587499,62.012499])
port=np.array([il,ir])
time=125+DT*np.arange(N)
crop=(time>=125)&(time<=240)
bands={'carrier':(3.2,.095), 'slow':(1.0842675,.019),'force_phi':(3.20,.071),'force_chi':(2.1157,.087)}
def freqs(b):
    mu,sig=bands[b]; k=np.arange(int(np.ceil((mu-4*sig)*T/(2*np.pi))),int(np.floor((mu+4*sig)*T/(2*np.pi)))+1)
    return k[k>0]
def wave(f,m=1):
    W=(2*np.sin(f*DT/2)/DT)**2-m*m
    k=2/H*np.arcsin(H/2*np.sqrt(W))
    u=np.empty((len(x),2),complex)
    u[port,0]=np.exp(1j*k*dx[port])/x[port]
    for j in range(ir,len(x)-1):
        u[j+1,0]=((left[j]+right[j]-W)*u[j,0]-left[j]*u[j-1,0])/right[j]
    for j in range(il,0,-1):
        u[j-1,0]=((left[j]+right[j]-W)*u[j,0]-right[j]*u[j+1,0])/left[j]
    u[:,1]=u[:,0].conj()
    return u
def drive(f,m,coef):
    if coef==0:return np.zeros_like(x,dtype=complex)
    a=0.48 if m==100 else .72
    profile=np.exp(-(dx/a)**2)*(1+.28j*dx/a)
    profile[abs(dx)>2.8]=0
    return coef*profile
def forced(f,m,s,method):
    W=(2*np.sin(f*DT/2)/DT)**2-m*m
    kr=2/H*np.arcsin(H/2*np.sqrt(complex(W)))
    # positive temporal freq: outgoing to the right has -Re(k), decaying with +Im(k)
    root=np.exp(-1j*kr*H) if W>0 else np.exp(1j*kr*H)
    diag=(left+right-W).astype(complex)
    diag[0]-=left[0]*root*x[0]/(x[0]-H);diag[-1]-=right[-1]*root*x[-1]/(x[-1]+H)
    if method=='tridiagonal':
        A=np.zeros((3,len(x)),complex); A[1]=diag; A[0,1:]=-right[:-1]; A[2,:-1]=-left[1:]
        return solve_banded((1,1),A,s)
    # Independent Thomas elimination; same registered FV collar.
    d=diag.copy();rhs=s.copy()
    for i in range(1,len(x)):
        p=-left[i]/d[i-1];d[i]+=p*right[i-1];rhs[i]-=p*rhs[i-1]
    y=np.empty_like(d);y[-1]=rhs[-1]/d[-1]
    for i in range(len(x)-2,-1,-1):y[i]=(rhs[i]+right[i]*y[i+1])/d[i]
    return y
def make(b,mode,phase=0):
    z=np.zeros((N,2),complex)
    for j in freqs(b):
        w=j*2*np.pi/T;mu,s=bands[b];a=np.exp(-.5*((w-mu)/s)**2)*np.exp(-1j*w*(190-125)+1j*phase)
        z[j]=a*wave(w)[port,mode]
    return z
def flux(q,v,z,w):
    C=4*np.pi*FACE**2/H
    return C*np.c_[((v[:,0]+v[:,1]).conj()*(q[:,1]-q[:,0])).real+.5*(w[:,0]+w[:,1])*(z[:,1]-z[:,0]),2*(q[:,0].conj()*q[:,1]).imag]
def eval_flux(p,z=None):
    w=np.arange(N)*2*np.pi/T
    sigma=1j*np.sin(w*DT)/DT
    pp=ifft(p,axis=0,workers=1);vv=ifft(p*sigma[:,None],axis=0,workers=1)
    if z is None:r=vv.real*0; return flux(pp,vv,r,r)
    zz=2*ifft(z,axis=0,workers=1).real;ww=2*ifft(z*sigma[:,None],axis=0,workers=1).real
    return flux(pp,vv,zz,ww)
def integral(F):
    a=F[crop]; t=time[crop]
    return np.trapezoid(np.c_[a,(t-M0)*a[:,0]],dx=DT,axis=0)
def norm(F):return integral(abs(np.c_[F[:,0],F[:,1]]))
def run(mixed,phase):
    p=make('carrier',1); p*=np.sqrt(.338/abs(integral(eval_flux(p))[0]))
    z=make('slow',0,phase);z*=np.sqrt(1.31e-8/integral(eval_flux(z))[0]) if mixed else 0
    input_true=integral(eval_flux(z)); out=integral(eval_flux(p))
    # Magnitudes chosen to drive a comparable crossing cross term, not to mimic the entire nonlinear trajectory.
    force={'force_phi':2.0e-5,'force_chi':.0014}; ppart=np.zeros_like(p); cpart=np.zeros_like(p)
    raw=np.zeros_like(p); rec=np.zeros_like(p); eps=0.; eps_chi=0.
    for j in sorted(set(np.concatenate([freqs(b) for b in bands]))):
        w=j*2*np.pi/T
        mu,sigm=bands['force_phi']; a=force['force_phi']*np.exp(-.5*((w-mu)/sigm)**2-1j*w*(192-125)+.45j) if j in freqs('force_phi') else 0.
        mu,sigm=bands['force_chi']; c=force['force_chi']*np.exp(-.5*((w-mu)/sigm)**2-1j*w*(188-125)+.7j) if j in freqs('force_chi') else 0.
        # A compact forced Phi field exactly zero outside this collar.
        # Generate its FV load but do not supply the field to the estimator.
        W=(2*np.sin(w*DT/2)/DT)**2-1
        Y=drive(w,1,a*25.)
        f=(left+right-W)*Y-left*np.roll(Y,1)-right*np.roll(Y,-1)
        g=drive(w,100,c)
        P=forced(w,1,f,'tridiagonal'); Z=forced(w,100,g,'tridiagonal')
        ppart[j]=P[port]; cpart[j]=Z[port]
        Z2=forced(w,100,g,'independent');eps_chi=max(eps_chi,float(np.max(abs((Z-Z2)[held]))))
        U=wave(w); coeff=np.linalg.solve(U[port],p[j]+z[j])
        field=U@coeff+P
        raw[j]=U[port,0]*np.linalg.lstsq(U[fit]*x[fit,None],field[fit]*x[fit],rcond=None)[0][0]
        D=forced(w,1,f,'independent')
        q=np.linalg.lstsq(U[fit]*x[fit,None],(field[fit]-D[fit])*x[fit],rcond=None)[0]
        eps=max(eps,float(np.max(abs((U@q+D-field)[held]))))
        rec[j]=U[port,0]*q[0]
    A=eval_flux(p+z+ppart,cpart); F=eval_flux(ppart,cpart)
    C=A-eval_flux(p)-eval_flux(z)-F
    def L1(a):
        b=a[crop];t=time[crop]
        return np.trapezoid(abs(np.c_[b,(t-M0)*b[:,0]]),dx=DT,axis=0).tolist()
    return {'entrada_verdadera':input_true.tolist(),'retorno':out.tolist(),'entrada_sin_fuente':integral(eval_flux(raw)).tolist(),
            'entrada_corregida':integral(eval_flux(rec)).tolist(),'error_corregido':(integral(eval_flux(rec))-input_true).tolist(),
            'cruce_L1':L1(C),'cruce_firmado':integral(C).tolist(),'chi_forzada_L1':L1(eval_flux(np.zeros_like(p),cpart)),
            'residuo_indep_max_Fourier_Phi_chi':[eps,eps_chi]}
if __name__=="__main__": print(json.dumps({f'{i}_{j}':run(i,j) for i in (0,1) for j in (0,1.5707963267948966,3.141592653589793)},indent=2,sort_keys=True))
