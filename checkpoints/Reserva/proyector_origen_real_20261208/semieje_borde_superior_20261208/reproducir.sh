#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
arg=$(cd "${1:?Directorio con ocho ZIP o con HUELLAS.json}" && pwd)
mode=${2:-repo}
origin=$(cd "$here/.." && pwd)
reserve=$(cd "$origin/.." && pwd)
prev="$origin/residuos_abiertos_20261208"
if [[ "$mode" == local ]]; then prev="$origin/runica-polos"; fi
w=$(mktemp -d)
trap 'rm -rf "$w"' EXIT
mkdir "$w/base"
cp "$here"/{umbral.py,nativo.c,semieje.py,cota_borde.py,cobertura.py,control.py} "$w/"
cp "$prev"/{calcular.py,reconstruir.py} "$w/base/"
if [[ "$mode" == local ]]; then
  cp "$prev"/{par.py,modos.py,coeficientes.py,PAR_RECIBO.json,FUERZAS.json,BLOQUES.json} "$w/base/"
else
  cp "$origin"/{par.py,PAR_RECIBO.json} "$w/base/"
  cp "$origin/cola_real/RESULTADO.json" "$w/base/BLOQUES.json"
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
python semieje.py base "$arg" RESULTADO.json >&2
python cobertura.py base "$arg" COBERTURA.json
python control.py base base/BLOQUES.json CONTROL.json
for a in RESULTADO.json COBERTURA.json CONTROL.json; do cmp "$a" "$here/$a"; done
sha256sum RESULTADO.json COBERTURA.json CONTROL.json
