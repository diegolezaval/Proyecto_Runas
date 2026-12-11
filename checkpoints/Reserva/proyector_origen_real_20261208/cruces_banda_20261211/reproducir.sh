#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "${1:?pasar copia del repositorio}" && pwd)
p="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
export PYTHONPATH="$p/banda_abierta_20261211:$p/batido_2_3_20261211"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
python -B - "$repo" "$here/BASE.json" <<'PY'
import hashlib,json,sys
from pathlib import Path
p,b=map(Path,sys.argv[1:])
for rel,want in json.loads(b.read_text()).items():
    assert hashlib.sha256((p/rel).read_bytes()).hexdigest()==want,rel
PY
python -B "$here/auditar.py" "$repo" "$p/banda_abierta_20261211/RECINTOS.tsv.gz" >"$w/RESULTADO.json"
if [ -f "$here/RESULTADO.json" ]; then cmp "$w/RESULTADO.json" "$here/RESULTADO.json"; fi
if [ -n "${2:-}" ]; then cp "$w/RESULTADO.json" "$2"; fi
(cd "$w" && sha256sum RESULTADO.json)
