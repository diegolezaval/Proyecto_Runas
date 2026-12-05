"""Vacuum-only controls: extend the calibrated pair, and isolate the two inputs."""
import ctypes as ct,json,subprocess,sys,time
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from numpy.lib.format import open_memmap
from scipy.integrate import cumulative_trapezoid
import medir
root,folder=map(Path,sys.argv[1:3]); S=root/'checkpoints/Reserva/paso2_20261117'
sys.path.insert(0,str(S));import ensayo
p=folder/'ADQUISICION.json';a=json.loads(p.read_text());assert 'extension_archivo' not in a
ensayo.RADIUS=576;g=ensayo.Grid(.025)
z=np.asarray(a['calibration'][-1]['z']);assert a['final']['preliminar_igual']
ix=np.ascontiguousarray(2400+np.asarray(a['offsets'],dtype=np.int32)+1)
ff=[a['offsets'].index(i) for i in (-1,0)]
stats={}
with TemporaryDirectory() as tmp:
    so=Path(tmp)/'ext.so'
    subprocess.run(['cc','-O3','-march=native','-ffp-contract=off','-I',str(S),'-shared','-fPIC',
        str(medir.here/'nativo.c'),'-lm','-o',str(so)],check=True)
    L=ct.CDLL(str(so));A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    I=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    L.nativo.argtypes=[ct.c_int]*3+[I,ct.c_double]+[A]*6;L.nativo.restype=None
    def evol(name,start,q,v):
        t0=time.monotonic()
        end=600
        y=folder/(name+'.npy');y0=open_memmap(y,mode='w+',dtype='<f8',shape=((end-start)*1000,len(ix),6))
        for j in range(end-start):
            L.nativo(g.n,1000,len(ix),ix,.001,g.lo,g.hi,g.theta,q,v,y0[j*1000:(j+1)*1000])
        y0.flush()
        print(name,round(time.monotonic()-t0,2),flush=True)
        stats[name]=dict(sha=medir.sha(y),segundos=time.monotonic()-t0)
        return y0
    B=np.load(folder/'final_vacio.npz')
    ext=evol('extension',300,B['q'],B['v'])
    a.update(extension_archivo='extension.npy',extension_fin=600,extension_sha=stats['extension']['sha'])
    p.write_text(json.dumps(a,indent=2,sort_keys=True)+'\n')
    B=np.load(folder/'antes_portadora.npz')
    # Same prelaunch state, without the carrier insertion; no duplicate prelaunch.
    SA=evol('solo_lenta',0,B['q'],B['v'])
    PA=evol('solo_portadora',0,*medir.carrier(ensayo,g,z))
    combined=np.concatenate((np.load(folder/a['final']['archivo'],mmap_mode='r')[1:,ff],ext[:,ff]))
    s=SA[:,ff]; p0=PA[:,ff]; time0=np.arange(1,600001)*.001
    source=combined-s-p0
    F=medir.flux(combined,.025)
    Fs=medir.flux(s,.025);Fp=medir.flux(p0,.025);F0=medir.flux(s+p0,.025)
    actual=F-F0; interference=F0-Fs-Fp
    report=dict(huellas=stats,max_diferencia_campos_volumen_local=np.max(abs(source),axis=(0,1)).tolist())
    for name,f in [('interaccion_M2',actual),('interferencia_bilineal',interference)]:
        results={}
        for u,v in [(0,105),(0,125),(125,240),(125,300),(125,600),(300,600),(450,600)]:
            idx=(time0>u)&(time0<=v)
            values=np.c_[f[idx],f[idx,0]*time0[idx]]
            results[f'{u}_{v}']=dict(firmado=np.trapezoid(values,dx=.001,axis=0).tolist(),
                 L1=np.trapezoid(abs(values),dx=.001,axis=0).tolist())
        report[name]=results
    (folder/'CONTROLES.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
