"""Acquire only intact guarded vacuum branches, no donors and no recalibration."""
import ctypes as ct,hashlib,json,sys,time,subprocess,os
from pathlib import Path
import numpy as np
from numpy.lib.format import open_memmap
from adquirir import ensayo,medir,diseno,NVAR,RADS,IX,NS
DT=.001
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(root,out,name,radius,fin):
    ensayo.RADIUS=radius; g=ensayo.Grid(.025)
    t0=0 if name=='original' else -384
    points=np.ascontiguousarray(np.r_[IX,[round((r-.0125)/.025)+1 for r in (radius-24.0125,radius-12.5125,radius-.0125)]],dtype=np.int32)
    out.mkdir(exist_ok=True)
    d=out/(name+'_retoma.npz')
    if d.exists():
        a=np.load(d); ti=int(a['t']); q,v=a['q'],a['v']
        F=np.load(out/(name+'.npy'),mmap_mode='r+')
        assert len(F)==(fin-t0)*1000
    else:
        ti=t0
        if name=='original':
            f,fp=ensayo.envelope(g.r-120);k=np.sqrt(3.2**2-1);p=.010*np.exp(1j*k*(g.r-120))/g.r
            q,v=map(medir.pad,(p*f,p*(1j*3.2*f+k/3.2*fp)))
        else:q,v=map(medir.pad,diseno.sample(g.r,-384)*medir.smooth((g.r-60)/5)*medir.smooth((540-g.r)/20))
        F=open_memmap(out/(name+'.npy'),mode='w+',dtype='<f8',shape=((fin-t0)*1000,len(points),6))
    S=root/'checkpoints/Reserva/paso2_20261117'
    C=root/'checkpoints/Reserva/carga_lenta_adelantada_20261205/nativo.c'
    so=out/'vacio_nativo.so'
    subprocess.run(['cc','-O3','-march=native','-ffp-contract=off','-I',str(S),'-shared','-fPIC',str(C),'-lm','-o',str(so)],check=True)
    lib=ct.CDLL(str(so));A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    iv=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    lib.nativo.argtypes=[ct.c_int]*3+[iv,ct.c_double]+[A]*6;lib.nativo.restype=None
    tic=time.monotonic()
    keep={0,105,125,156,240,300,540,600,700,800,900}
    logs=out/(name+'_tramos.jsonl')
    for t in range(ti,fin):
        if name=='adelantada' and t==0:
            x,y=medir.carrier(ensayo,g,np.array([-.00012151656454642134,9.68321755476696e-05,.002557765422762784]));q+=x;v+=y
        p=(t-t0)*1000
        lib.nativo(g.n,1000,len(points),points,DT,g.lo,g.hi,g.theta,q,v,F[p:p+1000])
        if (t+1)%20==0 or t+1 in keep or t+1==fin:
            F.flush();tmp=d.with_suffix('.tmp')
            with tmp.open('wb') as f:
                np.savez(f,t=t+1,q=q,v=v); f.flush();os.fsync(f.fileno())
            os.replace(tmp,d)
            if t+1 in keep:
                name_cp=out/f'{name}_s{t+1}.npz'
                if not name_cp.exists():os.link(d,name_cp)
            row=dict(tau=t+1,segundos=time.monotonic()-tic,radio=radius,inicio_tramo=ti)
            print(name,t+1,row['segundos'],flush=True)
            with logs.open('a') as f:f.write(json.dumps(row)+'\n')
    meta=dict(name=name,radio=radius,inicio=t0,fin=fin,n=len(F),radios=g.r[points-1].tolist(),
      segundos_tramo=time.monotonic()-tic,
      sha256={k:sha(out/k) for k in (name+'.npy',name+'_retoma.npz')})
    (out/(name+'_completo.json')).write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]))
