"""One serial worker; exact structural dependency allocation for FV–Verlet."""
import argparse, ctypes as ct, json, hashlib, os, sys, time, subprocess
from pathlib import Path
import numpy as np
from scipy.special import polygamma
from numpy.lib.format import open_memmap
from modos import all_modes

H=.025; DT=.001; K=2480; J=2240
P=Path(__file__).resolve().parent
R1024=40960
KEEP={0,105,125,156,240,300,540,600,700,800,900}
SZ=30
PARAM=np.array([-.00012151656454642134,9.68321755476696e-05,.002557765422762784])
def hashfile(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def atomic_json(p,d):
    tmp=p.with_suffix('.tmp')
    with tmp.open('w') as f:
        json.dump(d,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def atomic_npz(p,**kw):
    tmp=p.with_suffix('.tmp')
    with tmp.open('wb') as f:
        np.savez(f,**kw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def setup(root,out):
    src=root/'checkpoints/Reserva/paso2_20261117'
    frozen=root/'checkpoints/Reserva/carga_lenta_adelantada_20261205'
    expect=json.loads((src/'MANIFIESTO.json').read_text())['archivos']['radial.c']['sha256']
    assert hashfile(src/'radial.c')==expect
    sys.path[:0]=[str(src),str(frozen)]
    import ensayo,medir,diseno
    ensayo.RADIUS=1024.; base=ensayo.Grid(H)
    so=out/'crecer.so'
    subprocess.run(['cc','-O3','-march=native','-ffp-contract=off','-shared','-fPIC',str(P/'crecer.c'),'-o',str(so)],check=True)
    lib=ct.CDLL(str(so)); A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');I=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    lib.avanzar.argtypes=[ct.c_int]*4+[I,ct.c_double]+[A]*14+[ct.c_int]*2
    lib.avanzar.restype=ct.c_int
    lib.toma.argtypes=[ct.c_int]*3+[I]+[A]*11+[ct.c_int]
    lib.toma.restype=None
    return base,lib,ensayo,medir,diseno

def weights(n,open_box):
    e=np.arange(n+1)*H;r=.5*(e[1:]+e[:-1])
    w=np.diff(e**3)/3;conduct=e[1:-1]**2/H
    lo=np.r_[0.,conduct]/w; hi=np.r_[conduct,(1 if open_box else 2)*e[-1]**2/H]/w
    wr=w*polygamma(1,np.arange(n,dtype=float)+1)/H
    rr=r.astype(np.longdouble); ii=np.arange(n)
    v=[]
    for b in all_modes():
        f=b['vec']; p=np.longdouble(b['rho'])
        a=np.zeros(n,dtype=np.longdouble)
        a[J:K]=b['weights']*f
        a[:J]=b['tip'][0]*f[0]*p**(J-ii[:J])*rr[:J]/rr[J]
        a[K:]=b['tip'][1]*f[-1]*p**(ii[K:]-K+1)*rr[K:]/rr[K-1]
        a-=b['tip'][0]*f[0]*p**(J+ii+1)*rr/rr[J]
        a/=b['norm']
        # Weighted transpose in the physical grid. Long-double assembly avoids cancellation.
        y=-np.longdouble(b['s'])*a-(lo.astype(np.longdouble)+hi)*a
        y[1:]+=hi[:-1]*a[:-1];y[:-1]+=lo[1:]*a[1:]
        v.append((a.astype(float),y.astype(float)))
    # The first two arrays are physical geometry; following are recorder coefficients.
    return (lo,hi,w,wr,v[0][0],v[1][0],v[0][1],v[1][1])

def launch(name,b,ensayo,medir,diseno):
    if name=='original':
        f,fp=ensayo.envelope(b.r-120);k=np.sqrt(3.2**2-1);z=.010*np.exp(1j*k*(b.r-120))/b.r
        return medir.pad(z*f),medir.pad(z*(1j*3.2*f+k/3.2*fp))
    return tuple(map(medir.pad,diseno.sample(b.r,-384)*medir.smooth((b.r-60)/5)*medir.smooth((540-b.r)/20)))

def points(base):
    pos=np.array([55.9875,56.0125,57.5875,58.0125,58.9875,59.5125,59.9875,60.0125,60.5875,61.5125,61.9875,62.0125,63.5125,999.9875,1011.4875,1023.9875])
    return np.ascontiguousarray(np.rint((pos-.0125)/H)+1,dtype=np.int32)

def compare_kernel(b,lib):
    n=260; m=n+2;p=np.array([45,70,110],np.int32);geom=b.lo[:n],b.hi[:n].copy();geom[1][-1]*=2
    q=np.zeros((3,m));v=q.copy();q[:,33:89]=np.random.default_rng(239204).normal(0,2e-5,(3,56));v[:,33:89]=q[:,33:89]*.93
    tmp=np.zeros((2,3,155,3,6));z=np.zeros((155,SZ));zero=np.zeros(n)
    q0=q.copy();v0=v.copy()
    for full in (0,1):
        a=q.copy();d=v.copy();acc=np.zeros_like(q)
        for j in range(3):lib.avanzar(n,88 if j==0 else top,155,3,p,DT,*geom,b.theta,a,d,acc,*[zero]*6,tmp[full,j],z,0,full);top=int(np.max(np.flatnonzero(np.any((a!=0)|(d!=0),axis=0))))
        if full:
            assert np.array_equal(aa,a) and np.array_equal(dd,d) and np.array_equal(tmp[0],tmp[1])
        else:aa=a.copy();dd=d.copy()
    # Stable closed test of recorder: equivalent direct modal source and correction
    # are checked by the independent calibration at both contrasts.
    return {'pasos':465,'q_v_sondas_identicos':True,'q0_norma':float(np.linalg.norm(q0)),'v0_norma':float(np.linalg.norm(v0))}

def run(out,box,name,fin,settings):
    base,lib,ensayo,medir,diseno=settings
    start=0 if name=='original' else -384
    pairs=out/f'{box}_{name}';pairs.mkdir(exist_ok=True); d=pairs/'retoma.npz'
    if (pairs/'COMPLETO.json').exists():
        return
    # frozen launch on identical R1024 floating grid; append exact zeros only.
    ni=5760 if name=='original' else 21600
    structural=ni+round((fin-start)/DT)+5 # q cone + v halo and bounds
    n=structural if box=='abierto' else R1024
    q=np.zeros((3,n+2));v=q.copy();acc=q.copy()
    lo,hi,*wi=weights(n,box=='abierto')
    ip=points(base);npb=len(ip);nstep=(fin-start)*1000
    path=pairs/'sondas.npy';modes=pairs/'proyeccion_y_cola.npy';meta=pairs/'TRAMOS.jsonl'
    expected=box=='abierto'
    if d.exists():
        a=np.load(d);ti=int(a['tau']);top=int(a['top']);elapsed=float(a['segundos'])
        q[:,:top+1]=a['q'];v[:,:top+1]=a['v']
        trace=np.load(path,mmap_mode='r+');diag=np.load(modes,mmap_mode='r+')
        assert len(trace)==len(diag)==nstep+1
    else:
        qi,vi=launch(name,base,ensayo,medir,diseno)
        assert not np.any(qi[:,ni+1:]) and not np.any(vi[:,ni+1:])
        q[:,:ni+1]=qi[:,:ni+1];v[:,:ni+1]=vi[:,:ni+1]
        top=int(np.flatnonzero(np.any((q!=0)|(v!=0),axis=0))[-1]);ti=start;elapsed=0
        trace=open_memmap(path,mode='w+',dtype='<f8',shape=(nstep+1,npb,6))
        diag=open_memmap(modes,mode='w+',dtype='<f8',shape=(nstep+1,SZ))
        lib.toma(n,top,npb,ip,base.theta,q,v,*wi,trace[0],diag[0],1)
        atomic_npz(pairs/'inicio.npz',tau=start,top=top,q=q[:,:top+1],v=v[:,:top+1],projection=diag[0].copy(),
                   modal_velocity=np.c_[v[:,1:top+1]@wi[2][:top],v[:,1:top+1]@wi[3][:top]])
    tic=time.monotonic()
    for tau in range(ti,fin):
        k=(tau-start)*1000
        if tau==0 and name=='adelantada':
            qp,vp=medir.carrier(ensayo,base,PARAM)
            pre=diag[k].copy()
            q[:,:base.n+2]+=qp;v[:,:base.n+2]+=vp
            top=max(top,int(np.flatnonzero(np.any((qp!=0)|(vp!=0),axis=0))[-1]))
            buf=np.empty_like(trace[k]); post=np.empty(SZ)
            lib.toma(n,top,npb,ip,base.theta,q,v,*wi,buf,post,1)
            assert np.array_equal(buf,trace[k])
            atomic_npz(pairs/'empalme.npz',pre=pre,pos=post,
              salto_q=np.c_[qp[:,1:-1]@wi[2][:base.n],qp[:,1:-1]@wi[3][:base.n]],
              salto_v=np.c_[vp[:,1:-1]@wi[2][:base.n],vp[:,1:-1]@wi[3][:base.n]])
        top=lib.avanzar(n,top,1000,npb,ip,DT,lo,hi,base.theta,q,v,acc,*wi,
                         trace[k+1:k+1001],diag[k+1:k+1001],1,0)
        assert top<=min(n,ni+(k+1000)+2)
        if (tau+1)%10==0 or tau+1 in KEEP or tau+1==fin:
            trace.flush();diag.flush()
            assert np.isfinite(q[:,:top+1]).all() and np.isfinite(v[:,:top+1]).all()
            sec=elapsed+time.monotonic()-tic
            atomic_npz(d,tau=tau+1,top=top,segundos=sec,q=q[:,:top+1],v=v[:,:top+1])
            if tau+1 in KEEP:
                snap=pairs/f'tau{tau+1}.npz'
                if not snap.exists():os.link(d,snap)
            st=dict(tau=tau+1,top=top,face_radius=top*H,n_allocated=n,worker_seconds=sec)
            with open(meta,'a') as f:f.write(json.dumps(st)+'\n')
            print(box,name,st,flush=True)
    atomic_json(pairs/'COMPLETO.json',dict(inicio=start,fin=fin,radios=base.r[ip-1].tolist(),celdas=n,estructural=structural,
         serie_filas=nstep+1,segundos=elapsed+time.monotonic()-tic,
         sha256={p.name:hashfile(p) for p in sorted(pairs.iterdir()) if p.suffix in ('.npy','.npz')}))

def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--control',action='store_true');a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    cfg=setup(a.root.resolve(),a.out.resolve())
    ver=compare_kernel(*cfg[:2])
    atomic_json(a.out/'CONTROL_KERNEL.json',ver)
    if a.control:return
    for box in ('abierto','R1024'):
        for name in ('original','adelantada'):
            run(a.out,box,name,900,cfg)
    atomic_json(a.out/'PAR_COMPLETO.json',{'hasta':900,'trabajadores':1})
if __name__=='__main__':main()
