#!/bin/bash
# Optional single-factor comparison without post-window zeros, using the saved advanced result.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=auditoria_reloj
test -s "$d/control_finito.json"
for b in 0 1; do
 out="$d/original_ciclico_$b.json"
 if [ ! -s "$out" ]; then
  python lector_reloj.py datos original "$b" "$out.tmp" 384000 624000,0
  mv "$out.tmp" "$out"
 fi
done
python resumir_reloj.py "$d" CONTRASTE.json > "$d/RESULTADOS.json.tmp"
mv "$d/RESULTADOS.json.tmp" "$d/RESULTADOS.json"
