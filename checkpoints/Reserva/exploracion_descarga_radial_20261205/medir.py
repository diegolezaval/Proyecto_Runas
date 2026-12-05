"""Serial acquisition, with strict pulse, branch-count and runtime limits."""
import sys,hashlib,json,time,subprocess,ctypes as ct
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
HERE=Path(__file__).resolve().parent
P=Path(sys.argv[1]).resolve()/'checkpoints/Reserva'
OUT=Path(sys.argv[2]).resolve()
MODE=sys.argv[3]
sys.path.insert(0,str(P/'mision_paquete_negativo_20261125'))
import simular as old
from diseno import ensayo
M=P/'mision_paquete_negativo_20261125'
L=P/'mision_extraccion_radial_20261124'
h={p:s for s,p in (line.split(maxsplit=1) for line in (M/'SHA256SUMS').read_text().splitlines())}
ME,MQ=1.66414371e-6,1.84762579e-6
DIR=np.array([[1.,0.],[0.,1.],[2**-.5,2**-.5],[2**-.5,-2**-.5]])*.25
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def verified(rel):
    f=M/rel
    if sha(f)!=h[rel]:raise ValueError('SHA inválido: '+rel)
    return f
def build(tmp):
    fn=Path(tmp)/'prueba.so'
    radial=P/'paso2_20261117'
    m=json.loads((radial/'MANIFIESTO.json').read_text())
    assert sha(radial/'radial.c')==m['archivos']['radial.c']['sha256']
    subprocess.run(['cc','-O3','-march=native','-std=c11','-ffp-contract=off','-shared','-fPIC','-I',str(radial),str(HERE/'pulso.c'),'-lm','-o',str(fn)],check=True)
    lib=ct.CDLL(str(fn))
    V=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    I,D=ct.c_int,ct.c_double
    lib.advance.argtypes=[I,I,D,D]+[V]*6;lib.advance.restype=None
    lib.fuente.argtypes=[I,I,I,D,D]+[V]*6+[I,V,V,D,D,V];lib.fuente.restype=I
    return lib
def state_sources(cfg,dt):
    data={}
    for c in ['cargada','gemela']:
        pf=f'datos/estados_iniciales/R512_h0.025_{c}.npz'
        f=verified(pf)
        q,v=old.leer_estado(f,cfg)
        pp=f'datos/{"temporal" if dt==.001 else "principal"}/{c}_sin/serie.csv'
        table=np.genfromtxt(verified(pp),delimiter=',',names=True)[:241]
        if not np.array_equal(table['s'],np.arange(241)):raise ValueError('cadencia')
        inv0=np.array(cfg.measure(q,v,np.ones(cfg.n))[:6])
        old0=np.array([table[x][0] for x in ('E','Q','E40','Q40','E60','Q60')])
        if np.max(abs(inv0-old0))>1e-10:raise ValueError('Estado/control incompatibles')
        data[c]=(q,v,table,h[pf],h[pp],inv0-old0)
    return data
def run(lib,g,out,z,source,dt,c,deadline):
    t0=time.perf_counter(); z=np.asarray(z,dtype=float)
    q,v=(a.copy() for a in source[:2])
    profile=np.ones(g.n)
    ns=np.count_nonzero(g.r<6); forma=np.cos(np.pi*g.r[:ns]/12)**4
    peso=4*np.pi*g.w[:ns]*forma
    F=np.zeros(6); W=np.zeros(3)
    st=round(1/dt)
    p=np.stack([np.arange(241,dtype=float)]*14,axis=1)
    taps=np.empty((241,2,3,4))
    i=[g.core,g.core+1,g.port,g.port+1]
    for k in range(241):
        if time.monotonic()>deadline:raise TimeoutError('Límite total de 18 min')
        if k:
            if k<=32:
                abort=lib.fuente(g.n,st,(k-1)*st,dt,g.dx,g.lo,g.hi,g.theta,q,v,F,ns,forma,peso,*z,W)
                if abort:raise ValueError(f'Techo W+ rebasado {c} s={k-1+abort*dt} {W}')
                if k==32 and W[0]>1.7e-5:raise ValueError(f'Techo W neto rebasado {c} {W}')
            else:lib.advance(g.n,st,dt,g.dx,g.lo,g.hi,g.theta,q,v,F)
        p[k,1:]=[*g.measure(q,v,profile)[:6],*F[[0,1,3,4]],*W]
        taps[k,0]=q[:,i];taps[k,1]=v[:,i]
    assert np.isfinite(p).all() and np.isfinite(taps).all()
    a=out/f'{c}.csv'
    np.savetxt(a,p,fmt='%.17g',delimiter=',',header='s,E,Q,E40,Q40,E60,Q60,FE40,FQ40,FE60,FQ60,W,Wpos,Wpos_celdas',comments='')
    tr=out/f'{c}_caras.npy';np.save(tr,taps,allow_pickle=False)
    return dict(segundos=time.perf_counter()-t0,pasos=240*st,dt=dt,x=z.tolist(),rama=c,sha_serie=sha(a),sha_caras=sha(tr),
      sha_estado=source[3],sha_apagada=source[4],delta_inicial=source[5].tolist(),trabajo=W.tolist())
def main():
    OUT.mkdir(exist_ok=True,parents=True)
    ledger=OUT/'RELOJ.json'
    if MODE=='diagnostico':
        assert not ledger.exists()
        dump(ledger,dict(inicio=time.monotonic()))
        todo=[(f'd{i}{tag}',z*sign) for i,z in enumerate(DIR) for tag,sign in [('p',1),('m',-1)]]
        step=.001
    elif MODE in ('finita','paso'):
        result=json.loads((OUT/'SELECCION.json').read_text())
        assert result['candidato'] is not None
        x=np.array(result['candidato']['x'])
        assert np.linalg.norm(x)<=.5000001 and result['candidato']['puntuacion']>0
        if MODE=='paso':
            f=json.loads((OUT/'RESULTADO.json').read_text())
            assert f['activa_control_paso']
        todo=[(MODE,x)];step=.001 if MODE=='finita' else .0005
    else:raise ValueError(MODE)
    end=json.loads(ledger.read_text())['inicio']+1080
    g=old.rejillas()[512,.025]; data=state_sources(g,step)
    with TemporaryDirectory() as tmp:
        lib=build(tmp)
        for case,z in todo:
            out=OUT/case;out.mkdir(exist_ok=False)
            R={}
            for c in data:
                R[c]=run(lib,g,out,z,data[c],step,c,end)
                print(case,c,round(R[c]['segundos'],1),R[c]['trabajo'],flush=True)
            dump(out/'RECIBO.json',R)
if __name__=='__main__':main()
