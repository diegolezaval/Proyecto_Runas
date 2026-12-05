"""Verify the clean postprocessing result and produce the publication receipt."""
from pathlib import Path
import hashlib, json, subprocess, sys
a,b,raw,sources,repo=map(Path,sys.argv[1:6])
public_pre=sys.argv[6]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
mirrors={}
assert sorted(x.name for x in a.iterdir())==sorted(x.name for x in b.iterdir())
for p in sorted(a.iterdir()):
    hh=sha(p);assert hh==sha(b/p.name);mirrors[p.name]=hh
truth=json.loads((b/'RESULTADO.json').read_text())
assert sha(raw/'COVECTORES.npz')==truth['sha_covectores']
r=dict(prerregistro=public_pre,base_git_insumos=subprocess.check_output(['git','-C',repo,'rev-parse','HEAD'],text=True).strip(),
    copia_limpia_segundos=float(sys.argv[7]),cotejo_byte_a_byte=mirrors,
    insumo_local=truth['sha_covectores'],adquisicion=json.loads((raw/'COSTE.json').read_text()),
    fuentes={k:sha(sources/k) for k in ('adjunto_pulso.c','computar.py','analizar.py','recibo.py')},
    alcance='Postprocesado desde copia limpia, sin repetir integración; la adquisición original verificó cada bloque y sus checkpoints.')
print(json.dumps(r,indent=2,sort_keys=True,allow_nan=False))
