import json,sys
from pathlib import Path
j=json.load(open(sys.argv[1]))
wanted=("600_700","700_800","800_899.999")
assert {"original","adelantada"}.issubset(j)
a={}
for n in ("original","adelantada"):
 out={}
 for k in wanted:
  re=j[n]["bloques"][k]
  z=re["cierre_EQM"]
  assert len(z)==3 and max(map(abs,z))<1e-24,(n,k,z)
  out[k]=z
 a[n]=out
Path(sys.argv[2]).write_text(json.dumps({"bloques_ajenos_a_constantes":a,"solo_cierre_finito_archivado":True},indent=2,sort_keys=True)+"\n")
