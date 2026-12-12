"""Insumos de la solución armónica. Coordenadas q de las celdas reales del semieje FV."""
import json,ctypes as ct,subprocess,hashlib,tempfile,sys
from pathlib import Path
import numpy as np
base=Path('checkpoints/Reserva/proyector_origen_real_20261208')
here=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def save(p,data):p.write_text(json.dumps(data,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(repo,raw,dest,M):
 assert __debug__ and np.finfo(np.longdouble).nmant>=63
 for f,h in read(here/'DEPENDENCIAS.json').items():assert sha(repo/f)==h,f
 B=repo/base
 sys.path[:0]=[str(B.parent/s) for s in ('proyector_espacial_20261207','calibracion_ciega_lector_20261207')]
 import modos
 ms=modos.all_modes()
 v=np.ascontiguousarray([m['vec'] for m in ms]);w=np.ascontiguousarray([m['weights'] for m in ms])
 data=np.array([[m['rho'],m['norm'],*m['tip']] for m in ms])
 A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
 L=np.ctypeslib.ndpointer(dtype=np.longdouble,flags='C_CONTIGUOUS')
 result={'M':M,'modos':[[float(x) for x in [*r,t[0],t[-1],t[159],t[160]]] for t,r in zip(v,data)],'datos':{}}
 assert sha(raw/'HUELLAS.json')=='150b26ee30972c48d3d66b27bcb4c376457c3f2bc9d4d48df116d542cf9874cf'
 rec=read(B/'residuos_abiertos_20261208/RESULTADO.json')
 for k,h in rec['huellas_input'].items():assert sha(raw/k)==h
 with tempfile.TemporaryDirectory() as t:
  so=Path(t)/'estatico.so'
  subprocess.run(['cc','-fPIC','-shared','-O3','-ffp-contract=off',str(here/'estatico.c'),'-o',str(so),'-lquadmath','-lm'],check=True)
  lib=ct.CDLL(str(so));f=lib.calculo;f.argtypes=[ct.c_int,ct.c_int,A,A,A,A,L,L];f.restype=ct.c_int
  hist=lib.historia;hist.argtypes=[ct.c_int,A,A,A,L];hist.restype=None
  result['historia']={}
  for key in ('adelantada','original'):
   q=np.load(raw/key/'cara_r60.npy');p=np.load(raw/key/'proyeccion_aux.npy')
   if key=='adelantada':
    with np.load(raw/key/'empalme.npz') as u:
     assert np.array_equal(p[384000],u['pre'][6:12]);p[384000]+=u['salto_q'].T.ravel()
   h=np.zeros((6,2),np.longdouble)
   assert len(q)==len(p) and len(q)-1==(984000 if key=='adelantada' else 600000)
   assert q.shape[1:]==(2,3) and p.shape[1:]==(6,) and q.dtype==p.dtype==np.float64
   assert np.sum(abs(q))+3*np.sum(abs(p))<19
   hist(len(q)-1,np.ascontiguousarray(q[:-1]),np.ascontiguousarray(p[:-1]),v,h)
   assert np.max(abs(h))<.01
   result['historia'][key]=[[str(o) for o in r] for r in h]
   with np.load(raw/key/'tau600.npz') as u:y=np.ascontiguousarray(np.vstack([u['q'],u['v']])[:,1:],dtype=np.float64)
   rows=np.zeros((6,8),np.longdouble);stats=np.zeros((2,3),np.longdouble)
   assert f(M,y.shape[1],y,data,v,w,rows,stats)==1
   result['datos'][key]=[[str(o) for o in a] for a in rows]
   assert np.max(abs(rows[:,0]))<1 and np.max(abs(rows[:,4:]))<.01
   assert np.all(rows[:,1]<1) and np.all(rows[:,2]<8000) and np.all(rows[:,3]<10)
  result['pesos']=[[str(o) for o in a] for a in stats]
 save(dest/('ESTATICO_'+str(M)+'.json'),result)
if __name__=='__main__':main(*[Path(s).resolve() for s in sys.argv[1:4]],int(sys.argv[4]))
