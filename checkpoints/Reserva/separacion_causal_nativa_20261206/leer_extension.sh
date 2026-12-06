#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="$PWD:$PWD/causal_nativo"
d=causal_nativo/vacio_r1024
for n in original adelantada; do
 test -s "$d/${n}_completo.json"
 f="$d/${n}_lectura.json"
 if [ ! -s "$f" ]; then
  python causal_nativo/leer_extension.py "$d" "$n" datos "$f.tmp"
  mv "$f.tmp" "$f"
 fi
done
