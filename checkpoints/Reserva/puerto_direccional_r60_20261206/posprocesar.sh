#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
test -s datos/original_completo.json && test -s datos/adelantada_completo.json
mkdir -p lecturas
for nombre in original adelantada; do
 for rama in 0 1; do
  if [ ! -s "lecturas/${nombre}_$rama.json" ]; then
   python -u leer.py datos "$nombre" "$rama" "lecturas/${nombre}_$rama.tmp"
   mv "lecturas/${nombre}_$rama.tmp" "lecturas/${nombre}_$rama.json"
  fi
 done
done
python contrastar.py lecturas > CONTRASTE.json
