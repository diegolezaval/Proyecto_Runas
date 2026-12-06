"""Time-contiguous force layout to avoid rescanning the dense acquisition for every FFT."""
from pathlib import Path
import os,sys,time
import numpy as np
from numpy.lib.format import open_memmap
def compact(folder,name,native_rows=None):
    source=folder/(name+'_fuerza.npy')
    target=folder/(name+'_fuerza_por_sonda.npy')
    F=np.load(source,mmap_mode='r'); n=len(F) if native_rows is None else native_rows
    if target.exists():
        U=np.load(target,mmap_mode='r')
        if U.shape[-1]==n:return U
    p=target.with_suffix('.tmp')
    U=open_memmap(p,mode='w+',dtype='<f8',shape=(2,3,F.shape[2],n))
    t=time.monotonic()
    for i in range(0,n,4096):
        j=min(n,i+4096);U[:,:,:,i:j]=F[i:j].transpose(1,3,2,0)
    U.flush();os.replace(p,target)
    for i in (0,n//2,n-1):assert np.array_equal(U[:,:,:,i],F[i].transpose(0,2,1))
    print('transposición',name,round(time.monotonic()-t,1),flush=True,file=sys.stderr)
    return U
if __name__=='__main__':compact(Path(sys.argv[1]),sys.argv[2])
