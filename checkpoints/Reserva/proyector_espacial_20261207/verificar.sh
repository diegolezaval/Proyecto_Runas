#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$here"/{modos,generar,lector_proyectado,puntuar,inventario}.py "$tmp/"
cal="$here/../calibracion_ciega_lector_20261207"
[[ -d "$cal" ]] || cal="$here/../runica-calibracion"
cp "$cal"/{calibracion,coeficientes}.py "$tmp/"
for e in lector controles; do
 if [[ -f "$cal/$e.py" ]]; then cp "$cal/$e.py" "$tmp/"
 else
  if [[ $e == lector ]]; then folder=separacion_causal_nativa_20261206; else folder=puerto_direccional_r60_20261206; fi
  cp "$here/../$folder/$e.py" "$tmp/"
 fi
done
export PYTHONPATH="$tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
flock "$here/unico.lock" bash -c '
 cd "$1"
 python modos.py > MODOS.json
 python inventario.py > INVENTARIO.json
 python generar.py
 python lector_proyectado.py
 python puntuar.py > RESULTADO.json
' _ "$tmp"
for f in MODOS INVENTARIO FABRICACION RESULTADO; do cmp "$tmp/$f.json" "$here/$f.json"; done
