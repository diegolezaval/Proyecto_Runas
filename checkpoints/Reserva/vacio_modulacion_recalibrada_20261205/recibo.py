"""Receipt of read-only reproduction after the single M2 acquisition."""
from pathlib import Path
import sys,hashlib,json,subprocess
a,b,raw,source=map(Path,sys.argv[1:5])
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
seen={}
assert sorted(p.name for p in a.iterdir())==sorted(p.name for p in b.iterdir())
for p in sorted(a.iterdir()):
    h=sha(p);assert sha(b/p.name)==h,(p,h)
    seen[p.name]=h
rep=json.loads((raw/'ADQUISICION.json').read_text())
d=json.loads((a/'RESULTADO.json').read_text())
assert rep['h']==.025 and rep['dt']==.001 and rep['R']==576 and rep['pasos']==800000
assert set(rep['ramas'])=={'original','recalibrado'}
for file,h in rep['huellas_fuente'].items():
    if file!='radial.c':assert sha(source/file)==h
print(json.dumps(dict(acquisition=rep,reproducido=seen,copia_limpia_segundos=float(sys.argv[5]),
   revision_fuentes_limpia=subprocess.check_output(['git','-C',source,'rev-parse','HEAD'],text=True).strip(),
   tolerancia=d['tolerancia'],huella_adquisicion=sha(raw/'ADQUISICION.json'),
   alcance='Solo relectura reproducida; no hubo tercera evolución.'),sort_keys=True,indent=2))
