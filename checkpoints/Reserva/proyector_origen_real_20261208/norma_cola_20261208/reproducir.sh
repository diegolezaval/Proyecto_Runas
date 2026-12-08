#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
origin=$(cd "$here/.." && pwd)
reserve=$(cd "$origin/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$here"/{norma.py,signos.py,RESULTADO.json} "$tmp/"
cp "$reserve/calibracion_ciega_lector_20261207/coeficientes.py" "$tmp/"
cp "$origin"/{PAR_RESULTADO.json,PAR_RECIBO.json} "$tmp/"
cp "$origin/cola_real/RESULTADO.json" "$tmp/RESULTADO_COLA.json"
cp "$origin/separacion_ligado_real/correccion_fuerza/FUERZAS.json" "$tmp/"
cd "$tmp"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python norma.py . > LIMPIA.json
cmp LIMPIA.json RESULTADO.json
sha256sum RESULTADO.json
