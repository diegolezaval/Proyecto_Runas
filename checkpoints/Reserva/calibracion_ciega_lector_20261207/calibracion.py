"""Independent producer, causal reader and scorer for synthetic FV face histories."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.fft import fft,ifft,next_fast_len
from scipy.optimize import brentq
from scipy.linalg import solve_banded
from scipy.signal import lfilter
from controles import x,left,right,flux
from lector import transfer
from coeficientes import data,zero,mp
N=1048576;h=.025;dt=.001
t=(np.arange(N)-N//2)*dt
w=2*np.pi*np.fft.fftfreq(N,dt)
EC=.33801702457011273;QC=.10555751444458243;CC=63.209155810178025
C=4*np.pi*60**2/h; m0=CC
ZERO=np.zeros((N,2))
def col(wt,m):
    zz=np.exp(-1e-10+1j*wt*dt)
    return factors(zz,m)
def factors(zz,m):
    rh=transfer(zz,m)
    # Cancellation-stable form; needed at the lower mass edge.
    a=((1-zz)**2/zz)/dt**2+m*m
    dl=a+left[0]+right[0]-left[0]*rh*x[0]/(x[0]-h)
    for j in range(1,160):dl=a+left[j]+right[j]-left[j]*right[j-1]/dl
    dr=a+left[239]+right[239]-right[239]*rh*x[239]/x[240]
    for j in range(238,159,-1):dr=a+left[j]+right[j]-right[j]*left[j+1]/dr
    return right[159]/dl,left[160]/dr,rh
def band(center,semi,arrival, m=1,side='in',phase=0.,profile=None):
    mask=abs(w-center)<semi; ws=w[mask]
    zz=np.exp(1j*ws*dt)
    # Time synthesis uses exp(+iωt); the retarded boundary is evaluated
    # at temporal Z=exp(-iωdt) approached from inside the disc.
    k1,k2,r=col(-ws,m)
    env=np.cos(.5*np.pi*(ws-center)/semi)**4*np.exp(-1j*ws*arrival+1j*phase)
    if side=='in':shape=np.column_stack((k1,np.ones_like(k1)))
    elif side=='out':shape=np.column_stack((np.ones_like(k2),k2))
    else:
        shape=[]
        for oth,root in zip(ws,r):
            s=(2*np.sin(oth*dt/2)/dt)**2-m*m
            mat=np.zeros((3,240),complex);mat[1]=left[:240]+right[:240]-s
            mat[0,1:]=-right[:239];mat[2,:-1]=-left[1:240]
            mat[1,0]-=left[0]*root*x[0]/(x[0]-h)
            mat[1,-1]-=right[239]*root*x[239]/x[240]
            shape.append(solve_banded((1,1),mat,profile,check_finite=False)[159:161])
        shape=np.array(shape)
    scratch=np.zeros((N,2),complex)
    scratch[mask]=shape*env[:,None]
    return np.fft.fftshift(ifft(scratch,axis=0),axes=0)
def face(p,z=None):
    v=(p[2:]-p[:-2])/(2*dt)
    if z is None:return flux(p[1:-1],v,ZERO[1:len(p)-1],ZERO[1:len(p)-1])
    return flux(p[1:-1],v,z[1:-1].real,((z[2:]-z[:-2])/(2*dt)).real)
def integ(F,ti,window):
    T=ti[1:-1]
    idx=(T>=window[0]-1e-12)&(T<=window[1]+1e-12)
    return np.trapezoid(np.column_stack((F[idx],(T[idx]-m0)*F[idx,0])),dx=dt,axis=0)
def eqm(q,z,window):return integ(face(q,z),t,window)
def norm(q,E,window):
    return q*np.sqrt(E/abs(eqm(q,None,window)[0]))
rho=[zero(mp.mpf('-.9999857'),mp.mpf('-.9999855')),zero(1-mp.mpf('3e-12'),1-mp.mpf('1e-12'))]
P={m:[data(r,m,s) for r in rho for s in (1,-1)] for m in (1,100)}
def pole_trace(q,m,linear_centered=True):
    n=np.arange(len(q),dtype=np.longdouble)
    p=np.zeros_like(q,dtype=np.clongdouble)
    for d in P[m]:
        theta=np.longdouble(str(d['theta']))
        osc=np.exp(1j*theta*n)
        a=np.clongdouble(complex(d['amplificador']))
        k1,k2=(np.longdouble(str(d[x])) for x in ('k1','k2'))
        y=a*osc.conj()*np.cumsum((q[:,1]-k2*q[:,0])*osc,dtype=np.clongdouble)
        p[:,0]+=k1*y;p[:,1]+=y
    return p.astype(complex)
def incoming(q,m,Npad=None):
    M=len(q);L=next_fast_len(2.45*M) if Npad is None else Npad
    alpha=19/L
    zz=np.exp(-alpha-2j*np.pi*np.arange(L)/L)
    k1,k2,_=factors(zz,m)
    weight=np.exp(-alpha*np.arange(M))
    F=fft(q*weight[:,None],n=L,axis=0)
    R=(F[:,1]-k2*F[:,0])/(1-k1*k2)
    old=ifft(np.column_stack((k1*R,R)),axis=0)[:M]/weight[:,None]
    pp=pole_trace(q,m)
    return old,old-pp,pp
def stats(a):
    return [*map(float,a),float(m0+a[2]/a[0]) if a[0]>0 else None]
def pure():
    win=(-450,450)
    Eslow=1.6761298943e-5
    z=band(1.0842675,.06,22,phase=2.85739)
    moment=eqm(z,None,win);z=norm(z,Eslow,win)
    tt=22-moment[2]/moment[0]+22-m0
    z=norm(band(1.0842675,.06,tt,phase=2.85739),Eslow,win)
    out={}
    for i,u in enumerate((3.199972644,3.200282688)):
        slow=z if i else 0
        goal=(CC*EC-22*i*Eslow)/(EC-i*Eslow)
        trial=band(u,.38,goal)
        line=eqm(trial,None,win);b=goal-(m0+line[2]/line[0]-goal)
        q=norm(band(u,.38,b),EC-i*Eslow,win)+slow
        exact=eqm(q,None,win); q*=np.sqrt(EC/exact[0]);exact=eqm(q,None,win)
        # An analytic periodic manufactured incoming wave has an exact harmonic
        # inverse. For this control compare only the causal pole subtraction
        # against that inverse, isolating it from numerical rewind error.
        p=pole_trace(q,1)
        v=eqm(q-p,None,win)
        out[str(i)]=dict(input=stats(exact),deflated=stats(v),bias=[*map(float,v-exact),float(v[2]/v[0]-exact[2]/exact[0])],delay=b,
           budget_error=[float(exact[0]-EC),float(exact[1]-QC),float(exact[2]/exact[0])])
    out['differential_bias_centroid']=out['1']['bias'][3]-out['0']['bias'][3]
    return out
if __name__=='__main__':
    print(json.dumps(pure(),indent=2,allow_nan=False))
