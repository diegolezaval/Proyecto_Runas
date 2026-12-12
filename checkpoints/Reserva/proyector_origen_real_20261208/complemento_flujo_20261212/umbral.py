"""Uniform unweighted own E/Q of a tapered lower-end segment; not first
moment nor its crosses. Consume the reproduced per-sheet mass enclosure."""
import sys,json,math
from pathlib import Path
from masa import I,iv,mp,hi,lo,cx,bound
mp.mp.dps=135; iv.dps=111
h=I('.001'); C=4*iv.pi*60**2*40
path=Path(sys.argv[1]);out=Path(sys.argv[2])
M=json.loads((path/'MASA_2200000.json').read_text());p=I(M['p_max'])
a=I(M['lector']['a']); D=abs(I(M['lector']['Dprima']))
err=I(M['lector']['error_D_relativo']); k=I(M['lector']['K1'])
ctl=json.loads((path/'CONTROL.json').read_text())['multiplicador']
v=I(ctl['v'])
gt=I('0.50343') # gain envelope independently reproduced by CONTROL
assert hi(I(ctl['ganancia_por_hoja_masa_hasta_p'][min(ctl['ganancia_por_hoja_masa_hasta_p'],key=float)]))<lo(gt)
rows={}
for name,row in M['filas'].items():
 m=1 if name.endswith('Phi') else 100;gamma=I(1) if m==1 else I('.5')
 w=iv.sqrt(m*m*(1-I(m*m)/4000000))
 wplus=w+I('.801')*p**2/(w*h)
 # angular measure <= c0 p dp and disjoint signs. R <= B/sqrt(a²+p²);
 # d <= δ is obtained by the per-sheet gain bound BEFORE taking the jump.
 c=I('1.6')/w
 B=[];Delta=[]
 for s in ('-1','1'):
  N=abs(cx(row[s]['N0']))+I(row[s]['radio_N'])
  B.append(N/(iv.pi*D*(1-err)))
  Delta.append(gt*N/iv.pi)
 r1=c*sum(B)*(iv.sqrt(a*a+p*p)-a)
 d1=c*sum(Delta)*p*p/2
 r2=iv.sqrt(2*iv.pi*c*sum(x*x for x in B)*iv.ln(1+(p/a)**2)/2)
 d2=iv.sqrt(2*iv.pi*c*sum(x*x for x in Delta)*p*p/2)
 # Since T interpolates K at the lower pole, bound U via differences in λ.
 lam=1600*p*p;ts=-1600*a*a/(1-a)
 g=I(ctl['g'][str(m)])
 diff=abs(1-k)+v*h*h*(lam-ts)
 u1=diff*r1+d1
 dr1=h*iv.sqrt(m*m+lam)*r1
 P=abs(1-g)*r1*r1+u1*u1/2+v*dr1*dr1
 J=v*r1*dr1
 E=C*gamma*(2*P+2*h*wplus*d2*r2)
 Q=2*C*h*(2*J+d2*r2) if m==1 else I(0)
 rows[name]={t:bound(x) for t,x in dict(R_L1=r1,d_L1=d1,R_l2=r2,d_l2=d2,P_sup=P,J_sup=J,E=E,Q=Q).items()}
res=dict(intervalo=['0',bound(p)],corte_suave_cualquiera_en_0_1=True,casos=rows,
  conjunto={a:bound(sum(I(x[a]) for x in rows.values())) for a in ['E','Q']},
  momento_no_acotado=True,cruces_no_incluidos=True,no_sumar_al_balance=True)
out.write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
