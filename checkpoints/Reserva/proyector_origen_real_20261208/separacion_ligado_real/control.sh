#!/bin/bash
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd)
raw=$(cd "$1" && pwd)
out="$2"
mkdir -p "$out"
export PYTHONPATH="${RUNICA_BASE:-$D/..}:${RUNICA_DEPS:-$D/../deps}"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python "$D/ligado.py" preparar "$raw" "$out"
for n in nulo positivo; do
 python "$D/ligado.py" leer "$out/visible_$n.npz" "$out/leido_$n.npz"
done
python "$D/ligado.py" puntuar "$raw" "$out"
