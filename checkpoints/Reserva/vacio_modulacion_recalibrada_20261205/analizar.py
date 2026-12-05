"""Native-time directional diagnostic. No M2 evolution."""
import hashlib,json,sys
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.fft import fft,ifft,fftfreq,next_fast_len
from scipy.integrate import cumulative_trapezoid
raw,out=map(Path,sys.argv[1:3]); out.mkdir(exist_ok=False)
meta=json.loads((raw/'ADQUISICION.json').read_text())
h=meta['h'];dt=meta['dt']; r=np.array(meta['radios']); n=meta['pasos']+1
off=np.array(meta['offsets']); t=np.arange(n)*dt; face=60.;
idx=[int(np.where(off==j)[0][0]) for j in [-1,0]]
mass=[np.sqrt(meta['theta'][0]),np.sqrt(meta['theta'][1])]
ceiling=[18.,140.]
N=next_fast_len(3*n); freq=2*np.pi*fftfreq(N,d=dt)
settings=[
    ('ancho_sin_tapar',np.arange(len(r)),0.,.0001,18.,True),
    ('ancho_ventana32',np.arange(len(r)),32.,.0001,18.,True),
    ('ancho_ventana96',np.arange(len(r)),96.,.0001,18.,True),
    ('pares_sin_tapar',np.arange(0,len(r),2),0.,.0001,18.,True),
    ('nucleo_sondas',np.flatnonzero(abs(r-60)<4.),0.,.0001,18.,True),
    ('umbral_002',np.arange(len(r)),0.,.002,18.,True),
    ('plano_control',np.arange(len(r)),0.,.0001,18.,False),
]
cuts=[0,90,105,120,140,156,180,200,240,260,280,300,400,480,600,650,700,750,800]
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
@lru_cache
def basis(which,cut,upper,FV):
    m=mass[which]
    k=np.flatnonzero((abs(freq)>m+cut)&(abs(freq)<upper))
    f=freq[k]; W=(2*np.sin(f*dt/2)/dt)**2-m*m
    use=(W>0)&(W<4/h**2); k=k[use];f=f[use];W=W[use]
    kr=2/h*np.arcsin(h*np.sqrt(W)/2)*np.sign(f)
    wave=np.exp(1j*kr[:,None]*(r[None,:]-60.))/r[None,:]
    if FV:
        target={j:i for i,j in enumerate(off)}
        def center(j): return 60+(j+.5)*h
        def step(a,b,j,sgn):
            x=center(j);w=h*(x*x+h*h/12)
            c1=(x+sgn*.5*h)**2/h;c0=(x-sgn*.5*h)**2/h
            return ((c0+c1-W*w)*b-c0*a)/c1
        a,b=wave[:,idx].T.copy()
        for j in range(0,int(max(off))):
            a,b=b,step(a,b,j,1)
            if j+1 in target:wave[:,target[j+1]]=b
        b,a=wave[:,idx].T.copy()
        for j in range(-1,int(min(off)),-1):
            a,b=b,step(a,b,j,-1)
            if j-1 in target:wave[:,target[j-1]]=b
    return k,wave*r
def spectra(q,v,taper):
    X=np.ones(n)
    if taper:
        active=t>=t[-1]-taper
        X[active]=.5*(1+np.cos(np.pi*(t[active]-(t[-1]-taper))/taper))
    ans={}
    for typ in range(2):
        for var,value in enumerate((q[typ],v[typ])):
            z=fft((value*r)*X[:,None],n=N,axis=0,workers=1)
            ans[typ,var]=z[np.flatnonzero((abs(freq)>mass[typ])&(abs(freq)<ceiling[typ]))].copy()
            del z
    return ans
def fit(H,setting):
    _,ix,taper,cut,upper,FV=setting
    out=[]
    for typ in range(2):
        k,U=basis(typ,cut,ceiling[typ],FV)
        old=np.flatnonzero((abs(freq)>mass[typ])&(abs(freq)<ceiling[typ]))
        c=U[:,ix]; conj=c.conj()
        A=np.sum(abs(c)**2,axis=1); Z=np.sum(c*c,axis=1)
        det=A*A-abs(Z)**2
        assert min(det/A**2)>1e-8
        rawshape=[]
        for var in range(2):
            a=H[typ,var][np.searchsorted(old,k)][:,ix]
            b=np.sum(conj*a,axis=1); d=np.sum(c*a,axis=1)
            ins=(A*b-Z.conj()*d)/det; outs=(A*d-Z*b)/det
            ans=[]
            for d,coef in enumerate((ins,outs)):
                u=U[:,idx] if d==0 else U[:,idx].conj()
                spec=np.zeros((N,2),complex);spec[k]=coef[:,None]*u/r[idx]
                val=ifft(spec,axis=0,workers=1)[:n].copy()
                ans.append(val if typ==0 else val.real)
            rawshape.append(ans)
        out.append(rawshape)
    # tuples of (Phi, vPhi, chi, vchi) each with two adjacent cells
    return tuple((out[0][0][d],out[0][1][d],out[1][0][d],out[1][1][d]) for d in range(2))
def flux(p):
    q,v,z,w=p
    area=4*np.pi*face**2/h
    return area*np.c_[
        ((v[:,0]+v[:,1]).conj()*(q[:,1]-q[:,0])).real+.5*(w[:,0]+w[:,1])*(z[:,1]-z[:,0]),
        2*(q[:,0].conj()*q[:,1]).imag]
def cum(F):
    y=cumulative_trapezoid(np.c_[F,t*F[:,0]],dx=dt,axis=0,initial=0.)
    return y
def samples(y):
    return {str(s):y[int(round(s/dt))].tolist() for s in cuts}
def summary(y):
    y=y[-1]
    return np.array([*y[:2],y[2]/y[0]])
def add(x,y):return tuple(a+b for a,b in zip(x,y))
def capture(name):
    nf=raw/(name+'.npy');df=raw/(name+'_cortes.npz')
    me=meta['ramas'][name]
    assert sha(nf)==me['huella_traza'] and sha(df)==me['huella_cortes']
    z=np.load(nf,mmap_mode='r')
    q=(z[:,:,0]+1j*z[:,:,1],np.asarray(z[:,:,2]));v=(z[:,:,3]+1j*z[:,:,4],np.asarray(z[:,:,5]))
    front=(q[0][:,idx],v[0][:,idx],q[1][:,idx],v[1][:,idx])
    f0=flux(front); c0=cum(f0)
    cutsfile=np.load(df); stock=cutsfile['stock']
    residual=stock[:,5:7] - c0[np.round(stock[:,0]/dt).astype(int),:2]
    fitdata={};frames=None;last=None; fin=None
    for setting in sorted(settings,key=lambda a:a[2]):
        label,ix,taper,*_=setting
        if taper!=last:
            frames=spectra(q,v,taper);last=taper
        p,m=fit(frames,setting)
        fi,fo=flux(p),flux(m)
        fsum=flux(add(p,m))
        fx=fsum-fi-fo; fmiss=f0-fsum
        ci,co,cx,cm=map(cum,(fi,fo,fx,fmiss))
        # Causal anchor as an independent estimate of net ingress before
        # the central return; do not pretend it removes all local backscatter.
        ank=[]
        for s in [90,105,120]:
            j=int(round(s/dt)); ank.append(summary(ci+(c0[j]-ci[j])))
        close=cum(abs(fmiss))
        diag=dict(entrada=samples(ci),salida=samples(co),cruce=samples(cx),sin_asignar=samples(cm),
                  error_inventario=abs(residual).max(axis=0).tolist(),anclas=ank,
                  l1_no_reconstruido=close[-1].tolist(),resumen=summary(ci))
        fitdata[label]=diag
        if label==settings[0][0]:
            # Publication of a sparse diagnostic series; native raw data stay local.
            ii=np.arange(0,n,int(round(1/dt)))
            fin=np.c_[t[ii],c0[ii],ci[ii],co[ii],cx[ii],cm[ii]]
        print(name,label,summary(ci),flush=True)
    header='tau,netE,netQ,netMom,inE,inQ,inMom,outE,outQ,outMom,crossE,crossQ,crossMom,resE,resQ,resMom'
    np.savetxt(out/(name+'_cada_unidad.csv'),fin,delimiter=',',header=header,comments='',fmt='%.16g')
    return dict(neto=samples(c0),diagnosticos=fitdata,
                huella_resumen=sha(out/(name+'_cada_unidad.csv')))
def default(x):
    if isinstance(x,np.ndarray):return x.tolist()
    raise TypeError
branches={k:capture(k) for k in ['original','recalibrado']}
lab=settings[0][0]
a=branches['original']['diagnosticos'];b=branches['recalibrado']['diagnosticos']
a0=a[lab]['resumen'];b0=b[lab]['resumen']; d=b0-a0
paired=np.stack([b[k]['resumen']-a[k]['resumen'] for k in a])
A=np.stack([a[k]['resumen'] for k in a]+a[lab]['anclas'])
B=np.stack([b[k]['resumen'] for k in b]+b[lab]['anclas'])
spread=np.max(abs(A-a0),axis=0)+np.max(abs(B-b0),axis=0)
L=np.array(a[lab]['l1_no_reconstruido'])+b[lab]['l1_no_reconstruido']
# Sensitivity allowance if unassigned unsigned flux/moment were attributed
# wholly to the incoming part. Not a theorem on directional identifiability.
res=np.array([L[0],L[1],(L[2]+max(abs(a0[2]),abs(b0[2]))*L[0])/(min(a0[0],b0[0])-L[0])])
tail=[]
for run in (a,b):
    q=np.array(run[lab]['entrada']['800']);p=np.array(run[lab]['entrada']['600'])
    tail.append(dict(energia_carga_momento=q-p,centroide_800_menos_600=q[2]/q[0]-p[2]/p[0]))
U=spread+res
result=dict(primario=lab,ramas=branches,diferencia=d,envolvente_metodos=spread,
    diferencia_ajustes_pareados=paired,asignacion_residual=res,U_diagnostico=U,
    diferencia_abs_mas_U=abs(d)+U,diferencia_abs_menos_U=np.maximum(0,abs(d)-U),
    tolerancia=[2e-8,2e-8,2e-5],cola_600_800=tail,
    alcance='Presupuesto direccional de ventana; U es sensibilidad diagnóstica de separación, no cota certificada de malla/paso ni de cola ulterior.')
(out/'RESULTADO.json').write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False,default=default)+'\n')
print('COMPARACION',d,'U',U,flush=True)
