"""Identidades independientes de enlace, cobertura y suma de cotas sin duplicación."""
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as Dec,getcontext
from integral import I,mp,iv,lo,hi,read,cap,save
import integral as m
import sys
getcontext().prec=82
def check(out):
 mp.mp.dps=100;iv.dps=78
 # Exact forward/backward transformed FV recurrence, including collar ends.
 ix=set(range(2240,2480))|{1,2,3,1000,62637,1500000}
 a=lambda j:F(4*j*j,4*j*j-1)
 for j in ix:
  x=F(2*j+1,2)
  for e in (F(0),F(4)):
   b=2+1/(2*x*x)-e*(1+1/(12*x*x))
   assert b/a(j)-(2-e)==e/(6*j*j)-(2-e/3)/(4*j*j*x)
   assert 1-a(j+1)/a(j)==F(1,j*j*(2*j+3))
   assert b/a(j+1)-(2-e)==e/(6*(j+1)**2)+(2-e/3)/(4*(j+1)**2*x)
   assert 1-a(j)/a(j+1)==-F(1,(j+1)**2*(2*j-1))
 u=(I(4)/6+I('.00045'))/2240**2
 b=lambda n:iv.exp(u*n*(n+1)/2)
 d=lambda n:n*u*b(n)/(2-b(n))
 assert hi((1+d(160))*4801/4799-1)<mp.mpf('.00044')
 assert hi(d(80))<mp.mpf('.000011') and hi((1+d(80))*4799/4801)<1
 assert hi(b(80)*b(160)*I(4*2400**2)/(4*2400**2-1)/2)<mp.mpf('.505')
 assert hi(2*I('.505')*I('1.6')/iv.pi)<mp.mpf('.515')
 assert hi(iv.sqrt(I(64000))/I('2400.5'))<mp.mpf('.1054')
 assert hi(1/iv.sin(I('1e-4')))<10002 and hi(iv.pi**2/6)<mp.mpf('1.645')
 for p,kk,lim in [('.5','1.086',6),('2.5','2.005',28)]:
  assert hi(1+iv.tan(I(p)/2)/3)<mp.mpf(kk) and hi(iv.exp(iv.pi**2/6*I(kk)))<lim
 assert hi(iv.exp(iv.pi**2/6+I(2)/3*(2+iv.ln(I(10002)))))<9200
 # Both descriptions cover k=1e-4. Check all eight X and d enclosures against
 # the far majorant. This is a compatibility test, not an independent phase fit.
 src=read(out/'FUENTES_LEJANAS.json');m.IVOBS=src['observadores']
 right=read(out/'DERECHA.json')[-1];assert Dec(right['k'][1])==Dec('1e-4')
 p=iv.pi-I('1e-4');c=list(m.param(2,p-I('1e-35'),p))
 # Remove dtheta, both signs and 1/g, leaving one normalized sheet majorant.
 c[0]=I(1)
 controls={}
 for key,inputs in src['datos'].items():
  name,f=key.split('/');mass=1 if f=='Phi' else 100
  vals=m.item(2,c,inputs,mass)
  z=mass*mass+c[-1];om=iv.sqrt(z*(1-z/4000000))
  g=c[-3]/(1000*(iv.sqrt(mass*mass+6400)+iv.sqrt(z)))
  upper=sum(a[2] for a in vals)*om*g*I('.505')/(iv.pi*iv.sin(p))
  for sg in ['+1','-1']:
   x,d=[I(t) for t in right['pulsos'][name][f+'_'+sg]['caps']]
   assert hi(x)<hi(upper) and hi(d)<hi(I('2.002')*upper)
   controls[key+'_'+sg]=[cap(x),cap(d),cap(upper),cap(I('2.002')*upper)]
 t=read(out/'BANDA_COTAS.json');q=read(out/'PROPIO.json');near=read(out/'VECINOS.json')
 far=read(out/'LEJANO_4.json');coarse=read(out/'LEJANO_1.json');alt=read(out/'CONTRASTE_AMPLIO.json')
 totals={}
 for key in ('original','adelantada','ambos'):
  terms=dict(propio=Dec(t['propio']['Etau'] if key=='ambos' else q['por_pulso'][key]['total']['Etau']),
   interior=Dec(t['interior'][key][-1]),terminal=Dec(t['terminal'][key][-1]),
   vecinos=Dec(near['suma_solo_dos_tramos'][key]['M_total']),lejano=Dec(far['por_pulso'][key]['M']))
  terms['exterior']=terms['terminal']+terms['vecinos']+terms['lejano']
  terms['partidas_B']=terms['propio']+terms['interior']+terms['exterior']
  totals[key]={k:str(v) for k,v in terms.items()}
 r=Dec('6.58154e-6');group=Dec(totals['ambos']['partidas_B'])
 assert group<Dec('4.492e-8')<Dec(coarse['por_pulso']['ambos']['M'])<Dec(alt['total_M'])<r
 assert t['extremos_componentes']==128
 return dict(revision='09f7c92c7a0c27944dcbdff633f5e84a7eb0b419',comprobaciones_racionales=len(ix)*8,union_k_1e_4_X_d_y_mayorantes=controls,cotas_E_tau=totals,
 contraste_mas_amplio_solo_lejano=alt['total_M'],referencia_previa_a_las_partidas_de_B=str(r),referencia_tras_sustituir_partidas_de_B=str(r-group),
 igualdad_en_vacio='indeterminada',cargo_nuevo_linea_3=0,simulaciones=0)
if __name__=='__main__':
 out=Path(sys.argv[1]);s=check(out);save(out/'BALANCE.json',s)
 print(s['cotas_E_tau']['ambos'])
