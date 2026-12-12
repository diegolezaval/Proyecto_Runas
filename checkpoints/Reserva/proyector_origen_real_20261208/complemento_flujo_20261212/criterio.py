"""Sufficient scale for the cross of d with the slow profile δA.
Not an achieved bound on d and not a budget allocation."""
from pathlib import Path
import sys,json
import mpmath as mp
from mpmath import iv
from decimal import Decimal,localcontext,ROUND_CEILING,ROUND_FLOOR
mp.mp.dps=90;iv.dps=90
I=iv.mpf
path=Path(sys.argv[1]);out=Path(sys.argv[2])
t=json.loads((path/'PRUEBA_2200000.json').read_text())
cap=I('6.53662e-6');C=4*iv.pi*60**2*40;h=I('.001')
a=I('1.9509685803780936114e-12')
rows={}
def rounded(x,outward):
 s,a,e,_=x._mpi_[1 if outward else 0]
 with localcontext() as c:
  c.prec=22;c.rounding=ROUND_CEILING if outward else ROUND_FLOOR
  return str(Decimal((-1 if s else 1)*(a<<max(0,e)))/Decimal(1<<max(0,-e)))
for k,row in t['filas'].items():
 phi=k.endswith('Phi');m=1 if phi else 100;g=I(1) if phi else I('.5')
 w=iv.sqrt(m*m*(1-I(m*m)/4000000))
 W=w+I('.001');b=I('.8')/w;delta=b*a*a
 T=I('1.02')*iv.sqrt(b)*sum(I(x) for x in row['perfil']['coef_sup'])
 n0=899998 if k.startswith('original') else 1283998
 # Sup of spectral |A|≤T/(2√δ) and unimodality give TV≤T/√δ,
 # per sign. After multiplying by centered velocity the extra variation
 # is ≤(W−w)T/(2√δ). The small-n split gives 4W+(W−w).
 c1=4*W+(W-w);c2=W+(W-w)/2
 # Up to floor(1/δ): sum 1/n ≤ 1+log(1/(δ n0)).
 # Beyond that: sum n^-3/2≤2/sqrt(floor(1/δ)); use 2.000001.
 # Interpolating neighboring samples preserves bounds with 1.00001 pad.
 coeff=2*C*g*h*h*I('1.00001')*T*(c1*(1+iv.ln(1/(delta*n0)))+I('2.000001')*c2)
 rows[k]=dict(coef_Etau_por_K=rounded(coeff,True),K_max_suficiente_si_todo_lo_demas_cero=rounded(cap/coeff,False),
    condicion='|d_n| <= K n^(-3/2), en las muestras de toda la cola',n0=n0)
res=dict(casos=rows,es_una_condicion_no_resultado=True,
  incluye_solo='-2 C gamma h sum (tau-c) Re(conj(d) delta A)',
  separa_otras_interferencias_y_bordes=True,cargo_nuevo_linea_3=0)
out.write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
