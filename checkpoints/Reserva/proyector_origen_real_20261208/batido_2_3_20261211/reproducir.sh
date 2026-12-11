#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "${1:-$here/../../../..}" && pwd)
parts=$(cd "${2:?directorio con las ocho partes}" && pwd)
o="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -B "$o/residuos_abiertos_20261208/reconstruir.py" "$parts" "$w/raw" > "$w/archivo.log"
python -B "$here/batido.py" "$repo" "$w/raw" > "$w/BATIDO.json"
cmp "$w/BATIDO.json" "$here/BATIDO.json"
python -B "$here/batido.py" "$repo" "$w/raw" alternativo > "$w/ALTERNATIVO.json"
cmp "$w/ALTERNATIVO.json" "$here/ALTERNATIVO.json"
python -B "$here/banda.py" "$repo" "$w/raw" > "$w/BANDA.json"
cmp "$w/BANDA.json" "$here/BANDA.json"
(cd "$w" && sha256sum BATIDO.json ALTERNATIVO.json BANDA.json)
