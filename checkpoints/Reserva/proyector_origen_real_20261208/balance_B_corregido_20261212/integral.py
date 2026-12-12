"""Integración con intervalos. Ninguna frecuencia del continuo lejano se muestrea."""
import mpmath as mp
from mpmath import iv
import sys,json
from pathlib import Path
from decimal import Decimal, localcontext, ROUND_CEILING
I=iv.mpf
def lo(z):return mp.mpf(z._mpi_[0])
def hi(z):return mp.mpf(z._mpi_[1])
def cap(z):
 s,m,e,_=z._mpi_[1]
 assert not s
 with localcontext() as c:
  c.prec=20;c.rounding=ROUND_CEILING
  return f'{Decimal(m<<max(e,0))/Decimal(1<<max(-e,0)):.19e}' if m else '0'
def pick(*items):return I(min(hi(z) for z in items))
def read(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def grid(d):
 # (label,region,cell endpoints). All joins are included on both continuous sides.
 for a,b,n,g in [('0','1e-8',1,0),('1e-8','.01',40*d,0),('.01','.5',32*d,0),('.5','2.5',40*d,1)]:
  a,b=I(a),I(b)
  if lo(a)>0 and g==0:
   w=[a*(b/a)**(I(i)/n) for i in range(n+1)]
  else:w=[a+(b-a)*i/n for i in range(n+1)]
  w[0]=a;w[-1]=b
  for i in range(n):yield g,w[i],w[i+1]
 # Reversed k-grid at the upper edge.
 a,b=I('1e-4'),iv.pi-I('2.5')
 n=40*d;w=[iv.pi-a*(b/a)**(I(i)/n) for i in range(n+1)]
 w[0]=iv.pi-a;w[-1]=I('2.5')
 for i in range(n,0,-1):yield 2,w[i],w[i-1]
def param(g,left,right):
 p=I([lo(left),hi(right)])
 width=right-left
 assert lo(width)>0 and lo(left)>=0 and hi(right)<lo(iv.pi)
 s=2*iv.sin(p/2);c=2*iv.cos(p/2);e=s*s
 y=iv.sin(p)
 # dtheta/dp = 1.6 sin p/omega. Cancel sin p against inverse D before estimating.
 # Bound on input admittance using the finite projective collar.
 a0=I('.00044');d2=I('.000011')
 # e<=4; right-side deviation <=80*mu*1.004.
 assert hi((I(4)/6+I('.00045'))/2240**2*80*I('1.004')) < lo(d2)
 rightgap=pick(s+d2,I('2.000011'))
 F=IVOBS[g]
 if lo(left)==0:
  # The regular solution at small p controls the min(index) in Green's formula.
  factor=I(130000)/1600
  F0=(I('.106')*I('2.000011')*I(6)+I('2.002')*(I(F['corto'])+I(F['largo']))*6)
  # For the regular × Jost estimate the first factor ranges over the source;
  # the weighted source norm already dominates its plain norm.
  obs=F0
 else:
  assert lo(y)>0
  factor=1/(1600*y)
  H=e/(6*2399)+I(1)/(2*2399**2)
  face=I('.1054')*I(F['cara'])*pick(I('2.000011'),rightgap+s+H)
  u,v,w=map(I,F['pares'])
  aux=pick(I(F['corto']),u+s*v+e*w)
  obs=face+I('2.002')*(aux+I(F['largo']))
 # norm of one normalized sheet for R and L after multiplication by 1/g.
 base=width*I(2)*I('.505')*I('1.6')/iv.pi
 gap=1600*c*c-I('4e-6')
 assert lo(gap)>0
 gains=tuple([I(1)]+[(4/e)**i for i in range(1,11)]) if lo(left)>0 else (I(1),)
 return (base,obs*factor,s+a0,c+a0,rightgap,gap,gains,1600*e)
def item(g,con,data,m):
 base,green,ug,vg,rg,gap,r,lam=con
 z=lam+m*m;omega=iv.sqrt(z*(1-z/4000000));freq=iv.sqrt(z)
 ig=I(1000)*(iv.sqrt(m*m+6400)+freq)/gap
 L=I(4799)/4801; kb=L*I('1.000011')
 def hist(table):
  step=freq/1000
  u=I(table[-1][0])
  for S,E in table[-2::-1]:u=pick(I(S),(I(E)+u)/step)
  return u
 l,b,d=map(hist,data['prefijo'])
 pre=pick(b+kb*l,d+L*rg*l)
 def rows(key):
  a=data[key]
  e=[I(k['obs'][1])+kb*I(k['obs'][0]) for k in a]
  y=I(0);best=[]
  for t,r0 in enumerate(r):
   if t:y+=r0*e[t-1]/6400
   best.append(y+r0*I(a[t]['S'][g])*green)
  return pick(*best),e[0]
 qr,qt=rows('q'); vr,vt=rows('v')
 ret=(omega*qr+vr)*1000+qt/2
 q3,v3=map(I,data['modo'])
 third=I('.02001')*((omega*q3+v3)*1000/(gap+I('4e-6')+I('7.32486e-7'))+q3/2)
 # two signs, both spatial sheets and directed width.
 parts=[base*ig*x for x in (pre,ret,third)]
 return [[v*vg,v*ug/omega,v/omega] for v in parts]
def run(path,d):
 global IVOBS
 mp.mp.dps=90;iv.dps=65
 src=read(path/'FUENTES_LEJANAS.json');IVOBS=src['observadores']
 coef=read(path/'BANDA_COTAS.json')['filas']
 keys=list(src['datos'])
 tab={key:[[[I(0) for i in range(3)] for t in range(3)] for g in range(3)] for key in keys}
 count=0;last=I(0);total=I(0)
 for g,a,b in grid(d):
  assert hi(abs(a-last))<mp.mpf('1e-55')
  last=b;count+=1;total+=b-a
  params=param(g,a,b)
  for k in keys:
   vals=item(g,params,src['datos'][k],1 if k.endswith('/Phi') else 100)
   for t in range(3):
    for i in range(3):tab[k][g][t][i]+=vals[t][i]
 assert hi(abs(total-(iv.pi-I('1e-4'))))<mp.mpf('1e-55')
 report={};sums={}
 for key in keys:
  vals=tab[key]
  def combine(rows):return [sum(row[i] for row in rows) for i in range(3)]
  V,U,X=combine([row for cell in vals for row in cell])
  a,b=map(I,coef[key]['coef_J_V_U'])
  r,t=map(I,coef[key]['coef_energia_V_U'])
  q=I(coef[key]['coef_carga_X'])
  terms=[a*V,b*U,a*V+b*U,r*V+t*U,q*X]
  def compact(v):return {name:cap(z) for name,z in zip(['M_B_R','M_R_B','M','E','Q'],v)}
  report[key]={'J_V_U_X':list(map(cap,[V,U,X])), 'cotas':compact(terms),
    'J_V_U_X_por_region_y_origen':[[list(map(cap,r)) for r in s] for s in vals]}
  for label in (key.split('/')[0],'ambos'):
   if label not in sums:sums[label]=[I(0)]*5
   for i,t in enumerate(terms):sums[label][i]+=t
 result={'paneles':count,'filas':report,'por_pulso':{k:compact(a) for k,a in sums.items()},
 'tramo_k':['1e-4','pi'],'orden_p':['0...0.5','0.5...2.5','2.5...pi-1e-4'],'orden_origen':['prefijo','retoma','correccion_linea_3'],
 'cargo_nuevo_linea_3':0,'pasos_M2':0,'incluye_fuerza_futura':False,'igualdad_vacio':'indeterminada'}
 return result
if __name__=='__main__':
 o=Path(sys.argv[1]);d=int(sys.argv[2]);result=run(o,d)
 save(o/f'LEJANO_{d}.json',result)
 print(result['por_pulso'])
