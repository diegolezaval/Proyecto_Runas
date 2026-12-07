"""Post-test linear attribution of blind-null output; not part of the calibration fit."""
import json
import numpy as np
from pathlib import Path
from scipy.fft import next_fast_len
from calibracion import t,incoming,face,integ
def run(root):
 end=np.searchsorted(t,240.)+2;tc=t[:end];L=next_fast_len(int(2.45*end))
 def read(f):
  with np.load(root/f) as a: q=a['phi'][:end];z=a['chi'][:end]
  return incoming(q,1,L)[1],incoming(z,100,L)[1]
 a=read('entrada_A.npz')
 b=read('oraculo_ligados.npz')
 r=tuple(x-y for x,y in zip(a,b))
 def stat(F):
  return integ(F,tc,(0,240)).tolist()
 fa,fb,fr=(face(*x) for x in (a,b,r))
 return dict(total=stat(fa),en_ligados_solos=stat(fb),en_retorno_solo_por_linealidad=stat(fr),interferencia=(np.array(stat(fa))-stat(fb)-np.array(stat(fr))).tolist())
if __name__=='__main__':print(json.dumps(run(Path('datos')),indent=2,allow_nan=False))
