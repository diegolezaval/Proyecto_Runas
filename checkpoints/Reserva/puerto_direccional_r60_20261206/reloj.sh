#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
dir=auditoria_reloj
run() {
 local name=$1 b=$2 pre=$3; shift 3
 local out="$dir/${name}_${pre}_${b}.json"
 if [ ! -s "$out" ]; then
  python lector_reloj.py datos "$name" "$b" "$out.tmp" "$pre" "$@"
  mv "$out.tmp" "$out"
 fi
}
for b in 0 1; do
 run original "$b" 0 256000,0 640000,0
 run original "$b" 384000 640000,0 640000,1 672000,0
 run adelantada "$b" 0 640000,0 640000,1 672000,0
done
