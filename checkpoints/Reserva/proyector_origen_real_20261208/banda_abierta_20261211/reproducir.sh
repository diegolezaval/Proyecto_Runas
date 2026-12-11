#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "${1:?copia del repositorio}" && pwd)
parts=$(cd "${2:?directorio de las ocho partes}" && pwd)
adj=$(realpath "${3:?adjunto de salida abierta}")
keep=${4:-}
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
o="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
export PYTHONPATH="$o/batido_2_3_20261211"
# Verify the unopened attachment and the pinned sources before reusing the boxes.
python -B - "$here" "$adj" "$repo" "$out" <<'PY'
import sys,hashlib,json,zipfile
from pathlib import Path
h,z,r,w=map(Path,sys.argv[1:])
sys.path.insert(0,str(h))
from comprobar import load_attachment
load_attachment(z)
for f,sha in json.loads((h/"BASE.json").read_text()).items():
 assert hashlib.sha256((r/f).read_bytes()).hexdigest()==sha,f
with zipfile.ZipFile(z) as f:(w/'WEYL.json').write_bytes(f.read('WEYL.json'))
PY
python -B "$o/residuos_abiertos_20261208/reconstruir.py" "$parts" "$out/raw" > "$out/adquisicion.log"
python -B "$here/acotar.py" "$repo" "$out/raw" "$out/WEYL.json" "$out/RECINTOS.json"
python -B "$here/momento.py" "$out/RECINTOS.json" > "$out/MOMENTO.json"
python -B "$here/resumir.py" "$out/RECINTOS.json" "$out"
python -B "$here/comprobar.py" "$adj" "$repo" "$out" "$out/RECINTOS.json" > "$out/CONTROLES.json"
for a in RECINTOS.tsv.gz EXTREMOS.json MOMENTO.json CONTROLES.json; do
 if [[ -f "$here/$a" ]]; then cmp "$here/$a" "$out/$a"; fi
done
(cd "$out" && sha256sum RECINTOS.json RECINTOS.tsv.gz EXTREMOS.json MOMENTO.json CONTROLES.json)
if [[ -n "$keep" ]]; then
 mkdir -p "$keep"
 cp "$out"/{RECINTOS.json,RECINTOS.tsv.gz,EXTREMOS.json,MOMENTO.json,CONTROLES.json} "$keep"
fi
