#!/bin/bash
set -euo pipefail
base=causal_nativo
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="$PWD:$PWD/$base"
test "$(jq -r '.ramas | all(.acepta_prefijo_causal)' "$base/PREFIJO.json")" = true
for n in original adelantada; do
 if [ ! -s "$base/vacio_r1024/${n}_completo.json" ]; then
  python -u "$base/extender_vacio.py" origen "$base/vacio_r1024" "$n" 1024 900
 fi
done
