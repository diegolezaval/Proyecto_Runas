#!/usr/bin/env bash
set -euo pipefail
unset PYTHONOPTIMIZE PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
root=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "$1")
out=$(realpath "$2")
tmp=$(realpath "$3")
python3 -B "$root/propio/balance.py" "$repo" "$out"
python3 -B "$root/propio/masa.py" "$repo" "$out/MASA.json"
python3 -B "$root/propio/control_masa.py" "$repo" "$tmp" "$out"
python3 -B "$root/propio/extremos.py" "$tmp/g1" "$out" 1
python3 -B "$root/propio/extremos.py" "$tmp/g2" "$out" 2
