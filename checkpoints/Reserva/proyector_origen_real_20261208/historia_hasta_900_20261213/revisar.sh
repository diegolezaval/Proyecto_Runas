#!/usr/bin/env bash
# Sólo insumos derivados. No requiere los estados M2 ni recompilar C.
set -euo pipefail
unset PYTHONOPTIMIZE PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
T=$(cd "$(dirname "$0")" && pwd)
R=$(realpath "$1")
python3 -B "$T/propio/verificar.py" "$R"
E=$(mktemp -d)
trap 'rm -rf -- "$E"' EXIT
cp "$T"/evidencia/{ESTATICO,PREFIJO,CUENTA_1,CUENTA_2,TRANSPUESTA,SENSIBILIDAD,VENTANA}.json "$E/"
for name in salto900 umbral primitiva polo balance; do
    python3 -B "$T/propio/$name.py" "$R" "$E"
done
for entry in SALTO UMBRAL PRIMITIVA POLO BALANCE; do
    cmp "$T/evidencia/$entry.json" "$E/$entry.json"
    printf '%s idéntico\n' "$entry"
done
