"""Control más holgado. Comparte recintos y normas, cambia la estimación de ambos factores."""
import json,sys
from pathlib import Path
from mpmath import iv
import mpmath as mp
from integral import I,lo,hi,cap,pick,read,save

def revisar(o):
 mp.mp.dps=90;iv.dps=68
 src=read(o/'FUENTES_LEJANAS.json')
 celdas=[r for r in read(o/'BANDA.json') if 'celda' in r]
 assert len(celdas)==512
 agr={}
 for label,inp in src['datos'].items():
  name,f=label.split('/')
  m=1 if f=='Phi' else 100
  gamma=1 if m==1 else I('.5')
  caps=[v['caps'] for r in celdas for k,v in r['pulsos'][name].items() if k.startswith(f+'_')]
  x,x1,d,d1=[I(max(hi(I(t)) for t in col)) for col in zip(*caps)]
  # Factors on B. Work directly in L1. d(log k) has length log(2).
  om=iv.sqrt(6400+m*m)
  w=I('2e-11')
  z=I('0.000436625')
  u=(2+z)*x+d
  du=(2+z)*x1+d1
  v=om*(z*x+d)
  dv=om*(z*x1+d1)+I('1e-6')*(z*x+d)
  h=I('.001');C=4*iv.pi*3600*40
  def coeff(y,dy):
   return 2*h*C*gamma*2*(448*w*y+h*(2*y+iv.ln(2)*dy))
  bv=coeff(u,du);bu=coeff(v,dv)
  Jv=Ju=I(0)
  # Use only the two separate face norms, with full absolute mass of both projectors.
  def prefix(r,z):
   s=I(r[-1][0])
   for a,b in r[-2::-1]:s=pick(I(a),(s+I(b))/z)
   return s
  def radial(key,q,t):
   rows=inp[key]
   def pair(v):return I(v['obs'][0])+I(v['obs'][1])
   # Only filters of orders 0, 2 and 6 are available to the control.
   costs=[t*I(rows[0]['S'][reg])]
   if q is not None:
    for n in (2,6):
     analytic=sum(pair(rows[j])*q**(j+1)/6400 for j in range(n))
     costs.append(t*q**n*I(rows[n]['S'][reg])+analytic)
   return pick(*costs),pair(rows[0])/2
  def pieces(a,b,n):
   for j in range(n):
    yield a+(b-a)*j/n,a+(b-a)*(j+1)/n
  def intervals():
   yield 0,I(0),I('1e-8')
   for n in range(-8,-1):
    for a,b in pieces(I(10)**n,I(10)**(n+1),24):yield 0,a,b
   for reg,a,b in [(0,I('.1'),I('.5')),(1,I('.5'),I('2.5')),(2,I('2.5'),iv.pi-I('.1'))]:
    for x0,x1 in pieces(a,b,64):yield reg,x0,x1
   for n in range(-2,-5,-1):
    for a,b in pieces(I(10)**n,I(10)**(n+1),36):yield 2,iv.pi-b,iv.pi-a
  span=I(0)
  for reg,a,b in intervals():
   span+=b-a
   p=I([lo(a),hi(b)]);wgt=src['observadores'][reg]
   y=2*iv.sin(p/2)
   v2=2*iv.cos(p/2)
   zz=m*m+1600*y*y
   freq=iv.sqrt(zz)
   omega=iv.sqrt(zz*(1-zz/4000000))
   # A second estimate of 1/g from concavity of sin on the small angular arc.
   delta=1600*v2*v2-I('4e-6')
   assert lo(delta)>0
   invg=I(1001)*(om+freq)/delta
   h0=sum(prefix(hist,freq/1000) for hist in inp['prefijo'][:2])
   geom=I('.211')*I(wgt['cara'])+I('2.002')*(I(wgt['corto'])+I(wgt['largo']))
   if lo(a)==0:
    q=None
    # Uniform near zero, 6 for the outgoing column.
    t=I(6)*130000/1600*(I('.212')+I('2.002')*(I(wgt['corto'])+I(wgt['largo'])))
   else:q=4/(y*y);t=geom/(1600*iv.sin(p))
   qg,half=radial('q',q,t);vg,_=radial('v',q,t)
   m0,m1=map(I,inp['modo'])
   corr=I('.021')*(m0/2+1000*(m0*omega+m1)/(delta+I('4e-6')))
   val=I('.515')*(b-a)*invg*(h0+half+1000*(omega*qg+vg)+corr)
   Jv+=val*(v2+I('.00045'));Ju+=val*(y+I('.00045'))/omega
  assert hi(abs(span-iv.pi+I('1e-4')))<mp.mpf('1e-55')
  agr[label]=dict(J_V=cap(Jv),J_U=cap(Ju),coef_V=cap(bv),coef_U=cap(bu),M=cap(bv*Jv+bu*Ju))
 return dict(filas=agr,total_M=cap(sum(I(r['M']) for r in agr.values())))
if __name__=='__main__':
 o=Path(sys.argv[1]);result=revisar(o)
 save(o/'CONTRASTE_AMPLIO.json',result)
 print(result['total_M'])
