"""Sustitución de las cuatro partidas de B, sin sumarlas dos veces."""
from pathlib import Path
import sys,json,io,csv,gzip,math
from fractions import Fraction
import mpmath as mp
from mpmath import iv
from integral import I,hi,lo,read,save,cap
def run(repo,out):
 b=repo/'checkpoints/Reserva/proyector_origen_real_20261208'
 sys.path[:0]=list(map(str,[b/'cruces_banda_20261211',b/'banda_abierta_20261211',b/'batido_2_3_20261211',b/'cruces_exteriores_20261212']))
 import auditar as a
 from banda import faces
 import cercanos
 mp.mp.dps=142;iv.dps=125
 rows=read(out/'BANDA.json'); cells=[c for c in rows if 'celda' in c]
 assert [c['celda'] for c in cells]==list(range(512))
 data={};ed={}
 line=['celda\tk_min\tk_max\tpulso\tcampo_signo\tX\tDX\td\tDd']
 for r in cells:
  i=r['celda'];ed[i]=list(map(Fraction,r['ks']))
  assert ed[i][0]<ed[i][1] and (i==0 or ed[i-1][1]==ed[i][0])
  for k,kv in r['pulsos'].items():
   for f,row in kv.items():
    data[i,(k,f)]=list(map(I,row['caps']))
    line.append('\t'.join([str(i),*r['ks'],k,f,*row['caps']]))
 assert len(data)==4096 and ed[0][0]==Fraction('.000025') and ed[511][1]==Fraction('.00005')
 tsv=out/'NUEVOS.tsv.gz'
 with gzip.GzipFile(filename='',fileobj=tsv.open('wb'),mode='wb',mtime=0,compresslevel=9) as f:f.write(('\n'.join(line)+'\n').encode())
 a.load_tsv=lambda p:(data,ed)
 tab=a.rows(tsv)
 mo=read(b/'tercer_modo_fisico_20261210/RESULTADO.json')
 EF=faces(repo,mo);mp.mp.dps=142;iv.dps=125
 term,ct=a.edge(tab,read(b/'extremo_weyl_20261208/TERMINAL.json'),mo,EF)
 h=I('.001');C=4*iv.pi*3600*40
 filas={}
 for (pulse,f),q in tab.items():
  m,g=(1,I(1)) if f=='Phi' else (100,I('.5'))
  W=a.th(I('2.5e-5'),m)-a.th(I('5e-5'),m)
  ef=I(2)*h*C*g*2*W
  xy=[vals for (s,(p,name)),vals in data.items() if p==pulse and name.startswith(f+'_')]
  assert len(xy)==1024
  X=I(max(hi(v[0]) for v in xy));D=I(max(hi(v[2]) for v in xy))
  U=X*I('2.000436625')+D
  V=(X*I('.000436625')+D)*iv.sin(a.th(I('2.5e-5'),m))/h
  filas[pulse+'/'+f]=dict(coef_temporal=list(map(cap,q['coef_temporal'])),coef_J_V_U=[cap(2*iv.sqrt(h*W/iv.pi)*v) for v in q['coef_temporal']],
    coef_energia_V_U=[cap(ef*U),cap(ef*V)],coef_carga_X=cap(2*ef*(D+I('2.002')*X)) if f=='Phi' else '0',
    interiores=list(map(cap,q['orientaciones'])),terminal=list(map(cap,term[pulse,f]['orientaciones'])))
 # Check new boxes against the previously published endpoints and the adjacent limits.
 controls=0
 ends=[r for r in rows if 'extremo' in r]
 old=read(b/'banda_abierta_20261211/EXTREMOS.json')
 for side,row in enumerate(ends):
  other=read(out/('CONTROL_DERECHA.json' if side else 'CONTROL.json'))['salto_extremo']
  for pulse,fields in row['pulsos'].items():
   for tag,v in fields.items():
    for i,comp in enumerate(v['signed']):
     for l,new in enumerate(comp):
      cc=[new,old[side]['pulsos'][pulse][tag]['signed'][i][l]]
      if i%2==0:cc.append(other[pulse][tag]['signed'][i//2][l])
      assert max(z[0] for z in cc)<=min(z[1] for z in cc)
      controls+=1
 assert controls==128
 res=dict(filas=filas,interior=a.report(tab,'orientaciones'),terminal=a.report(term,'orientaciones'),controles_terminal=ct,extremos_componentes=controls,propio=read(out/'PROPIO.json')['conjunto'])
 save(out/'BANDA_COTAS.json',res)
 cercanos.main(repo,out)
if __name__=='__main__':run(*[Path(t).resolve() for t in sys.argv[1:]])
