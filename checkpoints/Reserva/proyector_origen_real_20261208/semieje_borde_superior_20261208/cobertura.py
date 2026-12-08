import json,sys
from pathlib import Path
from semieje import prev,all_modes
from cota_borde import uniform
m=all_modes()
p,h=prev.load_payload(Path(sys.argv[2]))
Path(sys.argv[3]).write_text(json.dumps(uniform(p,m),indent=2,sort_keys=True)+'\n')
