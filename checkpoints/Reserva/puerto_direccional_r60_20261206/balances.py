"""Read native face-flux and injected work/charge diagnostics only (no directional claim)."""
from pathlib import Path
import sys,json
import numpy as np
from leer import unpack,flux,fsum,PR,P0,P1
from adquirir import NPROBE
d=Path(sys.argv[1]); out={}
for name,t0 in [('original',0),('adelantada',-384)]:
    rec=np.load(d/(name+'_traza.npy'),mmap_mode='r')
    t=t0+.001*(np.arange(len(rec))+1)
    P=rec[:,:18*NPROBE].reshape(len(rec),3,NPROBE,6)
    assert np.array_equal(P[:,0],P[:,1])
    rows={}
    for b in [0,1,2]:
        q,v,z,w=unpack(rec,b); pair=[P0,P1]
        F=flux(q[:,PR],v[:,PR],z[:,PR],w[:,PR])
        inside=flux(q[:,pair],v[:,pair],z[:,pair],w[:,pair])*(56/60)**2
        g=rec[:,-3:] if b!=2 else np.zeros((len(t),3))
        vv=np.c_[v[:,P1].real,v[:,P1].imag,w[:,P1]]
        G=8*np.pi*56**2/.025*np.c_[np.sum(vv*g*[1,1,.5],axis=1),q[:,P1].real*g[:,1]-q[:,P1].imag*g[:,0]]
        rows[str(b)]={f'{lo}_{hi}':{'r60_neto_hacia_dentro':fsum(F,t,lo,hi),
             'r56_neto_hacia_dentro':fsum(inside,t,lo,hi),'trabajo_y_carga_g_hacia_exterior':fsum(G,t,lo,hi)}
             for lo,hi in [(t[0],125),(125,156),(125,240),(156,240),(t[0],240)]}
    out[name]=rows
print(json.dumps(out,indent=2,sort_keys=True))
