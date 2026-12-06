"""Signal pipeline receipt: exact replay at independent native r probes and r60 historical samples."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from adquirir import NPROBE,RADS
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
out={}
new,old=map(Path,sys.argv[1:3])
for name in ('original','adelantada'):
    a=np.load(new/(name+'_traza.npy'),mmap_mode='r')
    n=a.shape[0]; b=np.load(old/(name+'.npy'),mmap_mode='r')[1:]
    assert n==len(b),name
    for j in range(0,n,13000):
        x=a[j:j+13000,:18*NPROBE].reshape(-1,3,NPROBE,6)
        q=b[j:j+13000,0].reshape(-1,2,3,2).transpose(0,3,1,2).reshape(-1,2,6)
        assert np.array_equal(x[:,0],x[:,1])
        assert np.array_equal(x[:,0,6:8],q)
    out[name]={'filas':n,'coincide_puerto_intacto':True,'coincide_archivo_anterior_r60':True,'sondas':RADS,
        'sha256':{f:sha(new/f) for f in (name+'_traza.npy',name+'_fuerza.npy',name+'_retoma.npz')}}
print(json.dumps(out,indent=2,sort_keys=True))
