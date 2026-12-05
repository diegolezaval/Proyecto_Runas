#!/bin/bash
set -euo pipefail
root="$(realpath "$1")"
dir="$(cd "$(dirname "$0")" && pwd)"
data="$(realpath -m "$2")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
exec 9>"$dir/serie.lock"
flock -w 1080 9
for i in 0 1 2 3; do
  for sign in p m; do
    test -s "$data/d$i$sign/RECIBO.json"
  done
done
python "$dir/analizar.py" "$root" "$data" "$data"
if python - "$data/SELECCION.json" <<'PY'
import json,sys
sys.exit(0 if json.load(open(sys.argv[1]))['candidato'] is not None else 1)
PY
then
  python "$dir/medir.py" "$root" "$data" finita
  python "$dir/analizar.py" "$root" "$data" "$data"
  if python - "$data/RESULTADO.json" <<'PY'
import json,sys
sys.exit(0 if json.load(open(sys.argv[1]))['activa_control_paso'] else 1)
PY
  then
    python "$dir/medir.py" "$root" "$data" paso
    python "$dir/analizar.py" "$root" "$data" "$data"
  fi
fi
