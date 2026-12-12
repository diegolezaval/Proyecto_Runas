"""Recálculo de la banda y ambos tramos adyacentes. Un trabajador."""
import sys,os,hashlib,json
from pathlib import Path
base=Path('checkpoints/Reserva/proyector_origen_real_20261208')
repo,raw,out=[Path(v).resolve() for v in sys.argv[1:]]
here=Path(__file__).resolve().parent
b=repo/base
sys.path[:0]=[str(t) for t in (b/'banda_abierta_20261211',b/'cruces_exteriores_20261212',b/'batido_2_3_20261211',b.parent/'proyector_espacial_20261207',b.parent/'calibracion_ciega_lector_20261207')]
import acotar as ac, reagrupar as nuevo,puente, momento
assert __debug__ and ac.np.finfo(ac.L).nmant>=63
for f,h in puente.read(puente.HERE/'FUENTES.json').items():assert ac.sha(repo/f)==h,f
nuevo.instalar(ac)
# A nonuniform vector catches a regression on the binding of the radii.
def control():
 import numpy as np
 from mpmath import mp,iv
 mp.dps=95;iv.dps=83
 g=np.zeros((2,4,6),dtype=ac.L)
 e=np.arange(81,dtype=ac.L)+1
 c=(mp.mpf(6400),mp.mpf(1),g,None,np.zeros((72,6),dtype=ac.L),e,e[9:].reshape(12,6))
 test=nuevo.evaluate_native(c,ac.I('.000025'))[0]
 for branch in test:
  for i,z in enumerate(branch):assert i+2<ac.hi(z.v)<i+2.001
control()
from types import SimpleNamespace
o=SimpleNamespace(repo=repo,raw=raw,weyl=here/'WEYL.json',output=out/'BANDA.json',N=1250000,cells=[0,512],div=16)
ac.main(o)
puente.save(out/'PROPIO.json',momento.run(puente.read(o.output)))
puente.compute(repo,raw,out)
