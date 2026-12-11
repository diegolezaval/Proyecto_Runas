"""Independent diagnostics plus hashes, coverage and endpoint comparisons."""
import json,sys,zipfile,ctypes as ct,hashlib,subprocess
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def digest(b):return hashlib.sha256(b).hexdigest()
def load_attachment(path):
 data=path.read_bytes()
 assert digest(data)=='5ae60f1ed335537bb5dd3b0f0481573404e010ee9e95112504e513f6fc57dd9c'
 with zipfile.ZipFile(path) as z:
  cert=json.loads(z.read('RECIBO.json'))
  for f,h in cert['sha256_de_contenidos'].items():assert digest(z.read(f))==h,f
  return {s:json.loads(z.read(s+'.json')) for s in ['LECTOR','WEYL','CONTRASTE_FV','EJEMPLO_LOCAL','FUENTES']}
def verify(adj,repo,work,rows=None):
 data=load_attachment(adj)
 for rel,h in data['FUENTES'].items():assert digest((repo/rel).read_bytes())==h,rel
 w=data['WEYL']
 assert w['celdas']==512 and w['k']==['0.000025','0.00005']
 mv=max(r['sup_m'] for r in w['subintervalos']);dv=max(r['sup_D_m'] for r in w['subintervalos'])
 assert mv<6.925e-4 and dv<2.307e-4 and all(x['m'][1][1]<0 for x in w['subintervalos'])
 con=data['CONTRASTE_FV']['control_diagnostico_no_usado_para_cerrar_el_semieje']
 so=work/'contraste.so';subprocess.run(['cc','-O3','-shared','-fPIC','-ffp-contract=off',HERE/'contraste_fv.c','-o',so,'-lm'],check=True)
 f=ct.CDLL(str(so)).control
 f.argtypes=[ct.c_double,ct.c_int,np.ctypeslib.ndpointer(dtype=np.float64)];f.restype=None
 diff={}
 for k,r in con.items():
  r0=w['controles'][k]
  a=np.asarray(r0['m'])+0.;b=np.asarray(r0['D_m'])+0.
  c=[]
  for fac in (64,128):
   out=np.empty(4); f(float(k),fac,out)
   A=abs(complex(*out[:2])-complex(*a.mean(axis=1)))
   B=abs(complex(*out[2:])-complex(*b.mean(axis=1)))
   err=r[str(fac)]
   assert abs(A-err['diferencia_m'])<5e-14,k
   assert abs(B-err['diferencia_D_m'])<5e-11,k
   c.append([A,B])
  diff[k]=c
 from momento import run
 edge=['0.000025','0.00003','0.0000375','0.000045','0.00005']
 cap={'caps':['1e-5','1e-3','1e-9','1e-7']}
 p={n:{f'{g}_{s:+d}':cap for g in ['Phi','chi'] for s in (-1,1)} for n in ['original','adelantada']}
 syn=run([dict(celda=j,ks=[a,b],pulsos=p) for j,(a,b) in enumerate(zip(edge,edge[1:]))],4,kappa_dps=84)
 for k,expected in data['EJEMPLO_LOCAL']['conjunto'].items():
  assert abs(float(syn['conjunto'][k])/expected-1)<2e-12,k
 end=0
 if rows:
  for row in rows:
   if 'extremo' not in row:continue
   old=data['LECTOR']['extremos'][row['extremo']]
   for n,p in row['pulsos'].items():
    for k,r in p.items():
     for t,x in zip(('X','D_X','d','D_d'),r['signed']):
      for i,y in enumerate(old[n][k][t]['rectangulo']):
       assert max(y[0],x[i][0])<=min(y[1],x[i][1]),(n,k,t,y,x)
       end+=1
 return dict(controles_FV=diff,ejemplo_local_reproducido=syn['conjunto'],intersecciones_de_extremos=end,sup_m=mv,sup_D_m=dv,
             celdas_Weyl_del_adjunto=512,huellas_relativas_del_adjunto=12,revision_weyl_independiente='cinco puntos, dos radios; no se usa la dispersión como garantía del semieje')
if __name__=='__main__':
 a,b,c=map(Path,sys.argv[1:4])
 print(json.dumps(verify(a,b,c,json.loads(Path(sys.argv[4]).read_text()) if len(sys.argv)>4 else None),sort_keys=True,indent=2))
