#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
arg=$(cd "${1:?Directorio con los ocho adjuntos o con HUELLAS.json}" && pwd)
mode=${2:-repo}
origin=$(cd "$here/.." && pwd)
reserve=$(cd "$origin/.." && pwd)
w=$(mktemp -d)
trap 'rm -rf "$w"' EXIT
cp "$here"/{calcular.py,intervalo.c,flujo.py,reconstruir.py} "$w/"
if [[ "$mode" == local ]]; then
  cp "$here"/{par.py,modos.py,coeficientes.py,PAR_RECIBO.json,FUERZAS.json} "$w/"
else
  cp "$origin"/{par.py,PAR_RECIBO.json} "$w/"
  cp "$reserve/proyector_espacial_20261207/modos.py" "$w/"
  cp "$reserve/calibracion_ciega_lector_20261207/coeficientes.py" "$w/"
  cp "$origin/separacion_ligado_real/correccion_fuerza/FUERZAS.json" "$w/"
fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$w"
if [[ ! -f "$arg/HUELLAS.json" ]]; then
 python reconstruir.py "$arg" insumos > /dev/null
 arg="$w/insumos"
fi
python calcular.py "$arg" 480000 RESULTADO.json
python flujo.py RESULTADO.json FLUJOS.json
cmp RESULTADO.json "$here/RESULTADO.json"
cmp FLUJOS.json "$here/FLUJOS.json"
sha256sum RESULTADO.json FLUJOS.json
