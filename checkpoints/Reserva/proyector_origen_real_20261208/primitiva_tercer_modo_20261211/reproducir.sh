#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "${1:-$here/../../../..}" && pwd)
o="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -B "$here/propio.py" "$repo" > "$w/PROPIO.json"
cmp "$here/PROPIO.json" "$w/PROPIO.json"
if [[ ${2:-} != "" ]]; then
 parts=$(cd "$2" && pwd)
 python -B "$o/residuos_abiertos_20261208/reconstruir.py" "$parts" "$w/raw" > "$w/archivo.log"
 python -B "$here/cruce.py" "$repo" "$w/raw" > "$w/CRUCE_FISICO.json"
 cmp "$here/CRUCE_FISICO.json" "$w/CRUCE_FISICO.json"
 (cd "$w" && sha256sum CRUCE_FISICO.json)
fi
(cd "$w" && sha256sum PROPIO.json)
