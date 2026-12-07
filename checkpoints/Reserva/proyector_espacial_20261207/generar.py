"""Blind producer. Projection records contain only total weighted fields/forces."""
from pathlib import Path
import numpy as np,json
from scipy.fft import ifft
from scipy.linalg import solve_banded
from calibracion import t,N,w,h,dt,x,left,right,band,face,eqm
from modos import all_modes
modes=all_modes(); root=Path('datos');root.mkdir(exist_ok=True)
WIN=(0,240)
def step(t):
 u=np.clip((t+518)/85,0,1)
 return u**3*(10+u*(-15+6*u))
def int_e(p,m):
 return abs(eqm(p if m==1 else 0*p,None if m==1 else p.real,WIN)[0])
def forced(m,center,semi,arrival,phase,E):
    keep=abs(w-center)<semi; ws=w[keep]
    profile=np.exp(-((x[:240]-61.45)/.25)**2);profile[x[:240]<60.35]=0
    lead=.31  # additional exterior force on first right continuation cell, in scaled coordinate
    face_spec=np.zeros((N,2),complex);proj_spec=np.zeros((N,2),complex)
    src_spec=np.zeros((2,N,2),complex);max_overlap_check=0.
    ids=np.flatnonzero(keep)
    for k,omega in zip(ids,ws):
        wave=(2*np.sin(omega*dt/2)/dt)**2-m*m
        rho=np.exp(-2j*np.arcsin(h/2*np.sqrt(wave)))
        mat=np.zeros((3,240),complex);mat[1]=left[:240]+right[:240]-wave
        mat[0,1:]=-right[:239];mat[2,:-1]=-left[1:240]
        mat[1,0]-=left[0]*rho*x[0]/(x[0]-h)
        mat[1,-1]-=right[239]*rho*x[239]/x[240]
        source=profile.astype(complex);source[-1]+=right[239]*x[239]/x[240]*rho*h*h*lead
        q=solve_banded((1,1),mat,source,check_finite=False)
        amp=np.cos(.5*np.pi*(omega-center)/semi)**4*np.exp(-1j*omega*arrival+1j*phase)
        face_spec[k]=amp*q[159:161]
        for j,b in enumerate(modes):
            f=b['vec']; z=b['rho']*rho; 
            col=np.dot(b['weights']*f,profile)
            ext=b['tip'][1]*f[-1]*b['rho']*lead
            value=(col+ext)/(-b['s']-wave)
            # Independent projection of the realized total q onto the full eigenvector.
            seen=np.dot(b['weights']*f,q)
            seen+=b['tip'][0]*f[0]*q[0]*z/(1-z)
            seen+=b['tip'][1]*f[-1]*(q[-1]+h*h*lead)*z/(1-z)
            max_overlap_check=max(max_overlap_check,float(abs(seen-value))/max(abs(value),1e-30))
            proj_spec[k,j]=amp*value/b['norm']
            src_spec[:,k,j]=amp*np.array([col,ext])/b['norm']
    def transform(a):return np.fft.fftshift(ifft(a,axis=0),axes=0)
    q=transform(face_spec);y=transform(proj_spec)
    srcs=np.stack([transform(a) for a in src_spec])
    # Independent harmonic oracle after explicitly removing the driven bound part then
    # applying the harmonic incoming column. Ground truth below also retains the
    # full inward radiation of the compact exterior Green for comparison.
    fs=face_spec[keep]-proj_spec[keep]@np.array([b['vec'][159:161] for b in modes])
    # Recover inverse via original Green factors via known w and wave; no causal perturbation rules here.
    from calibracion import col
    a,b,_=col(-ws,m);rr=(fs[:,1]-b*fs[:,0])/(1-a*b)
    f0=np.zeros_like(face_spec);f0[keep]=np.c_[a*rr,rr]
    cont=transform(f0)
    scale=np.sqrt(E/int_e(q,m));conv=(lambda a:a.real) if m==100 else (lambda a:a)
    return [conv(a*scale) for a in (q,y,srcs,cont)],max_overlap_check
def project_total(m,force):
    rng=np.random.default_rng(6979804159574267+m)
    direct=band(1.091,.061,142,phase=rng.uniform(-np.pi,np.pi)) if m==1 else np.zeros((N,2))
    direct*=np.sqrt(1.31e-8/int_e(direct,1)) if m==1 else 1.
    ret=band(3.19,.26,134,side='out',phase=rng.uniform(-np.pi,np.pi)) if m==1 else np.zeros((N,2))
    ret*=np.sqrt(.338/int_e(ret,1)) if m==1 else 1.
    (qf,yf,srcs,cont),err=forced(m,1.123 if m==1 else 100.26,.071 if m==1 else .17,151,rng.uniform(-np.pi,np.pi),8.084e-9 if m==1 else 1.e-10)
    bg=step(t); ag=.18+.82*bg; agprev=np.r_[ag[0],ag[:-1]];agnext=np.r_[ag[1:],ag[-1]]
    V=np.stack([p['vec'][159:161] for p in modes]); ext=np.array([1-b['frac'] for b in modes])
    # These are exactly the analytic full-state FV overlaps of the discrete
    # eigencomponents (tracked independently from their coordinates); propagation modes
    # are orthogonal on the coupled auxiliary collar and its two continuations.
    y=np.zeros((N,2),complex);F=y.copy();V0=np.zeros(2,complex)
    fR=np.zeros_like(y)
    for j,b in enumerate(modes):
        theta=b['aux'][str(m)]['theta']
        for sig in (-1,1):
            if m==100 and sig<0:continue
            u=np.exp(1j*(sig*theta*(np.arange(N)-N//2)+rng.uniform(-np.pi,np.pi)))*[5e-8,7e-7][j]
            y[:,j]+=u*ag
            V0[j]+=1j*np.sin(sig*theta)/dt*u[0]*ag[0]
            g=((agnext-ag)*np.exp(1j*sig*theta)+(agprev-ag)*np.exp(-1j*sig*theta))/dt**2
            F[:,j]+=u*g
        fR[:,j]=F[:,j]*ext[j]
    if m==100:y=y.real;F=F.real;V0=V0.real;fR=fR.real
    q_bound=y@V
    # Native total force after multiplying the free and forced histories by
    # pre-roll window: g S plus the two exact difference-of-product terms.
    gb0=np.r_[bg[0],bg[:-1]];gb1=np.r_[bg[1:],bg[-1]]
    ramp=((gb1-bg)[:,None]*np.roll(yf,-1,axis=0)+(gb0-bg)[:,None]*np.roll(yf,1,axis=0))/dt**2
    Ff=srcs.sum(0)*bg[:,None]+ramp
    qprop=bg[:,None]*(ret+force*(direct+qf))
    return dict(q=q_bound+qprop,s=F+force*Ff,q0=y[0],v0=V0,
       bound_truth=q_bound+force*(yf*bg[:,None])@V,in_truth=force*(direct+qf)*bg[:,None],
       cont_truth=force*(direct+cont)*bg[:,None],ret=ret*bg[:,None],qdirect=force*direct*bg[:,None],qf=force*qf*bg[:,None],
       ext_max=float(np.max(abs(fR+force*srcs[1]*bg[:,None]))),collar_max=float(np.max(abs(F-fR+force*srcs[0]*bg[:,None]))),
       q0_ext=(y[0]*ext),v0_ext=(V0*ext),relative_independent_overlap_error=err)
def main():
    aux={}
    for name,k in [('A',False),('B',True)]:
        a,b=[project_total(m,k) for m in (1,100)]
        np.savez( root/f'visible_{name}.npz',**{f'{f}_{i}':d[f] for i,d in enumerate((a,b)) for f in ('q','s','q0','v0')})
        np.savez( root/f'oraculo_{name}.npz',**{f'{f}_{i}':d[f] for i,d in enumerate((a,b)) for f in ('bound_truth','in_truth','cont_truth','ret','qdirect','qf')})
        aux[name]=[{f:(float(abs(d[f]).max()) if isinstance(d[f],np.ndarray) else d[f]) for f in ('ext_max','collar_max','q0_ext','v0_ext','relative_independent_overlap_error')} for d in (a,b)]
    Path('FABRICACION.json').write_text(json.dumps(aux,indent=2)+'\n')
if __name__=='__main__':main()
