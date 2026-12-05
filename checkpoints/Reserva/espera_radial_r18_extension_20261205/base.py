"""Convenciones idénticas a las de la espera original."""
import hashlib
from pathlib import Path
import numpy as np
FORMA_SHA='9e8b59b8a06192e4f061300f695798f065bb8cf64e403ccae33428ab75f58493'
BR=(('c','cargada','gota_a010'),('g','gemela','gemelo'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def unpack(X,r,w,hf,hz,f,z):
    m=r<40
    q=X[:,0,0]+1j*X[:,0,1]; v=X[:,1,0]+1j*X[:,1,1]
    Z=q[:,m]@(w[m]*f[m]); V=v[:,m]@(w[m]*f[m])
    a=np.angle(Z); adot=np.imag(V/Z); rot=np.exp(-1j*a)
    q*=rot[:,None]; v*=rot[:,None]
    P=np.stack([q-f,X[:,0,2]-z],axis=1)
    D=np.stack([v-1j*adot[:,None]*q,X[:,1,2]],axis=1)
    def proj(A):return np.stack([A[:,0]@(2*w*hf),A[:,1]@(w*hz)],axis=1)
    U,dU=proj(P),proj(D)
    return P,D,U,dU,a,adot
