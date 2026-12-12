"""Annulus with improved geometry; original q32 partition is unchanged."""
import json,sys
from pathlib import Path
import mpmath as mp
mp.mp.dps=80
p,o=map(Path,sys.argv[1:3])
data=json.loads((p/'ANILLO_REFINADO.json').read_text())['filas']
rr=json.loads((p/'RESTA.json').read_text())['resultados'][0]['por_radio']
limit=mp.mpf('6.53662e-6')
nu=mp.mpf('6e-18')
same=lambda r,z:mp.mpf(r['nu'][0])<=mp.mpf(z)<=mp.mpf(r['nu'][1])
rows=[r for r in data if same(r,nu)]
assert len(rows)==2
a=min(mp.mpf(t['momento_fisico_en_anillo'][0]) for t in rows)
b=max(mp.mpf(t['momento_fisico_en_anillo'][1]) for t in rows)
r=max(abs(mp.mpf(z)) for t in rows for z in t['resto_anillo_integrado'])
s0=min(mp.mpf(v['referencia_total_mas_resto_W'][0]) for v in rr)-r
s1=max(mp.mpf(v['referencia_total_mas_resto_W'][1]) for v in rr)+r
fail=max(mp.mpf(t['perdidas']['fuga']) for t in data if same(t,'8e-18'))
h=mp.mpf('.001');n=mp.mpf('.2')/nu
κ=mp.mpf('1.4e-18')
minκ=(mp.log(mp.mpf('1e29'))+mp.mpf('1.5')*mp.log(n))/n
s=lambda x:mp.nstr(x,23)
result=dict(q=32,Lambda1='2e-21',Lambda2=s(nu),tau_transicion_Lambda2=s(h*32/nu),alcance='solo cruce de masa chi en W2-W1',
    intervalo=list(map(s,[a,b])),resto_anillo_radio=s(r),resto_anillo_radio_dividido_por_saldo=s(r/limit),
    subtotal_condicionado_sin_otras_partidas=list(map(s,[s0,s1])),
    primera_fuga_grande_Lambda2='8e-18',fuga_Etau=s(fail),fuga_sobre_saldo=s(fail/limit),
    Jost_amortiguamiento_requerido_en_n_para_Lambda2_n_0p2=s(minκ),factor_mejora_amortiguamiento=s(minκ/κ),
    cola_fisica_completa=False,cargo_nuevo_linea_3=0)
o.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
