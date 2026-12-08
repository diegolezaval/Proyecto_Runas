import json
from pathlib import Path
import numpy as np
from scipy.linalg import solve_banded
from scipy.fft import ifft
from calibracion import N,w,t,h,dt,eqm
from modos import all_modes

F=2400; J=2240; K=2480
ROOT=Path('datos')
MODES=all_modes()
def smooth(x):
    u=np.clip(x,0,1)
    return u**3*(10+u*(-15+6*u))
def matrices(R):
    r=(np.arange(round(R/h))+.5)*h
    v=h*(r*r+h*h/12)
    return r,v,(r-h/2)**2/(h*v),(r+h/2)**2/(h*v)
def weights(r):
    # Left lead occupies j<J and is embedded by odd reflection of u=rq.
    g=1-smooth((r-125)/20)
    rows=[]
    for b in MODES:
        f=b['vec']; p=np.arange(len(r)); rho=b['rho']
        a=np.zeros(len(r))
        a[J:K]=b['weights']*f
        a[:J]=b['tip'][0]*f[0]*rho**(J-p[:J])*r[:J]/r[J]
        a[K:]=b['tip'][1]*f[-1]*rho**(p[K:]-K+1)*r[K:]/r[K-1]
        a+=-b['tip'][0]*f[0]*rho**(J+p+1)*r/r[J]
        rows.append(a*g/b['norm'])
    return np.array(rows)

def response(R,mu,omega,profile,ans):
    r,v,left,right,pr=ans
    wave=(2*np.sin(omega*dt/2)/dt)**2-mu**2
    root=np.exp(-2j*np.arcsin(h/2*np.sqrt(wave)))
    dg=(left+right-wave).astype(complex)
    dg[-1]-=right[-1]*root*r[-1]/(r[-1]+h)
    mat=np.zeros((3,len(r)),complex);mat[1]=dg;mat[0,1:]=-right[:-1];mat[2,:-1]=-left[1:]
    q=solve_banded((1,1),mat,profile,check_finite=False)
    # Independently continue the right-going homogeneous solution to the face.
    rr=root*r[-1]/(r[-1]+h)
    for j in range(len(r)-1,F-1,-1):rr=left[j]/(left[j]+right[j]-wave-right[j]*rr)
    qface=q[F-1:F+1]; out=np.array([1,rr]); inc=out.conj()
    a=(qface[1]-rr*qface[0])/(rr.conjugate()-rr)
    truth=a*inc
    # Projection uses the full positive and odd-extended states, including both joins.
    z=pr@q
    # Compute (A_aux J) q directly with weighted left/right homogeneous leads.
    vq=q*(1-smooth((r-125)/20)); u=vq*r
    ds=(2*u-np.r_[-u[0],u[:-1]]-np.r_[u[1:],0])/(h*h)
    da=ds/r
    da[J:K]=(left[J:K]+right[J:K])*vq[J:K]-left[J:K]*vq[J-1:K-1]-right[J:K]*vq[J+1:K+1]
    # Undo projection taper when applying A_aux to already tapered fields.
    gg=1-smooth((r-125)/20); valid=gg>0
    plain=np.zeros_like(pr); plain[:,valid]=pr[:,valid]/gg[valid]
    # One extra stencil cell can be nonzero after applying A to the taper.
    extidx=np.flatnonzero(valid)[-1]+1
    for jj,b in enumerate(MODES):
        plain[jj,extidx]=(b['tip'][1]*b['vec'][-1]*b['rho']**(extidx-K+1)*r[extidx]/r[K-1]
            -b['tip'][0]*b['vec'][0]*b['rho']**(J+extidx+1)*r[extidx]/r[J])/b['norm']
    aux=plain@da
    pv=pr@(wave*q+profile)
    sf=pr@profile+aux-pv
    opcheck=np.max(np.abs(sf-(np.array([-b['s'] for b in MODES])-wave)*z))
    # Cross-check the dispersion split on the source-free bond.
    return np.r_[qface,truth,z,sf],float(opcheck)

def band(R,m,side,center,half,arrival,phase,energy):
    r,v,l,rp=matrices(R); pr=weights(r)
    ra={"ret":55.65,"direct":64.7,"forced":61.35}[side]
    x=(r-ra)/(.37 if side!='forced' else .24)
    g=np.exp(-x*x)*(1+.31j*x)
    g[abs(x)>3]=0
    assert not np.any(g[F-1:F+1])
    data=np.zeros((N,8),complex); oracle=float(0)
    for j in np.flatnonzero(abs(w-center)<half):
        f=w[j]; value,err=response(R,m,f,g,(r,v,l,rp,pr))
        oracle=max(oracle,err)
        env=np.cos(np.pi/2*(f-center)/half)**4*np.exp(1j*(phase-f*arrival))
        data[j]=env*value
    a=np.fft.fftshift(ifft(data,axis=0,workers=1),axes=0)
    if m==100:a=a.real
    ramp=smooth((t+515)/99)
    q=a[:,:2]*ramp[:,None]
    truth=a[:,2:4]*ramp[:,None]
    z=a[:,4:6]*ramp[:,None]
    s=a[:,6:8]*ramp[:,None]
    s[1:-1]+=(((ramp[2:]-ramp[1:-1])[:,None])*a[2:,4:6]+((ramp[:-2]-ramp[1:-1])[:,None])*a[:-2,4:6])/dt**2
    p=q if side=='ret' else truth
    E=abs(eqm(p if m==1 else 0*p,None if m==1 else p,(0,240))[0])
    b=np.sqrt(energy/E)
    # zeros at launch give native q0=v0=0, no use of future truth for initialization.
    return b*q,b*truth,b*z,b*s,float(b*oracle)

def main():
    ROOT.mkdir(exist_ok=True)
    # Cases are independent; the learner never gets source location or reserved decomposition.
    rng=np.random.default_rng(6767298547182)
    meta={}
    for R in (160,240):
        for name in ('A','B'):
            mcase=[]
            for m in (1,100):
                specs=[]
                if m==1:
                    specs=[('ret',3.184,.27,128 if name=='A' else 136,.338),
                           ('ret',1.093,.061,148 if name=='A' else 127,3.3e-4)]
                    if name=='B':specs += [('direct',1.103,.062,142,1.31e-8),('forced',1.126,.066,150,8.084e-9)]
                elif name=='B':specs=[('forced',100.26,.17,152,1.e-10)]
                # Same fixture in R160/R240; new phases between cases and components.
                if R==160:
                    meta[(name,m)]=rng.uniform(-np.pi,np.pi,len(specs))
                tot=np.zeros((N,2),complex); zz=tot.copy(); ss=tot.copy()
                extra={z:[tot.copy(),tot.copy()] for z in ("U","V")}
                truth={z:tot.copy() for z in ('direct','forced','ret','null')}
                err=[]
                for (side,fc,bw,t0,E),phase in zip(specs,meta[(name,m)]):
                    q,p,z,s,e=band(R,m,side,fc,bw,t0,phase,E)
                    tot+=q;zz+=z;ss+=s;err.append(e)
                    if side in ("direct","forced"):
                        key="U" if side=="direct" else "V"
                        extra[key][0]+=q;extra[key][1]+=s
                    if side=='ret':
                        truth['ret']+=q;truth['null']+=p
                    else:
                        truth[side]+=p;truth['ret']+=q-p
                mcase.append((tot,zz,ss,truth,err,extra))
            L=np.searchsorted(t,240-1e-9)+2
            np.savez(ROOT/f'visible_{R}_{name}.npz',**{f'{k}_{i}':v for i,(p,z,s,_,_,_) in enumerate(mcase) for k,v in dict(q=p[:L],s=s[:L],q0=z[0],v0=(z[1]-z[0])/dt).items()})
            if name=="B":
                for tag in ("U","V"):
                    np.savez(ROOT/f'visible_{R}_{tag}.npz',**{f'{k}_{i}':v for i,(_,_,_,_,_,d) in enumerate(mcase) for k,v in dict(q=d[tag][0][:L],s=d[tag][1][:L],q0=np.zeros(2),v0=np.zeros(2)).items()})
            np.savez(ROOT/f'verdad_{R}_{name}.npz',**{f'{k}_{i}':v[:L] for i,(_,_,_,truth,_,_) in enumerate(mcase) for k,v in truth.items()})
            (ROOT/f'operador_{R}_{name}.json').write_text(json.dumps([a[-2] for a in mcase])+'\n')
if __name__=='__main__':main()
