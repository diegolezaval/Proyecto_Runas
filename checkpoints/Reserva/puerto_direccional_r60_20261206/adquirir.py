"""Retoma por bloques, sin recalibrar. No abre donantes."""
from pathlib import Path
import ctypes as ct,hashlib,json,os,subprocess,sys,time
import numpy as np
from numpy.lib.format import open_memmap
here=Path(__file__).resolve().parent; repo=here/'origen'
route=repo/'checkpoints/Reserva'
S=route/'paso2_20261117'
sys.path[:0]=[str(S),str(route/'carga_lenta_adelantada_20261205')]
import ensayo,medir,diseno
NS=320;R0=56.;OFF=round(56/.025); dt=.001;L=17600; h=.025
RADS=[55.9875,56.0125,57.5875,58.0125,58.9875,59.5125,59.9875,60.0125,60.5875,61.5125,61.9875,62.0125,63.5125]
IX=np.ascontiguousarray([round((r-.0125)/h)+1 for r in RADS],dtype=np.int32)
NPROBE=len(IX); NVAR=18*NPROBE+3
ensayo.RADIUS=576;g=ensayo.Grid(h)
def save(p,**kv):
    t=p.with_suffix('.tmp')
    with t.open('wb') as f:
        np.savez(f,**kv); f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def initial(name):
    if name=='original':
        B,Bp=ensayo.envelope(g.r-120);k=np.sqrt(3.2**2-1);u=.010*np.exp(1j*k*(g.r-120))/g.r
        return medir.pad(u*B),medir.pad(u*(1j*3.2*B+k/3.2*Bp))
    return tuple(map(medir.pad,diseno.sample(g.r,-384)*medir.smooth((g.r-60)/5)*medir.smooth((540-g.r)/20)))
def main(out,name,limit,final):
    T0=0 if name=='original' else -384
    assert T0<limit<=final and (final-T0)*1000<1_500_001
    out.mkdir(exist_ok=True);cp=out/(name+'_retoma.npz')
    tp=out/(name+'_traza.npy');sp=out/(name+'_fuerza.npy')
    subprocess.run(['cc','-O3','-march=native','-ffp-contract=off','-I',str(S),'-shared','-fPIC',str(here/'ramas.c'),'-lm','-o',str(here/'ramas.so')],check=True)
    f=ct.CDLL(str(here/'ramas.so')).ramas; A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS'); I=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    f.argtypes=[ct.c_int]*5+[I,ct.c_int,ct.c_int,ct.c_double]+[A]*11;f.restype=ct.c_int
    if cp.exists():
        d=np.load(cp);t=int(d['t']); q,v,e,b,l,w=[d[k] for k in ('q','v','e','b','l','w')]
        F=np.load(tp,mmap_mode='r+');G=np.load(sp,mmap_mode='r+')
    else:
        t=T0;q,v=initial(name)
        e,b=(np.pad(np.stack([a[:,OFF+1:-1],a[:,OFF+1:-1]]),((0,0),(0,0),(1,1))) for a in (q,v))
        l=np.zeros((3,3,L+2));w=np.zeros_like(l)
        F=open_memmap(tp,mode='w+',dtype='<f8',shape=((final-T0)*1000,NVAR))
        G=open_memmap(sp,mode='w+',dtype='<f8',shape=((final-T0)*1000,2,NS,3))
    if t>=limit:return
    tic=time.monotonic()
    for u in range(t,limit):
        if name=='adelantada' and u==0:
            x,y=medir.carrier(ensayo,g,np.array([-.00012151656454642134,9.68321755476696e-05,.002557765422762784]))
            q+=x;v+=y;e[:,:,1:-1]+=x[:,OFF+1:-1];b[:,:,1:-1]+=y[:,OFF+1:-1]
        p=(u-T0)*1000
        assert f(g.n,OFF,L,1000,NPROBE,IX,NS,OFF+1,dt,g.lo,g.hi,g.theta,q,v,e,b,l,w,F[p:p+1000],G[p:p+1000])==0
        if (u+1)%10==0 or u+1==limit:
            F.flush();G.flush()
            assert np.array_equal(q[:,OFF+1:-1],e[0,:,1:-1]) and np.array_equal(v[:,OFF+1:-1],b[0,:,1:-1])
            save(cp,t=u+1,q=q,v=v,e=e,b=b,l=l,w=w)
            print(name,u+1,round(time.monotonic()-tic,2),'replay idéntico',flush=True)
    if limit==final:
        (out/(name+'_completo.json')).write_text(json.dumps(dict(inicio=T0,fin=final,radios=RADS,tiempo=time.monotonic()-tic,lead_celdas=L,sitio_terminacion=R0,fuerza_celdas=NS,rayas=['intacto','retorno_repuesto','retorno_suprimido']),indent=2)+'\n')
if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
