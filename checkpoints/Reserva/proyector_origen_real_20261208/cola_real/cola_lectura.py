import json,sys,hashlib
from pathlib import Path
import numpy as np
from scipy.fft import next_fast_len
from leer_par import calcroot,DT,center
from modos import all_modes
ROOT=Path(sys.argv[1]); OUT=Path(sys.argv[2])
PF=np.stack([x['vec'][159:161] for x in all_modes()])
C=4*np.pi*60**2/.025
coef=np.array([1.,1.,.5])
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def trace(q,p,le):
    res=q-np.einsum('nmk,mr->nrk',p.reshape(-1,2,3),PF,optimize=False)
    return np.stack((calcroot(res[:,:,0]+1j*res[:,:,1],1,le,21),calcroot(res[:,:,2],100,le,21)),axis=2)
def bilinear(a,b):
    # Polarized energy and charge; equals exact self flux for a=b.
    va=(a[2:]-a[:-2])/(2*DT);vb=(b[2:]-b[:-2])/(2*DT)
    A=a[1:-1];B=b[1:-1]
    Eb=.5*C*np.sum(coef[[0,2]]*(va.sum(1).conj()*np.diff(B,axis=1)[:,0]+vb.sum(1).conj()*np.diff(A,axis=1)[:,0]).real,axis=1)
    Qb=C*(A[:,0,0].conj()*B[:,1,0]+B[:,0,0].conj()*A[:,1,0]).imag
    # Bilinear primitive B: q(t+dt) q(t) on the two faces, with chi half weight.
    adj=.5*np.sum(coef[[0,2]]*(a[1:]*b[:-1].conj()+b[1:]*a[:-1].conj()).real,axis=2)
    P=.5*C*(adj[:,1]-adj[:,0])
    return np.c_[Eb,Qb],P
def score(F,P,t,lo,hi):
    it=(t[1:-1]>=lo-1e-9)&(t[1:-1]<=hi+1e-9); aa,bb=np.flatnonzero(it)[[0,-1]]
    tc=t[1:-1][it]-center
    EQ=DT*np.trapezoid(F[it],axis=0)
    W=tc.copy();W[[0,-1]]*=.5
    boundary=W[-1]*P[bb+1]-W[0]*P[aa]
    dg=-np.dot(np.diff(W),P[aa+1:bb+1])
    skew=DT*np.dot(W,F[it,0]-np.diff(P)[it]/DT)
    oracle=DT*np.dot(W,F[it,0])
    return dict(EQM=[*EQ,boundary+dg+skew],primer_momento=dict(borde=boundary,interior_por_partes=dg,cruces_oblicuos=skew,
                 defecto=boundary+dg+skew-oracle),L1=(DT*np.trapezoid(abs(np.c_[F[it],tc*F[it,0]]),axis=0)).tolist())
def norms(fs,t,lo,hi):
    it=(t>=lo-1e-9)&(t<=hi+1e-9)
    fer=np.asarray(fs[it]);tt=t[it]
    ans={}
    for k,s in [('exterior_L1',slice(12,15)),('R1024_L1',slice(24,27)),('Green_L1',slice(15,18))]:
        ans[k+'_integral']=np.trapezoid(fer[:,s],x=tt,axis=0).tolist()
    # Signed collar checks preserve phases of both fields and both temporal signs.
    z=fer[:,18:21]-fer[:,27:30];phi=z[:,0]+1j*z[:,1]
    y=np.c_[phi,phi,z[:,2],z[:,2]]
    omega=(2/DT)*np.arcsin(DT/2*np.array([1.,-1.,100.,-100.]))
    ffo=np.trapezoid(y*np.exp(-1j*tt[:,None]*omega),x=tt,axis=0)
    ans['collar_fasores_umbral_Re_Im']=np.c_[ffo.real,ffo.imag].tolist()
    return ans
def borde_bajo(path):
    a=np.load(path);q,v=a['q'][:,1:],a['v'][:,1:];n=q.shape[1]
    r=np.arange(n+1,dtype=float)*.025
    w=np.diff(r**3)/3
    c=r[1:]**2/.025
    out=[]
    for k in (0,1e-5,1e-4,5e-4,1e-3,5e-3):
        lam=(2/.025*np.sin(k*.025/2))**2
        f=np.empty(n);f[0]=1.; g=0.
        # Regular physical solution of A f=λ f, with exactly zero origin flux.
        for j in range(n-1):
            g-=lam*w[j]*f[j]
            f[j+1]=f[j]+g/c[j]
        x=q@(w*f);y=v@(w*f)
        nu=np.sqrt(np.array([1.,1.,10000.])+lam)*np.sqrt(1-DT**2/4*(np.array([1.,1.,10000.])+lam))
        phase=np.stack([.5*(x+sg*y/(1j*nu)) for sg in (1,-1)])
        out.append(dict(k=k,lambda_=lam,regular_q=x.tolist(),regular_v=y.tolist(),
            regular_fasor=np.stack((phase.real,phase.imag),axis=-1).tolist()))
    return out
def one(name):
    f=ROOT/f'abierto_{name}'; rec=json.loads((f/'COMPLETO.json').read_text())
    for k in ('tau600.npz','sondas.npy','proyeccion_y_cola.npy'):
        assert sha(f/k)==rec['sha256'][k],k
    st=rec['inicio']; cut=(600-st)*1000; full=(1000-st)*1000+1
    time=st+DT*np.arange(full);le=next_fast_len(int(2.45*full))
    lower=borde_bajo(f/'tau600.npz')
    free=np.load(OUT/f'{name}_libre.npz')
    archived=np.load(f/'sondas.npy',mmap_mode='r');src=np.load(f/'proyeccion_y_cola.npy',mmap_mode='r')
    qpre=np.asarray(archived[:cut,[6,7],:3]);ppre=np.asarray(src[:cut,6:12]).copy()
    if st<0:
        j=np.load(f/'empalme.npz');ppre[-st*1000]+=j['salto_q'].T.ravel()
    qfree=np.r_[qpre,free['sondas'][:,:,:3]]
    pfree=np.r_[ppre,free['proy']]
    left=np.r_[qpre,np.asarray(archived[cut:,[6,7],:3])]
    pactual=np.r_[ppre,np.asarray(src[cut:,6:12])]
    match=float(np.max(abs(left[cut]-qfree[cut])))
    x=trace(qfree,pfree,le); y=trace(left,pactual,le)
    # Prefix matches up to numerical evaluation of the same causal roots; this checks
    # circular leakage from unequal history sizes, not phase accuracy of M2.
    prefix=float(np.max(abs(y[:cut]-x[:cut])))
    d=y-x[:len(y)]
    Fx,Px=bilinear(x,x);Ff,Pf=bilinear(d,d);Fc,Pc=bilinear(x[:len(y)],d);Fy,Py=bilinear(y,y)
    cross_balance=np.max(abs(Fy[cut-1:]-(Fx[:len(Fy)][cut-1:]+Ff[cut-1:]+2*Fc[cut-1:])),axis=0).tolist()
    res=dict(borde_inferior_regular=lower,prefijo_defecto_max=prefix,q_retoma_cara_defecto_max=match,balance_puntual= cross_balance,
      libres_despues900=score(Fx,Px,time,900,999.999), bloques={}, diferencia_prefix_publicable=True,
      historico_verificado=rec['sha256'])
    ta=time[:len(y)]
    res['exterior_R1024_control']={}
    for p in [2399,2400]:
        j=40960;k=int(round((899.999-st)/DT))-(j-p)
        w=lambda i:.025**3*(i*i+i+1/3)
        allowed=np.asarray(src[:k+1,24:27])
        # full weight at causal truncation, using half endpoint only at real launch.
        integ=DT*(np.sum(allowed,axis=0)-.5*allowed[0])
        v=integ/np.sqrt(w(p)*w(j))
        qint=integ-DT*allowed[-1]
        q=qint/np.sqrt(w(p)*w(j))/(np.array([1.,1.,100.])*np.sqrt(1-DT**2*np.array([1.,1.,100.])**2/4))
        res['exterior_R1024_control'][str(p)]={'v_max_hasta899999':v.tolist(),'q_max_hasta899999':q.tolist(),'en_flux_no_acotado':True}
    for lo,hi in [(600,700),(700,800),(800,899.999)]:
        k=f'{lo}_{hi}'; obs=score(Fy,Py,ta,lo,hi)
        fs=score(Fx,Px,time,lo,hi)
        forced=score(Ff,Pf,ta,lo,hi)
        cross=score(2*Fc,2*Pc,ta,lo,hi)
        res['bloques'][k]=dict(total=obs,libre=fs,fuerza_reconstruida_por_diferencia=forced,interferencia=cross,
          cierre_EQM=(np.array(obs['EQM'])-np.array(fs['EQM'])-forced['EQM']-cross['EQM']).tolist(),fuente_reservada=norms(src,ta,lo,hi))
    return res
if __name__=='__main__':
    print(json.dumps({n:one(n) for n in ('original','adelantada')},indent=2,sort_keys=True,allow_nan=False))
