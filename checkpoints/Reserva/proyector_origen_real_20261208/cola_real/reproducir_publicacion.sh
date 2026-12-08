#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
raw=$(cd "$1" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
base=$(cd "$here/.." && pwd)
space=$(cd "$base/.." && pwd)
mkdir "$work/deps"
cp "$here"/{cola_libre,cola_lectura}.py "$base"/{par,leer_par}.py "$base/crecer.c" "$work/"
if [[ -d "$base/deps" ]]; then
 cp "$base"/deps/*.py "$work/deps/"
else
 cp "$space/calibracion_ciega_lector_20261207"/{calibracion,coeficientes}.py "$work/deps/"
 cp "$space/proyector_espacial_20261207"/{modos,lector_proyectado}.py "$work/deps/"
 cp "$space/separacion_causal_nativa_20261206/lector.py" "$work/deps/"
 cp "$space/puerto_direccional_r60_20261206/controles.py" "$work/deps/"
fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH="$work:$work/deps" PYTHONDONTWRITEBYTECODE=1
cd "$work"
python cola_libre.py "$raw" calculo crecer.c
sha256sum -c "$here/LIBRE_LIMPIA.sha256"
python cola_lectura.py "$raw" calculo > RESULTADO.json
sha256sum -c "$here/RELECTURA.sha256"
