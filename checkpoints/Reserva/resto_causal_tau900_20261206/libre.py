import ctypes as ct,sys, time, json
from pathlib import Path
import numpy as np
from adquirir import ensayo
def main(d,out):
    so=ct.CDLL(str(Path(__file__).resolve().with_name('libre.so')))
    A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    so.libre.argtypes=[ct.c_int]*3+[ct.c_double]+6*[A];so.libre.restype=None
    ensayo.RADIUS=1024;g=ensayo.Grid(.025);mass=np.array([g.theta[0],g.theta[0],g.theta[1]])
    stats={}
    for name in ('original','adelantada'):
        tic=time.monotonic()
        with np.load(d/f'{name}_s600.npz') as z:q=z['q'];v=z['v'];assert z['t']==600
        o=np.empty((300000,2,6))
        for p in range(3):
            so.libre(g.n,100000,g.port,.001,g.lo,g.hi,mass,q,v,o[p*100000:(p+1)*100000])
            print(name,700+p*100, time.monotonic()-tic,flush=True)
        np.save(out/f'{name}_libre.npy',o)
        stats[name]=time.monotonic()-tic
    (out/'coste.json').write_text(json.dumps(stats,indent=2)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
