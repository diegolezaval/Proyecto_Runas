#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="$PWD:$PWD/causal_nativo"
test "$(jq -r .pasa causal_nativo/CONTROL.json)" = true
for n in original adelantada; do
 for p in 0 1; do
   f=causal_nativo/${n}_$p.json
   if [ ! -s "$f" ]; then
    python -u causal_nativo/fisicas.py datos "$n" "$p" "$f.tmp"
    mv "$f.tmp" "$f"
   fi
 done
done
