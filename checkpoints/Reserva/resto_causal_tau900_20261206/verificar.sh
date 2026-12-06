#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
d=$(realpath "${1:-$here/../causal_nativo/vacio_r1024}")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$here"/{cotejar,umbrales}.py "$tmp/"
cp --reflink=auto "$here"/{original,adelantada}_libre.npy "$tmp/"
export PYTHONPATH="$here/..:$here/../causal_nativo"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
flock "$here/../unico.lock" bash -c '
    python "$1/umbrales.py" "$2" > "$1/UMBRALES.json"
    python "$1/cotejar.py" "$2" "$1"
' _ "$tmp" "$d"
cmp "$tmp/UMBRALES.json" "$here/UMBRALES.json"
cmp "$tmp/CONTRASTE.json" "$here/CONTRASTE.json"
