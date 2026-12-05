"""Diagnóstico B sola; principal R512, un trabajador; no contiene un caso mixto."""
import hashlib, json, sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import numpy as np
from scipy.interpolate import CubicSpline

repo, out = map(lambda v: Path(v).resolve(),sys.argv[1:3])
hist=repo/'checkpoints/Reserva/mision_paquete_negativo_20261125'
sys.path.insert(0,str(hist))
import simular as sv
import diseno as A
old=sv.previo
h,dt,T,R=.025,.0005,480,512
g=sv.rejillas()[R,h]
cases=('cargada','gemela','vacio')
budget=np.array([.0134937420568699,.009602778122168422])
model=A.model
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def ha(a): return hashlib.sha256(np.ascontiguousarray(a,dtype='<f8').tobytes()).hexdigest()
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def disp(k):
    d=np.sqrt(1+(2*np.sin(k*h/2)/h)**2)
    c=np.sqrt(1-(dt*d/2)**2)
    return 2*np.arcsin(dt*d/2)/dt,d*c,np.sin(k*h)/(h*d*c)
def inverse(nu):
    d=2*np.sin(nu*dt/2)/dt
    return 2*np.arcsin(h*np.sqrt(np.maximum(0,d*d-1))/2)/h
def pulse():
    n=163840
    k=2*np.pi*np.fft.fftfreq(n,h)
    x=(np.arange(n)-n//2)*h
    q,v=A.forma(x)
    q,v=np.fft.fft(np.fft.ifftshift(q)),np.fft.fft(np.fft.ifftshift(v))
    _,vel,_=disp(k)
    cm=(q-v/(1j*vel))/2
    cp=(q+v/(1j*vel))/2
    ka0=float(A.K0)
    na0,_,ga0=disp(ka0)
    nb0=na0+1.8; kb0=inverse(nb0); _,_,gb0=disp(kb0)
    arrival=60/ga0
    center=60+gb0*arrival
    # At the center of the carrier transit, arg(B)+arg(A)=0 in conjugate coordinates.
    phase=float(np.angle(np.exp(-1j*((nb0-na0)*arrival+60*ka0+(60-center)*kb0))))
    nb,vb,gb=disp(k)
    na=nb-1.8
    ix=(k>0)&(na>=1.02)&(na<=1.85)
    ka=inverse(na[ix])
    _,va,ga=disp(ka)
    hh=np.zeros(n,complex)
    neg=(k<0)
    hh[ix]=CubicSpline(-k[neg][::-1],np.conj(cm[neg][::-1]))(ka)*va/vb[ix]*np.sqrt(gb[ix]/ga)
    hh*=np.exp(1j*(phase+k*(g.r[0]-center)))
    qb=np.fft.ifft(hh)[:g.n]; vb0=np.fft.ifft(1j*vb*hh)[:g.n]
    ramp=lambda r,l,u:.5-.5*np.cos(np.pi*np.clip((r-l)/(u-l),0,1))
    mask=ramp(g.r,80,95)*(1-ramp(g.r,188,210))
    qb=qb*mask; vb0=vb0*mask
    def normalized(f):
        base=[np.vstack([a.real,a.imag,np.zeros(g.n)]) for a in (qb*f/g.r,vb0*f/g.r)]
        qf,vf=old.con_halo(base,g.n)
        return qf,vf,old.inventario(g,qf,vf,np.ones(g.n))
    lo,hi=0.,1.
    ok=lambda p: np.all(np.abs(p[2][:2])<=budget*(1-1e-8))
    while ok(normalized(hi)): hi*=2
    for _ in range(58):
        m=(lo+hi)/2
        if ok(normalized(m)): lo=m
        else: hi=m
    qq,vv,I=normalized(lo)
    z=(qq[0,1:-1]+1j*qq[1,1:-1])*g.r
    w=(vv[0,1:-1]+1j*vv[1,1:-1])*g.r
    z,w=np.fft.fft(z,n=n),np.fft.fft(w,n=n)
    pos=vel**2*abs((z+w/(1j*vel))/2)**2
    negE=vel**2*abs((z-w/(1j*vel))/2)**2
    frac=pos[ix].sum()/(pos+negE).sum()
    aa=vel**2*abs(cm)**2
    edges=np.linspace(1.02,1.85,42)
    ma=np.histogram(disp(k)[0][neg],edges,weights=aa[neg])[0]
    mb=np.histogram(na[ix],edges,weights=pos[ix])[0]
    ov=float(np.sqrt((ma/ma.sum())*(mb/mb.sum())).sum())
    assert frac>.999 and ov>.995,(frac,ov)
    assert not qq[:,1:g.port+2].any() and not vv[:,1:g.port+2].any()
    info=dict(phase_B_en_centro=phase,center_B=center,arrival_central_r60=arrival,
              k_A=ka0,k_B=kb0,nu_A=-na0,nu_B=nb0,fraccion_E_positiva_entrante_en_banda=frac,
              solapamiento_histograma_Omega=ov,energia_Q_vacio=I[:2].tolist(),sha_pulso=ha([qq,vv]))
    return qq,vv,info

def one(case, q0, v0, dq, dv, lib, dest):
    q,v=q0.copy(),v0.copy()
    profile=np.ones(g.n)
    before=old.inventario(g,q,v,profile)
    q+=dq;v+=dv
    after=old.inventario(g,q,v,profile)
    assert np.array_equal(before[2:],after[2:])
    samples=np.empty((4*T+1,16))
    probes=np.empty((4*T+1,2,3,4))
    faces=[g.core,g.core+1,g.port,g.port+1]
    F=np.zeros(6); started=monotonic()
    for j in range(4*T+1):
        if j:
            old.avanzar_libre(lib,g,q,v,dt,round(.25/dt),F)
        I=old.inventario(g,q,v,profile)
        samples[j]=[j/4,*I,*F,*(I[4:6]-I[2:4]),0.]
        probes[j]=[q[:,faces],v[:,faces]]
    seconds=monotonic()-started
    assert np.isfinite(samples).all() and np.isfinite(probes).all()
    np.savez_compressed(dest/f'{case}.npz',series=samples,sondas=probes,q=q[:,1:-1],v=v[:,1:-1],F=F)
    print(case,seconds,flush=True)
    return dict(segundos_integracion_y_adquisicion=seconds,pasos=round(T/dt),
                sha256=sha(dest/f'{case}.npz'),incremento_inicial=(after-before).tolist())

if __name__=='__main__':
    dq,dv,design=pulse()
    out.mkdir(parents=True,exist_ok=True)
    if len(sys.argv)>3 and sys.argv[3]=='--design':
        dump(out/'DISENO.json',design)
        print(json.dumps(design,indent=2))
        sys.exit(0)
    assert (out/'DISENO.json').is_file()
    assert json.loads((out/'DISENO.json').read_text())==design
    manifest={p:s for s,p in map(str.split,(hist/'SHA256SUMS').read_text().splitlines())}
    receipt={}
    with TemporaryDirectory() as tmp:
        lib=old.compilar(tmp)
        for case in cases:
            if (out/f'{case}.npz').exists():
                receipt[case]=json.loads((out/f'{case}.json').read_text())
                assert sha(out/f'{case}.npz')==receipt[case]['sha256']
                continue
            if case=='vacio':
                q=v=np.zeros((3,g.n+2))
            else:
                p=f'datos/estados_iniciales/R512_h0.025_{case}.npz'
                assert sha(hist/p)==manifest[p]
                q,v=sv.leer_estado(hist/p,g)
            rec=one(case,q,v,dq,dv,lib,out)
            dump(out/f'{case}.json',rec)
            receipt[case]=rec
    dump(out/'RECIBO.json',receipt)
