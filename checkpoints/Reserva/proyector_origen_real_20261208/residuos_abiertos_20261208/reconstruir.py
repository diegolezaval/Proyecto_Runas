import json,hashlib,re,sys,zipfile
from pathlib import Path
p=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
parts={}
for f in p.glob('*.zip'):
 j=re.search(r'_(\d{2})_de_08',f.name)
 if j:
  i=int(j[1]);assert i not in parts, f'Parte duplicada: {i:02}';parts[i]=f
assert set(parts)==set(range(1,9)), sorted(set(range(1,9))-set(parts))
with zipfile.ZipFile(parts[1]) as z:m=json.loads(z.read('MANIFIESTO.json'))
assert [x['orden'] for x in m['partes']]==list(range(1,9))
want='21526e2575a81e47a3674238e4e5ed551d6d6578588319efed6da2fbe67dd679'
sha=lambda b:hashlib.sha256(b).hexdigest()
final=out/'Runica_insumos_polos_tau600.zip'
with final.open('wb') as dst:
 for x in m['partes']:
  i=x['orden']
  with zipfile.ZipFile(parts[i]) as z:b=z.read(f'tau600_{i:02}.bin')
  assert len(b)==x['bytes'] and sha(b)==x['sha256'],f'Parte {i:02} dañada'
  dst.write(b)
with final.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==want==m['sha256']
assert final.stat().st_size==m['bytes']
with zipfile.ZipFile(final) as z:
 print(z.namelist()); print(z.read('HUELLAS.json').decode())
 for name in z.namelist():
  t=Path(name)
  assert not t.is_absolute() and '..' not in t.parts
  z.extract(name,out)
