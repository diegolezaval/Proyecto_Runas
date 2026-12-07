#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/datos"
cp "$here"/{calibracion,ciego,coeficientes,aislar}.py "$tmp/"
for e in lector controles; do
 if [[ -f "$here/$e.py" ]]; then cp "$here/$e.py" "$tmp/"; else
  if [[ $e == lector ]]; then sub=separacion_causal_nativa_20261206; else sub=puerto_direccional_r60_20261206; fi
  cp "$here/../$sub/$e.py" "$tmp/"
 fi
done
export PYTHONPATH="$tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
flock "$here/unico_calibracion.lock" bash -c '
 cd "$1/datos"
 python ../calibracion.py > "$1/PUROS.json"
 python ../ciego.py forjar 
 python ../ciego.py medir > "$1/CIEGO.json"
 cd "$1"; python aislar.py > AISLAR.json
' _ "$tmp"
cmp "$tmp/PUROS.json" "$here/PUROS.json"
cmp "$tmp/CIEGO.json" "$here/CIEGO.json"

cmp "$tmp/AISLAR.json" "$here/AISLAR.json"
