#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
parts=$(cd "${1:?directorio con las ocho partes}" && pwd)
repo=$(cd "${2:-$here/../../../..}" && pwd)
base="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
python -B "$base/residuos_abiertos_20261208/reconstruir.py" "$parts" "$work/raw" > "$work/archivo.log"
python -B "$here/auditar.py" "$repo" "$work/raw" > "$work/RESULTADO.json"
cmp "$here/RESULTADO.json" "$work/RESULTADO.json"
if [[ ${3:-base} == alternativo ]]; then
  python -B "$here/auditar.py" "$repo" "$work/raw" 320000 16 > "$work/ALTERNATIVO.json"
  cmp "$here/ALTERNATIVO.json" "$work/ALTERNATIVO.json"
  (cd "$work" && sha256sum ALTERNATIVO.json)
fi
cd "$work"
sha256sum RESULTADO.json
