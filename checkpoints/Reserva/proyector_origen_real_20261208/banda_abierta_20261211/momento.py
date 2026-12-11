"""Moment of the tapered band with itself via weighted Parseval."""
import sys,json
from pathlib import Path
from mpmath import iv
import mpmath as mp
from lector_banda import I,lo,hi,Reader,theta
from acotar import up
def primitive(x,derivative):
 x=I(x)
 cap=I(48)/5 if derivative else I(24)/35
 if lo(x)>mp.mpf('.75'):return cap-primitive(hi(1-x),derivative)
 if lo(x)>=mp.mpf('.25'):
  return I(24)/5 if derivative else I(13)/140+x-I('.25')
 z=4*x
 return (48*z**3-72*z**4+I(144)/5*z**5) if derivative else (I(9)/20*z**5-z**6/2+z**7/7)
def cutint(a,b,deriv):
 a=max(mp.mpf(0),min(mp.mpf(1),lo(a)))
 b=max(mp.mpf(0),min(mp.mpf(1),hi(b)))
 # pad the 1-x reflection arithmetic (enclosed at 83 digits)
 return I(max(0,hi(primitive(b,deriv)-primitive(a,deriv))+mp.mpf('1e-76')))
def run(rows,expected=512,kappa_dps=120):
 mp.mp.dps=95;iv.dps=83
 rows=[x for x in rows if 'celda' in x]
 assert [r['celda'] for r in rows]==list(range(expected))
 assert rows[0]['ks'][0]=='0.000025' and rows[-1]['ks'][1]=='0.00005'
 assert all(a['ks'][1]==b['ks'][0] for a,b in zip(rows,rows[1:]))
 iv.dps=kappa_dps;kap=Reader().kap;iv.dps=83
 h=I('.001'); C=4*iv.pi*3600*40; result={}; breaches=[]
 criteria=['1e-5','1e-3','1e-9','1e-7']
 for n,start in (('original',0),('adelantada',-384)):
  report={}
  for f,m,ga in [('Phi',1,I(1)),('chi',100,I('.5'))]:
   top=theta(I('2.5e-5'),m)
   W=top-theta(I('5e-5'),m); norm=[[I(0) for _ in range(3)] for _ in range(4)]
   for r in rows:
    a,b=map(I,r['ks']);c=theta(a,m);e=theta(b,m)
    u=(top-c)/W;v=(top-e)/W
    w0,w1=(cutint(u,v,der) for der in (False,True))
    J=W*iv.sin(c)/(I('.0016')*a*iv.sin(a))
    om=iv.sin(c)/h
    for sign in (-1,1):
     ky=f'{f}_{sign:+d}'
     x,X,d,D=map(I,r['pulsos'][n][ky]['caps'])
     for i,cap in enumerate((x,X,d,D)):
      if hi(cap)>lo(I(criteria[i])):breaches.append([n,ky,r['celda'],['X','DX','d','Dd'][i],up(cap)])
     u0=abs(1-kap)*x+d; u1=J*(abs(1-kap)*X+D)
     v0=abs(1+kap)*x+d; v1=J*(abs(1+kap)*X+D)
     for z,(g0,g1) in enumerate(((u0,u1),(om*v0,om*v1+W*v0/h),(x,J*X),(d,J*D))):
      norm[z][0]+=g0**2*w0;norm[z][1]+=g0**2*w1;norm[z][2]+=g1**2*w0
   a=[iv.sqrt(z[0]) for z in norm]
   b=[iv.sqrt(z[1])+iv.sqrt(z[2]) for z in norm]
   prod=W*a[0]*a[1]
   dr=2*iv.pi*h*C*ga
   E=dr*prod
   M=dr*((abs(I(start)-I('63.209155810178025'))+2*h)*prod
          +h*I(min(hi(a[0]*b[1]),hi(a[1]*b[0]))))
   Q=2*iv.pi*h*2*C*W*a[2]*a[3] if f=='Phi' else I(0)
   report[f]=(E,Q,M)
  report['total']=[sum(r[j] for r in report.values()) for j in range(3)]
  result[n]=report
 both=[sum(x['total'][j] for x in result.values()) for j in range(3)]
 keys=['E','Q','Etau']
 return dict(por_pulso={p:{f:dict(zip(keys,map(up,r))) for f,r in o.items()} for p,o in result.items()},
             conjunto=dict(zip(keys,map(up,both))),maximos={p:{key:[up(I(max(mp.mpf(x['pulsos'][p][key]['caps'][j]) for x in rows))) for j in range(4)] for key in rows[0]['pulsos'][p]} for p in result},
             supera_criterio_local=breaches,cruces_con_resto_incluidos=False,fuerza_futura_incluida=False,cargo_nuevo_linea_3=0)
if __name__=='__main__':print(json.dumps(run(json.loads(Path(sys.argv[1]).read_text())),sort_keys=True,indent=2))
