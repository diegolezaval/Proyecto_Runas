#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
res=$(cd "${1:-$here/par_datos}" && pwd)
historico=$(realpath "${2:-$here/R1024_HISTORICO.json}")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/deps"
cp "$here/leer_par.py" "$work/"
if [[ -d "$here/deps" ]]; then
 cp "$here"/deps/*.py "$work/deps/"
else
 base="$here/.."
 cp "$base/calibracion_ciega_lector_20261207"/{calibracion,coeficientes}.py "$work/deps/"
 cp "$base/proyector_espacial_20261207"/{modos,lector_proyectado}.py "$work/deps/"
 cp "$base/separacion_causal_nativa_20261206/lector.py" "$work/deps/"
 cp "$base/puerto_direccional_r60_20261206/controles.py" "$work/deps/"
fi
export PYTHONPATH="$work/deps" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python "$work/leer_par.py" "$res" --historico "$historico"
