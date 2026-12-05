"""Esperas originales R256 desde tau240. Sin excitación; ramas en serie."""
import hashlib, json, sys, time
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
from numpy.lib.format import open_memmap
root,out=map(lambda x:Path(x).resolve(),sys.argv[1:])
sys.path.insert(0,str(root/'checkpoints/Reserva/paso3_20261118'))
import retencion as m
from ensayo import RADIUS, NAMES
assert RADIUS==256 and m.DX==.025 and m.PASOS['dt0005']==.0005
out.mkdir(exist_ok=False,parents=True)
g=m.Grid(m.DX); f,_,_=g.equilibrium()
source=m.entradas()
manifest=json.loads((m.HERE/'MANIFIESTO_RETENCION.json').read_text())
step=.0005; dt=.05; nrow=1201; width=g.port+1
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
receipt=dict(insumos=source,caja=RADIUS,dx=m.DX,dt=step,cadencia=dt,filas=nrow,ramas={})
with TemporaryDirectory() as work:
    adv=m.native(Path(work))
    for case in m.CASOS:
        t0=time.perf_counter(); q,v=m.estado_inicial(case,g,f)
        p=out/(case+'.npy')
        rec=open_memmap(p,mode='w+',dtype='<f8',shape=(nrow,2,3,width))
        intg=np.zeros(6); cuts=[]; samples=[]
        for k in range(nrow):
            if k: adv(g.n,100,step,g.dx,g.lo,g.hi,g.theta,q,v,intg)
            rec[k,0]=q[:,1:width+1]; rec[k,1]=v[:,1:width+1]
            if k%10==0: samples.append(intg.copy())
            if k%400==0:
                t=240+k//20
                rel=f'datos/dt0005/{case}/tau{t}.npz'
                src=(m.HERE/rel) if k else (m.PASO2/f'datos/{case}.npz')
                source_hash=manifest[rel]['sha256'] if k else source[str(src.relative_to(root))]
                assert sha(src)==source_hash
                with np.load(src,allow_pickle=False) as ref:
                    err=[float(np.max(abs(x[:,1:-1]-ref[key]))) for key,x in (('q',q),('v',v))]
                    fluxerr=float(np.max(abs(intg-ref['flujo_desde_240']))) if k else 0.
                assert err==[0.,0.] and fluxerr<=1e-13,(case,t,err,fluxerr)
                cuts.append(dict(tau=t,max_q_v=err,max_integrales=fluxerr,sha=source_hash))
                print(case,t,err,flush=True)
        rec.flush(); del rec
        rel=f'datos/dt0005/{case}/serie.csv'; series=m.HERE/rel
        assert sha(series)==manifest[rel]['sha256']
        table=np.genfromtxt(series,delimiter=',',names=True)
        err=np.max(abs(np.array(samples)-np.column_stack([table[k] for k in NAMES[-6:]])),axis=0)
        assert len(table)==121 and np.max(err)<=1e-13
        elapsed=time.perf_counter()-t0
        receipt['ramas'][case]=dict(pasos=(nrow-1)*100,archivo=p.name,bytes=p.stat().st_size,
          sha256=sha(p),cortes=cuts,flujo_max_abs_121=err.tolist(),serie_archivada_sha=sha(series),segundos=elapsed)
(out/'ADQUISICION.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
