#!/usr/bin/env bash
set -euo pipefail
unset PYTHONOPTIMIZE PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
repo=$(realpath "$1"); partes=$(realpath "$2"); replica=$(realpath "$3"); out=$(realpath -m "$4"); adj=$(realpath "$5"); anterior=$(realpath "$6")
here=$(cd "$(dirname "$0")" && pwd)
mkdir "$out"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
(cd "$repo"; sha256sum -c "$adj/BASE.sha256") >"$out/base.log"
(cd "$replica"; echo '181408a5459a7316285308280842b1460b1b50d19e85b9e7228955310d6a2499  NODOS_masa_64000_64.json' | sha256sum -c)
cp "$adj/"*.{c,py} "$tmp/"
cp "$anterior/"*.{c,py} "$tmp/"
cp "$here/"{paneles,anchos,productos}.py "$tmp/"
B="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
python3 -B "$B/residuos_abiertos_20261208/reconstruir.py" "$partes" "$tmp/raw" >"$out/datos.log"
for script in paneles anchos; do
  python3 -B "$tmp/$script.py" "$repo" "$tmp/raw" "$out" >"$out/$script.log"
done
python3 -B "$tmp/productos.py" "$replica" "$out"
python3 -B "$tmp/productos.py" "$replica" "$out" ancho
