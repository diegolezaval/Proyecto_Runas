"""Anula sólo la columna de fuerza sin volver a interpretar campos conservados."""
import json
from pathlib import Path
import sys
p = Path(sys.argv[1])
d = json.loads(p.read_text())
for b in ('original','adelantada'):
    for r in d[b]['retomas'].values():
        del r['proyeccion_F_en_retoma_no_en_intervalo']
p.write_text(json.dumps(d,indent=2,sort_keys=True,allow_nan=False)+'\n')
