"""Retarded FV–Verlet face reader; reference manufactured-period initialization."""
import numpy as np
from scipy.fft import fft,ifft,next_fast_len
from scipy.signal import oaconvolve
from scipy.linalg import solve_banded
from controles import H,DT,x,left,right,port,flux,FACE
A=(DT/H)**2
R=x[port]
def transfer(w,m):
    d=1+(1/w+w-2+(DT*m)**2)/(2*A)
    e=np.sqrt(d-1+0j)*np.sqrt(d+1+0j)
    a=d+e;b=d-e
    return 1/np.where(np.abs(a)>np.abs(b),a,b)
def harmonic(omega,m):
    k=(2*np.sin(.5*omega*DT)/DT)**2-m*m
    prop=(k>0)&(k<4/H**2)
    a=np.empty_like(k,dtype=complex)
    a[prop]=np.exp(-1j*np.sign(omega[prop])*2*np.arcsin(H/2*np.sqrt(k[prop])))
    ev=k<=0
    a[ev]=np.exp(-2*np.arcsinh(H/2*np.sqrt(-k[ev])))
    ev=~(prop|ev);a[ev]=-np.exp(-2*np.arccosh(H/2*np.sqrt(k[ev])))
    return k,a,prop
def greens(wave_number2,root,profile):
    """Solve weighted FV stencil for a force shape, and for its exterior part."""
    mat=np.zeros((3,len(x)),complex); mat[1]=left+right-wave_number2
    mat[0,1:]=-right[:-1];mat[2,:-1]=-left[1:]
    mat[1,0]-=left[0]*root*x[0]/(x[0]-H)
    mat[1,-1]-=right[-1]*root*x[-1]/(x[-1]+H)
    ext=profile.copy();ext[:port[1]]=0
    z=solve_banded((1,1),mat,np.c_[profile,ext],check_finite=False)
    return z[port]
def spectrum(past,profiles):
    # ALL input to this initialization came from samples up to and including tau=60.
    N=len(past); a=fft(past,axis=0,workers=1); omg=2*np.pi*np.fft.fftfreq(N,DT)
    z=np.zeros((N,4),complex); chi=z.copy()
    count=[]
    for k,(m,profile) in enumerate(zip((1,100),profiles)):
        sl=slice(4*k,4*k+4); fs=slice(8+2*k,10+2*k)
        fields=a[:,sl]; amplitudes=a[:,fs]
        # The discarded part is explicitly measured; no oracle for active bins.
        band=np.any(abs(fields)>np.max(abs(fields),axis=0)*2e-13,axis=1)|np.any(abs(amplitudes)>np.max(abs(amplitudes),axis=0)*2e-13,axis=1)
        xx=abs(fields[~band]).sum()/N; yy=abs(amplitudes[~band]).sum()/N
        s,r,rad=harmonic(omg[band],m)
        vals=np.empty((sum(band),4),complex); chis=vals.copy()*0
        for i,j in enumerate(np.flatnonzero(band)):
            G=greens(s[i],r[i],profile)
            pd=G[:,0,None]*amplitudes[j]; pext=G[:,1,None]*amplitudes[j]
            residual=(fields[j].reshape(2,2).T-pd)*R[:,None]
            ar=(residual[1]-r[i]*residual[0])/(1-r[i]**2)
            inn=np.array([r[i]*ar,ar])/R[:,None]
            # Keep evanescent forcing to check total closure; no propagating input credit.
            vals[i]=(inn+pext).T.ravel() if rad[i] else np.zeros(4)
            if k:chis[i]=pd.T.ravel()
        if k:zchi=np.zeros_like(z);zchi[band]=vals;chi[band]=chis
        else:z[band]=vals
        count.append({'bins':int(sum(band)),'omitted_l1_q_v_totals':float(xx),'omitted_l1_forces':float(yy)})
    return np.column_stack([ifft(z,axis=0,workers=1),ifft(zchi,axis=0,workers=1).real]),ifft(chi,axis=0,workers=1).real,count
def impulse(m,n):
    if n==0:return np.zeros((0,2))
    N=next_fast_len(max(65536,6*n))
    k=np.arange(N)
    alpha=32./N
    rho=np.exp(-alpha)
    r=transfer(rho*np.exp(-2j*np.pi*k/N),m)
    i=ifft(np.column_stack([1/(1-r*r),-r/(1-r*r)]),axis=0,workers=1)[:n]
    return (i*np.exp(alpha*np.arange(n))[:,None]).real
def live(past,result,obs):
    # Zero-state causal correction to the initialized trajectory. Force innovations
    # are intentionally not certified by this fixture; prohibit using this entry
    # point if measured forcing differs from its known prior continuation.
    n=len(obs); delta=obs-past[:n]; a=result[:n].copy()
    if np.max(abs(delta[:,8:]))>0:raise ValueError("el control exige historial exacto de la fuerza total")
    eps=[]
    for k,m in enumerate((1,100)):
        u=delta[:,4*k:4*k+4].reshape(n,2,2)*R[None,None,:]
        active=np.flatnonzero(np.any(u!=0,axis=(1,2)))
        if not len(active):eps.append(0.);continue
        start=int(active[0]);u=u[start:]
        g=impulse(m,len(u))
        v=oaconvolve(u[:,:,1],g[:,0,None],axes=0)[:len(u)]+oaconvolve(u[:,:,0],g[:,1,None],axes=0)[:len(u)]
        # r*delta aR = [-r/(1-r²)]*(-delta xR)+(1-1/(1-r²))*delta xL
        y=-oaconvolve(u[:,:,1],g[:,1,None],axes=0)[:len(u)]+u[:,:,0]-oaconvolve(u[:,:,0],g[:,0,None],axes=0)[:len(u)]
        ch=np.stack([y/R[0],v/R[1]],axis=-1).reshape(len(u),4)
        if k:ch=ch.real
        a[start:,4*k:4*k+4]+=ch
        eps.append(float(np.max(abs(ch))))
    return a,eps
