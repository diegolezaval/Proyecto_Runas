"""Acquire the authorized R576 M2 pair once. Native cells and stock checkpoints."""
import ctypes as ct,hashlib,json,subprocess,sys,time
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from numpy.lib.format import open_memmap
root,out=map(lambda s:Path(s).resolve(),sys.argv[1:])
S=root/'checkpoints/Reserva/paso2_20261117'
sys.path.insert(0,str(S));import ensayo
here=Path(__file__).resolve().parent
ensemble={'original':(.010,3.2,120.,False),'recalibrado':(.0099976581551,3.19748124607,119.994582657,True)}
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def packet(g,A,nu,C,mod):
    r=g.r;s=r-C;B,Bp=ensayo.envelope(s)
    if mod:
        kf=2*np.pi/2.4; arg=kf*(r-120.)+2.85739
        Bp=Bp*(1+.05*np.cos(arg))-B*.05*kf*np.sin(arg)
        B=B*(1+.05*np.cos(arg))
    k=np.sqrt(nu*nu-g.theta[0]); carrier=A*np.exp(1j*k*s)/r
    q=B*carrier;v=carrier*(1j*nu*B+k/nu*Bp)
    return tuple(np.pad(np.array([a.real,a.imag,np.zeros_like(r)]),((0,0),(1,1))) for a in (q,v))
def main():
    t=time.monotonic();out.mkdir(exist_ok=False)
    ensayo.RADIUS=576;g=ensayo.Grid(.025); dt=.001
    ports=np.array([-300,-200,-140,-90,-50,-21,-1,0,13,37,72,108,155,230,321],dtype=np.int32)
    # Physical unpadded cell indices, starting with the first cell just right of face at offset 0.
    ids=np.ascontiguousarray(2400+ports+1,dtype=np.int32)
    keep=(0,105,156,180,240,300,600,800)
    result=dict(dt=dt,h=g.dx,R=576,radios=g.r[ids-1].tolist(),offsets=ports.tolist(),pasos=800000,
                campos=['RePhi','ImPhi','chi','vRePhi','vImPhi','vchi'],theta=g.theta.tolist(),
                huellas_fuente={str(p.name):sha(p) for p in [here/'medir.py',here/'nativo.c',S/'radial.c',here/'PROTOCOLO.md']},ramas={})
    expected=json.loads((S/'MANIFIESTO.json').read_text())['archivos']['radial.c']['sha256']
    assert result['huellas_fuente']['radial.c']==expected
    with TemporaryDirectory() as td:
        so=Path(td)/'n.so'
        subprocess.run(['cc','-O3','-march=native','-std=c11','-ffp-contract=off','-I',str(S),'-shared','-fPIC',
                        str(here/'nativo.c'),'-lm','-o',str(so)],check=True)
        lib=ct.CDLL(str(so));A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
        IV=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        lib.nativo.argtypes=[ct.c_int]*3+[IV,ct.c_double]+[A]*6;lib.nativo.restype=None
        for name,param in ensemble.items():
            st=time.monotonic();q,v=packet(g,*param)
            if name=='original':
                ref=ensayo.packet(g.r,.010)
                assert all(np.array_equal(a[:,1:-1],b) for a,b in zip((q,v),ref))
            nf=out/(name+'.npy'); df=out/(name+'_cortes.npz')
            trace=open_memmap(nf,mode='w+',dtype='<f8',shape=(800001,len(ids),6));stock=[];cuts={}
            trace[0]=np.c_[q[:,ids].T,v[:,ids].T]
            for s in range(801):
                if s:
                    lib.nativo(g.n,1000,len(ids),ids,dt,g.lo,g.hi,g.theta,q,v,trace[(s-1)*1000+1:s*1000+1])
                if s in keep:
                    val=g.measure(q,v,np.ones(g.n))[:6]
                    stock.append([s,*val]);cuts.update({f'q{s}':q.copy(),f'v{s}':v.copy()})
                if s%100==0:print(name,s,round(time.monotonic()-st,1),flush=True)
            trace.flush();del trace
            np.savez(df,stock=stock,**cuts)
            result['ramas'][name]=dict(parametros=param,segundos=time.monotonic()-st,
                huella_traza=sha(nf),huella_cortes=sha(df),inventarios=stock)
            (out/'ADQUISICION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    result['segundos_total']=time.monotonic()-t
    (out/'ADQUISICION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
