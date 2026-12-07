"""Generate sealed synthetic oracles, then score candidate from only the visible total."""
import json
import numpy as np
from scipy.fft import next_fast_len
from pathlib import Path
from calibracion import t,N,P,x,band,face,integ,incoming,norm,dt,stats,m0
OUTPUT=Path('.')
WIN=(0,240)
def gate(t):
    x=np.clip((t+510)/60,0,1)
    return (x**3*(10+x*(-15+6*x)))[:,None]
def inputs():
    gen=np.random.default_rng(12977593303)
    ret=norm(band(3.2,.25,135,side='out',phase=gen.uniform(-np.pi,np.pi)),.338,WIN)
    eq=norm(band(1.0842675,.058,143,phase=gen.uniform(-np.pi,np.pi)),1.31e-8,WIN)
    a=np.exp(-((x[:240]-61)/.23)**2);a[x[:240]<60.5]=0.
    f=norm(band(1.12,.07,150,side='forced',profile=a,phase=gen.uniform(-np.pi,np.pi)),8.084e-9,WIN)
    z=band(100.26,.17,154,m=100,side='forced',profile=a,phase=gen.uniform(-np.pi,np.pi)).real
    zz=face(ret*0,z)
    zzE=integ(zz,t,WIN)[0];assert zzE>0
    z*=np.sqrt(1.0e-10/zzE)
    bp,bz=0,0
    for m in (1,100):
        total=0
        for i,d in enumerate(P[m]):
            k=float(d['k1']);th=float(d['theta']);
            if m==100 and th<0:continue
            A=([4e-8,1e-6][i//2] if m==1 else [3e-9,9e-8][i//2])*np.exp(1j*gen.uniform(-np.pi,np.pi))
            total=total+A*np.exp(-1j*th*t/dt)[:,None]*np.array([k,1])[None,:]
        if m==1:bp=total
        else:bz=total.real
    # Explicit five-way oracle (P/Z arrays), never handed to reader.
    for name,phi,chi in [('entrada',eq+f,z),('directa',eq,0*z),('fuente_exterior',f,z),('retorno',ret,0*z),('ligados',bp,bz)]:
        np.savez(OUTPUT/f'oraculo_{name}.npz',phi=phi*gate(t),chi=chi*gate(t))
    # Excitation of bound modes is through their own spatial profiles before
    # scoring; forcing projected from the exterior remains in the positive case.
    np.savez(OUTPUT/'entrada_A.npz',phi=(ret+bp)*gate(t),chi=bz*gate(t),inicio_puntuacion=0,fin_puntuacion=240)
    np.savez(OUTPUT/'entrada_B.npz',phi=(ret+bp+eq+f)*gate(t),chi=(bz+z)*gate(t),inicio_puntuacion=0,fin_puntuacion=240)
def inference(out,name):
    # Only total face time series are loaded. Forcing support (strictly
    # exterior during score) is registered; its propagated incoming field
    # stays in the inversion rather than being subtracted.
    with np.load(out/f'entrada_{name}.npz') as d:q,z=d['phi'],d['chi']
    cut=np.searchsorted(t,231.)
    end=np.searchsorted(t,240.)+2
    # Fix embedding across prefix and changed continuation; this makes the
    # comparison a causality test, not a change of resolution/damping.
    L=next_fast_len(int(2.45*end))
    qp,qd,_=incoming(q[:end],1,L)
    zp,zd,_=incoming(z[:end],100,L)
    y=q[:end].copy();h=z[:end].copy()
    y[cut+1:]+=3e-6*(t[cut+1:end]-231)[:,None];h[cut+1:]+=(t[cut+1:end]-231)[:,None]*1e-8
    q0,qt,_=incoming(y,1,L);z0,zt,_=incoming(h,100,L)
    qpre,qdp,_=incoming(q[:cut+1],1,L);zpre,zdp,_=incoming(z[:cut+1],100,L)
    # A centered velocity needs q(n+1); compare through the last sample with
    # its native causal half-step available on both sides.
    pfx={}
    for k,a,b,c,d,e,f in [('original',qp,zp,q0,z0,qpre,zpre),('candidato',qd,zd,qt,zt,qdp,zdp)]:
        pfx[k]=[float(np.max(abs(a[:cut+1]-c[:cut+1]))),float(np.max(abs(b[:cut+1]-d[:cut+1]))),
                float(np.max(abs(a[:cut+1]-e))),float(np.max(abs(b[:cut+1]-f))),
               *(abs(integ(face(a[:cut+1],b[:cut+1]),t[:cut+1],(0,231))-integ(face(e,f),t[:cut+1],(0,231))).tolist())]
    return {'historico':(qp,zp),'candidato':(qd,zd),'prefijo':pfx}
def scorer(out,name,est):
    # Only after inference, open truth.
    def read(n):
        with np.load(out/f'oraculo_{n}.npz') as d:return d['phi'],d['chi']
    cmp=[read(k) for k in ('entrada','retorno','ligados')]
    direct=read('directa'); f_ext=read('fuente_exterior')
    if name=='A':cmp[0]=tuple(x*0 for x in cmp[0]);direct=f_ext=cmp[0]
    M=len(est['candidato'][0]);T=t[:M]
    def ff(p):return face(p[0][:M],p[1][:M])
    def add(a,b):return tuple(x+y for x,y in zip(a,b))
    def fpair(a,b):
      q,z=(x[:M] for x in a); p,s=(x[:M] for x in b)
      v=(q[2:]-q[:-2])/(2*dt);u=(p[2:]-p[:-2])/(2*dt)
      w=(z[2:]-z[:-2])/(2*dt);zz=(s[2:]-s[:-2])/(2*dt)
      E=(v.sum(1).conj()*np.diff(p[1:-1],axis=1)[:,0]+u.sum(1).conj()*np.diff(q[1:-1],axis=1)[:,0]).real
      E+=.5*(w.sum(1)*np.diff(s[1:-1],axis=1)[:,0]+zz.sum(1)*np.diff(z[1:-1],axis=1)[:,0])
      Q=2*(q[1:-1,0].conj()*p[1:-1,1]+p[1:-1,0].conj()*q[1:-1,1]).imag
      return (4*np.pi*60**2/.025)*np.column_stack((E,Q))
    Z=ff(add(add(cmp[0],cmp[1]),cmp[2]))
    X=[fpair(cmp[i],cmp[j]) for i,j in ((0,1),(0,2),(1,2))]
    err=float(np.max(abs(Z-(sum(map(ff,cmp))+sum(X)))))
    assert err<5e-16
    def vv(z):return integ(z,T,WIN)
    truth=vv(ff(cmp[0]))
    result=dict(oraculo=stats(truth),directa=stats(vv(ff(direct))),fuente_exterior=stats(vv(ff(f_ext))),
                cruce_directa_fuente=vv(fpair(direct,f_ext)).tolist(),retorno=stats(vv(ff(cmp[1]))),
                ligados=stats(vv(ff(cmp[2]))),cruces=[vv(v).tolist() for v in X],balance_error_max=err,
                historia_hasta_iniciar=524.288, prefijo=est['prefijo'])
    for k in ('historico','candidato'):
        a=vv(face(*est[k]))
        result[k]=dict(lectura=stats(a),sesgo_EQM=(a-truth).tolist())
    return result
if __name__=='__main__':
    import sys
    if sys.argv[1]=='forjar':inputs()
    else:print(json.dumps({name:scorer(OUTPUT,name,inference(OUTPUT,name)) for name in ('A','B')},indent=2,allow_nan=False))
