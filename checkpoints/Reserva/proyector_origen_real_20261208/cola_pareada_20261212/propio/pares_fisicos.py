"""Paired continuum quadrature for a finite initial block. Regular node
kernel uses cyclic correlation (frequency differences mod 2π); irregular
nodes are included via an exact finite-rank factorization of the kernel.
No continuation of the physical FV sheets and no infinite-time claim."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.fft import fft,ifft
h=.001; c=63.209155810178025; C=4*np.pi*60**2*40

def load(root,field,N):
    a,b=[np.load(root/f'{x}_{field}_{N}.npz') for x in ('original','adelantada')]
    x=a['nodes'];k=a['bins']
    assert np.array_equal(x,b['nodes']) and np.array_equal(k,b['bins'])
    assert a['ns']==600000 and b['ns']==984000 and a['FFT']==b['FFT']==N
    Y=np.asarray([a['values'][:2],b['values'][:2]])
    assert np.isfinite(Y).all()
    return x,k,Y

def kernels(N,start,count,s):
    w=2*np.pi*np.fft.fftfreq(N)
    d=-np.expm1(-1j*w)
    zz=np.exp(-1j*w*count)
    i=np.abs(w)<.001
    geom=np.empty(N,complex); ar=np.empty(N,complex)
    geom[~i]=-np.expm1(-1j*w[~i]*count)/d[~i]
    ar[~i]=(np.exp(-1j*w[~i])*geom[~i]-count*zz[~i])/d[~i]
    z=np.exp(-1j*w[i,None]*np.arange(count))
    geom[i]=z.sum(axis=1)
    ar[i]=z@np.arange(count)
    rot=h*np.exp(-1j*w*start)
    return rot*geom,rot*((h*(start+s)-c)*geom+h*ar)

def put(Z,k,N):
    A=np.zeros(int(N),complex);A[k]=Z
    return A
def pcorr(X,Y,k,N):
    # Δ(conj(X)Y)=conj(ΔX)Y_A+conj(X_O)ΔY.
    a=fft(put(X[1]-X[0],k,N),workers=1)
    b=fft(put(Y[1],k,N),workers=1)
    a=b*a.conj()
    b=fft(put(X[0],k,N),workers=1)
    a+=b.conj()*fft(put(Y[1]-Y[0],k,N),workers=1)
    return ifft(a,workers=1)

def traces(X,p,time):
    # Low rank finite kernel evaluation, not a new evolution.
    z=np.exp(-1j*p[:,None]*time)
    return X@z
def dprod(X,Y):return (X[1]-X[0]).conj()*Y[1]+X[0].conj()*(Y[1]-Y[0])
def add_edges(a,b):
    u,v,w=(dprod(*z) for z in ((a[0],b[1]),(a[1],b[0]),(a[1],b[1])))
    return u+v+w
def block(x,k,Z,N,field,start,count,s):
    j=k!=0; jj=~j
    fr=1-s+s*np.exp(-1j*x)
    R,L=Z.transpose(1,0,2)*fr
    U=R-L; V=(R+L)*(-1j*np.sin(x)/h)
    tau=np.arange(start,start+count)
    ell=h*(tau+s)-c
    Eker,Mker=kernels(N,start,count,s)
    zz=pcorr(U[:,j],V[:,j],k[j],N)
    fac=C*(.5 if field=='chi' else 1)
    calc=np.array([np.sum(z.real) for z in (Eker*zz,Mker*zz)])
    tr=lambda a: [traces(a[:,j],x[j],tau),traces(a[:,jj],x[jj],tau)]
    samplesU=tr(U);samplesV=tr(V)
    cross=add_edges(samplesU,samplesV)
    calc=fac*(calc+h*np.array([np.sum(cross.real),cross.real@ell]))
    direct=dprod(sum(samplesU),sum(samplesV))
    e0=np.real(sum(samplesU).conj()*sum(samplesV))
    out_s=np.array([h*fac*np.sum(e0,axis=1),h*fac*(e0@ell)])
    comp=fac*h*np.array([np.sum(direct.real),direct.real@ell])
    qcross=0; qdir=0; qo=np.zeros(2)
    if field=='Phi':
        zz=pcorr(L[:,j],R[:,j],k[j],N)
        r0,l0=tr(R),tr(L)
        qcross=2*C*(np.sum((Eker*zz).imag)+h*np.sum(add_edges(l0,r0).imag))
        qdir=2*C*h*np.sum(dprod(sum(l0),sum(r0)).imag)
        qo=2*C*h*np.sum((sum(l0).conj()*sum(r0)).imag,axis=1)
    # At these times 1−W differs from one by at most (Λ n)^q/q!.
    result=np.r_[calc,qcross];direct=np.r_[comp,qdir]
    return result,direct,np.column_stack([out_s.T,qo])
def calc(root,field,N):
    x,k,Z=load(root,field,N)
    # Fractional endpoints tau=900.000125 and tau=900.127875.
    R=np.zeros(3);D=R.copy();own=np.zeros((2,3))
    for a,b,start,count in [(0,.125,900001,127),(.125,.875,900000,128),(.875,1,900000,127)]:
        for z in (-1,1):
            s=(a+b)/2+z*(b-a)/(2*np.sqrt(3))
            v,u,o=block(x,k,Z,N,field,start,count,s)
            R+=(b-a)/2*v;D+=(b-a)/2*u;own+=(b-a)/2*o
    err=abs(R-D)
    assert np.max(err)<1e-12,(field,N,R,D)
    return dict(campo=field,FFT=N,nodos=len(x),ventana=[900.000125,900.127875],
        orden=['E','M','Q'],contraste_pares=R.tolist(),directo=D.tolist(),
        diferencia_algoritmos=err.tolist(),propios=dict(zip(('original','adelantada'),own.tolist())),
        limita_error_espectral=False,cargo_nuevo_linea_3=0)
if __name__=='__main__':
    root=Path(sys.argv[1]); salida=Path(sys.argv[2]); n=int(sys.argv[3])
    results=[calc(root,f,n) for f in ('chi','Phi')]
    total=np.sum([p['contraste_pares'] for p in results],axis=0)
    salida.write_text(json.dumps(dict(filas=results,total_E_M_Q=total.tolist(),
        estrictamente_finito=True,sector='1-W con omision <1e-507 en los pesos',
        existe_cota_uniforme=False),sort_keys=True,indent=2)+'\n')
