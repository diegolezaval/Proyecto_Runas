#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
arg=$(cd "${1:?Directorio con los ocho ZIP o con HUELLAS.json}" && pwd)
mode=${2:-repo}
origin=$(cd "$here/.." && pwd)
reserve=$(cd "$origin/.." && pwd)
prev="$origin/residuos_abiertos_20261208"
if [[ "$mode" == local ]]; then prev="$origin/runica-polos"; fi
w=$(mktemp -d)
trap 'rm -rf "$w"' EXIT
mkdir "$w/base"
cp "$here"/{borde.py,proyeccion.py,sturm.c,gap.py,control.py,cruces.py} "$w/"
cp "$prev"/{calcular.py,reconstruir.py,RESULTADO.json} "$w/base/"
if [[ "$mode" == local ]]; then
  cp "$prev/BLOQUES.json" "$w/base/BLOQUES.json"
  cp "$prev"/{par.py,modos.py,coeficientes.py,PAR_RECIBO.json,FUERZAS.json} "$w/base/"
else
  cp "$origin/cola_real/RESULTADO.json" "$w/base/BLOQUES.json"
  cp "$origin"/{par.py,PAR_RECIBO.json} "$w/base/"
  cp "$reserve/proyector_espacial_20261207/modos.py" "$w/base/"
  cp "$reserve/calibracion_ciega_lector_20261207/coeficientes.py" "$w/base/"
  cp "$origin/separacion_ligado_real/correccion_fuerza/FUERZAS.json" "$w/base/"
fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$w"
if [[ ! -f "$arg/HUELLAS.json" ]]; then
 python base/reconstruir.py "$arg" insumos >/dev/null
 arg="$w/insumos"
fi
python borde.py base "$arg" RESULTADO.json
python control.py base RESULTADO.json CONTROL.json base/BLOQUES.json
python cruces.py RESULTADO.json base/RESULTADO.json CRUCES.json
for a in RESULTADO.json CONTROL.json CRUCES.json; do cmp "$a" "$here/$a"; done
sha256sum RESULTADO.json CONTROL.json CRUCES.json
