"""Fija la forma solamente con tau=240; no lee la nueva traza."""
import json, sys, runpy, hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
root, audit, out=map(lambda x:Path(x).resolve(),sys.argv[1:])
with TemporaryDirectory() as temp:
    sys.argv=[str(audit),str(root),str(Path(temp)/'auditoria.json')]
    ns=runpy.run_path(str(audit))
    p=Path(temp)/'auditoria.json'
    if hashlib.sha256(p.read_bytes()).hexdigest()!='be39045d37e0449034bd501411029154f9f7c3a1f6f09af397bcd4e410d047e8':
        raise ValueError('La auditoría base no coincide')
Q,eq,_,O,B,_,_=ns['parameter_set'](240,40)
g=ns['g']; n=g.port+1; r=g.r[:n]; w=g.w[:n]
window=.5*(1-np.cos(np.pi*np.clip((r-12)/3,0,1)))*.5*(1+np.cos(np.pi*np.clip((r-19)/3,0,1)))
h=(O-B)[[0,2],:n].real*window
h=h/np.sqrt(np.sum(w*(2*h[0]**2+h[1]**2)))
np.save(out,np.stack([r,w,h[0],h[1],*eq['c'][1][:,:n],*eq['g'][1][:,:n]]),allow_pickle=False)
print(json.dumps(dict(template_sha=hashlib.sha256(out.read_bytes()).hexdigest(),
 radio_rms=np.sqrt(np.sum(w*r*r*(2*h[0]**2+h[1]**2))).item(),Q=Q)))
