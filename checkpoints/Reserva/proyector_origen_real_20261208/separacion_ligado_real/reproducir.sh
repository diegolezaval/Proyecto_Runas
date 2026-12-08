#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$here/.." && pwd)
reserve=$(cd "$base/.." && pwd)
pair=$(cd "${1:?Uso: reproducir.sh RUTA_PAR_DATOS RUTA_COLA_LIBRE [RUTA_CONTROLES]}" && pwd)
free=$(cd "${2:?Faltan continuaciones libres de aa9c504}" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/deps"
cp "$here"/{ligado.py,retomas.py,control.sh,fuerzas_m2.py,verificar_fuerza.py,quitar_columna.py} "$base"/{par.py,leer_par.py,fabricar.py} "$base/cola_real/cola_lectura.py" "$work/"
cp "$reserve/calibracion_ciega_lector_20261207"/{calibracion,coeficientes}.py "$work/deps/"
cp "$reserve/proyector_espacial_20261207"/{modos,lector_proyectado}.py "$work/deps/"
cp "$reserve/separacion_causal_nativa_20261206/lector.py" "$work/deps/"
cp "$reserve/puerto_direccional_r60_20261206/controles.py" "$work/deps/"
fixtures="$work/datos"
if [[ $# -gt 2 ]]; then fixtures=$(cd "$3" && pwd); fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH="$work:$work/deps" PYTHONDONTWRITEBYTECODE=1
export RUNICA_REPO="$(cd "$reserve/../.." && pwd)"
cd "$work"
python "$work/verificar_fuerza.py" "$RUNICA_REPO" "$base/crecer.c" > CONTROL_FUERZA.json
cmp CONTROL_FUERZA.json "$here/CONTROL_FUERZA.json"
if [[ $# -lt 3 ]]; then python "$work/fabricar.py"; fi
(cd "$free/.."; sha256sum -c "$base/cola_real/LIBRE_LIMPIA.sha256")
RUNICA_BASE="$work" RUNICA_DEPS="$work/deps" "$work/control.sh" "$fixtures" "$work/read"
python "$work/retomas.py" "$pair" "$free" "$work/read/CALIBRACION.json" "$work/read/RETOMAS.json"
cp "$work/read/RETOMAS.json" "$work/read/RETOMAS_RECALCULADAS.json"
python "$work/quitar_columna.py" "$work/read/RETOMAS.json"
(cd "$work/read"; sha256sum -c "$here/LIMPIA.sha256")
