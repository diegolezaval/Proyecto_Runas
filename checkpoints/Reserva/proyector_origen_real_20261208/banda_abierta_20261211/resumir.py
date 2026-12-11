"""Publish compressed directed recintos separately from readable maxima."""
from pathlib import Path
from decimal import Decimal,localcontext,ROUND_CEILING
import gzip,sys,json,io
p=Path(sys.argv[1]);o=Path(sys.argv[2])
r=json.loads(p.read_text())
# Round each cap only upward to a readable outward decimal for the table.
def cap(x):
 with localcontext() as c:
  c.prec=5;c.rounding=ROUND_CEILING
  return format(+Decimal(x),'e')
rows=['celda\tk_min\tk_max\tpulso\tcampo_signo\tX\tDX\td\tDd']
for a in r:
 if 'celda' not in a:continue
 for n,p in a['pulsos'].items():
  for label,v in p.items():
   rows.append('\t'.join([str(a['celda']),*a['ks'],n,label,*map(cap,v['caps'])]))
assert len(rows)==1+512*8
with gzip.GzipFile(filename='',fileobj=(o/'RECINTOS.tsv.gz').open('wb'),mode='wb',mtime=0,compresslevel=9) as f:
 f.write(('\n'.join(rows)+'\n').encode())
f=[x for x in r if 'extremo' in x]
assert len(f)==2
(o/'EXTREMOS.json').write_text(json.dumps(f,sort_keys=True,indent=2)+'\n')
