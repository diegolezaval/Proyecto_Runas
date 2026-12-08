"""Cotas finitas de flujos de cluster con los polos artificiales; no son una cola."""
import mpmath as mp
from mpmath import iv
from pathlib import Path
import sys,json
mp.mp.dps=70
iv.dps=60
I=iv.mpf
J=iv.mpc
src=json.load(open(sys.argv[1]))
old=json.load(open(sys.argv[2]))['intervalos']
cl=src['cluster_leido']['amplitudes_uniformes_modos_fisicos']
K=I(src['geometria']['kappa'])
C=4*iv.pi*3600*40
def mx(i):return max(abs(mp.mpf(x)) for x in i._mpi_)
def up(x):return float(mx(x)*mp.mpf('1.000000000001'))
def hull(x):
 a,b=map(mp.mpf,x); d=mp.mpf('2e-40')*max(mp.mpf('1e-60'),abs(a),abs(b))
 return I([a-d,b+d])
def pole(branch,field):
 XX=VV=DD=DV=I(0)
 for z in old.values():
  for row in z['ramas'][branch]['canales'][str(field)].values():
   a=I(mx(abs(J(hull(row['residuo'][0]),hull(row['residuo'][1])))))
   v=a*I(mx(hull(row['sin'])))*1000
   dk=I(mx(hull(z['K1'])-K))
   XX+=a; VV+=v; DD+=dk*a; DV+=dk*v
 return XX,VV,DD,DV
def packet(branch,field):
 a=cl[branch]
 def vv(k):
  r=a[k]
  return abs(J(r[0],r[1])) if field==1 else I(r[2])
 return tuple(map(vv,['sup_q_por_cara','sup_v_por_cara','sup_d','sup_dvel']))
def bounds(n,a,b):
 dt=I('.001'); duration=I(b-a); W=I(str(b))-I('63.209155810178025')
 # Exact trapezoid weighted total variation including both external ends <= 4W.
 result={}
 for key in ('cluster','cruce_cluster_polos'):
  Bs=Os=Qs=I(0)
  for f,gamma in ((1,I(1)),(100,I('.5'))):
   X,V,D,DV=packet(n,f)
   Y,WV,F,FV=pole(n,f)
   if key=='cluster':
    Bs+=C*gamma/2*(abs(1-K*K)*X*X+2*abs(K)*X*D+D*D)
    Os+=C*gamma*(DV*X+V*D)
    if f==1:Qs+=2*C*D*X
   else:
    Bs+=C*gamma*(abs(1-K*K)*X*Y+abs(K)*(X*F+Y*D)+D*F)
    Os+=C*gamma*(DV*Y+FV*X+V*F+WV*D)
    if f==1:Qs+=2*C*(D*Y+F*X)
  result[key]={"sup_primitiva_B":up(Bs),"sup_E_oblicua":up(Os),"sup_corriente_Q":up(Qs),
    "max_E":up(2*Bs+duration*Os),"max_Q":up(duration*Qs),
    "max_M":up(4*W*Bs+duration*W*Os)}
 return result
out={n:bounds(n,900,1000) for n in cl}
Path(sys.argv[3]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
