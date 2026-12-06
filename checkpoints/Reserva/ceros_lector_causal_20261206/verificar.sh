#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
d=$(realpath "${1:-$here/../causal_nativo/vacio_r1024}")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$here"/{polos,comparar_flujo,fuente_modal}.py "$tmp/"
export PYTHONPATH="$here/../resto_900:$here/../causal_nativo:$here/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
flock "$here/../unico.lock" bash -c '
    python "$1/polos.py" "$2" > "$1/POLOS.json"
    python "$1/comparar_flujo.py" "$2" "$1/POLOS.json" > "$1/FLUJO.json"
    python "$1/fuente_modal.py" "$2" "$1/POLOS.json" > "$1/FUERZA.json"
' _ "$tmp" "$d"
for n in POLOS FLUJO FUERZA; do cmp "$tmp/$n.json" "$here/$n.json"; done
