"""Check next core rejection and frozen work target."""
import json
from pathlib import Path
import disenar_ventana
from orientar_siguiente import evaluate

HERE=Path(__file__).resolve().parent
v=json.loads((HERE/"resultado.json").read_text())
if "causal" in v["ensayos"]:
    r=evaluate(dict(v["ensayos"]["causal"],metric=v["ensayos"]["causal"]["metrica"]),v["controles"]["0.1"]["ultima"])
else:r={}
print(json.dumps(r,separators=(",",":"),allow_nan=False))
