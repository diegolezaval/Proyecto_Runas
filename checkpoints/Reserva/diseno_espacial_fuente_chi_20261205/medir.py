"""Replay and differentiate only the previously tested spatial profile, serially."""
import sys,ctypes as ct,subprocess,json,hashlib,time
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from numpy.lib.format import open_memmap
root,prior,out=[Path(p).resolve() for p in sys.argv[1:]]
P=root/'checkpoints/Reserva'
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'mision_paquete_negativo_20261125'))
import simular as old
source=P/'mision_paquete_negativo_20261125'
h={p:s for s,p in (line.split(maxsplit=1) for line in (source/'SHA256SUMS').read_text().splitlines())}
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ck(rel):
    p=source/rel
    assert sha(p)==h[rel]
    return p
def dump(p,obj):p.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
nstep=240000; block=1000; dt=.001; dx=.025
g=old.rejillas()[512,dx]; nr=g.core
w=g.w
p=np.maximum(0.,np.cos(np.pi*g.r[:nr]/12)**4)
p[g.r[:nr]>=6]=0.
weighted=np.zeros(nstep)
for s in range(200,241):
    weighted[:1000*s]+=(.5 if s in (200,240) else 1.)/40.
alpha=np.r_[weighted,0.]+np.r_[0.,weighted];alpha*=.5*dt
assert abs(alpha.sum()-220.)<1e-9
def legacy(c):
    a=prior/'finita'/f'{c}.csv'
    rr=json.loads((prior/'finita'/'RECIBO.json').read_text())[c]
    assert rr['x']==[0.,.5] and rr['dt']==dt and sha(a)==rr['sha_serie']
    return np.genfromtxt(a,delimiter=',',names=True),rr
def build(tmp):
    so=Path(tmp)/'adjunto.so';radial=P/'paso2_20261117'
    expected=json.loads((radial/'MANIFIESTO.json').read_text())['archivos']['radial.c']['sha256']
    assert sha(radial/'radial.c')==expected
    subprocess.run(['cc','-O3','-march=native','-std=c11','-ffp-contract=off','-shared','-fPIC','-I',str(radial),
                    str(HERE/'adjunto.c'),'-lm','-o',str(so)],check=True)
    V=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    lib=ct.CDLL(str(so)); I,D=ct.c_int,ct.c_double
    lib.forward.argtypes=[I,I,I,D,D]+[V]*13+[I];lib.forward.restype=None
    lib.reverse_block.argtypes=[I,I,I,I,D,D]+[V]*11;lib.reverse_block.restype=None
    return lib
def avg(x):return np.trapezoid(x[200:],axis=0)/40
def check_deadline():
    if time.monotonic()>=stop:raise TimeoutError('Límite registrado: 25 minutos')
out.mkdir(exist_ok=False,parents=True)
stop=time.monotonic()+1500
stats={}
rkeys='E Q E40 Q40 E60 Q60 FE40 FQ40 FE60 FQ60 W'.split()
with TemporaryDirectory() as temp:
    lib=build(temp)
    for c in ('cargada','gemela'):
        tick=time.monotonic(); dest=out/c;dest.mkdir()
        rel=f'datos/estados_iniciales/R512_h0.025_{c}.npz'
        q,v=old.leer_estado(ck(rel),g)
        hist,old_rec=legacy(c)
        assert old_rec['sha_estado']==h[rel]
        bg=f'datos/temporal/{c}_sin/serie.csv'
        baseline=ck(bg)
        assert old_rec['sha_apagada']==h[bg]
        dq,dv=[np.zeros_like(q) for _ in range(2)]
        iq=np.zeros(7);L=np.zeros(5);mini=np.zeros(12)
        ckpts=open_memmap(dest/'puntos.npy',mode='w+',dtype='<f8',shape=(241,2,3,g.n+2))
        rows=[];tangent=[]
        for k in range(241):
            check_deadline()
            if k:lib.forward(g.n,block,(k-1)*block,dt,dx,g.lo,g.hi,g.theta,p,w,q,v,dq,dv,iq,L,mini,mini,1)
            ckpts[k]=np.stack((q,v))
            rows.append([*g.measure(q,v,np.ones(g.n))[:6],*iq[[0,1,3,4,6]]])
            tangent.append(L.copy())
        ckpts.flush()
        r=np.array(rows); ar=np.column_stack([hist[k] for k in rkeys])
        maxs=np.max(abs(r-ar),axis=0)
        delta_avg=abs(avg(r-ar))
        np.testing.assert_array_less(maxs,np.full(len(rkeys),1e-9))
        np.testing.assert_array_less(delta_avg,np.full(len(rkeys),1e-11))
        TD=avg(np.array(tangent))
        tick2=time.monotonic()
        print(c,'nominal y tangente',round(tick2-tick,1),'máximo archivo',max(maxs),flush=True)
        B,U=[np.zeros((5,3,g.n+2)) for _ in range(2)]
        G=np.zeros((5,nr))
        Q=np.empty((block+1,3,g.n+2))
        V=np.empty((block+1,12))
        for k in range(239,-1,-1):
            check_deadline()
            q,v=[x.copy() for x in ckpts[k]]
            lib.forward(g.n,block,k*block,dt,dx,g.lo,g.hi,g.theta,p,w,q,v,dq,dv,iq,L,Q,V,0)
            if not np.array_equal(q,ckpts[k+1,0]) or not np.array_equal(v,ckpts[k+1,1]):
                raise ArithmeticError('El bloque de relectura no reproduce el punto siguiente.')
            lib.reverse_block(g.n,block,k*block,nstep,dt,dx,g.lo,g.hi,g.theta,p,w,alpha,Q,V,B,U,G)
            if k%40==0:print(c,'adjunto hasta s',k,round(time.monotonic()-tick2,1),flush=True)
        Gp=G@p
        dif=abs(Gp-TD)
        bound=np.maximum(5e-12,1e-4*abs(TD))
        np.save(dest/'gradiente.npy',G,allow_pickle=False)
        np.save(dest/'nominal.npy',r,allow_pickle=False)
        np.save(dest/'tangente.npy',np.asarray(tangent),allow_pickle=False)
        stats[c]=dict(sha_estado=h[rel],sha_apagada=h[bg],original_sha=old_rec['sha_serie'],archivo_max_abs=maxs.tolist(),
             archivo_media_max_abs=delta_avg.tolist(),media_tangente=TD.tolist(),gradiente_contraido=Gp.tolist(),
             delta_contraccion=dif.tolist(),umbral_contraccion=bound.tolist(),cotejo_adjunto=bool(np.all(dif<bound)),
             segundos_nominal_tangente=tick2-tick,segundos_relectura_adjunto=time.monotonic()-tick2,
             sha_gradiente=sha(dest/'gradiente.npy'),sha_nominal=sha(dest/'nominal.npy'),sha_tangente=sha(dest/'tangente.npy'))
        dump(out/'ADQUISICION.json',stats)
        if not stats[c]['cotejo_adjunto']:raise ArithmeticError('Adjunto y tangente no coinciden')
        del ckpts,Q,V
        print(c,'adjunto completado',stats[c]['delta_contraccion'],flush=True)
