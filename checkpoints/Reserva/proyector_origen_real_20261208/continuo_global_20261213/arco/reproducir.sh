#!/usr/bin/env bash
set -euo pipefail
unset PYTHONOPTIMIZE PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
root=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "$1")
partes=$(realpath "$2")
out=$(realpath -m "$3")
(cd "$root" && sha256sum -c HUELLAS.sha256)
(cd "$repo" && sha256sum -c "$root/BASE.sha256")
mkdir "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
python3 -B "$base/residuos_abiertos_20261208/reconstruir.py" "$partes" "$tmp/raw"
python3 -B "$root/calcular.py" "$repo" "$tmp/raw" "$tmp"
cp "$tmp/MALLA.json" "$out/"
(cd "$tmp" && sha256sum c??.npy y?.npy) > "$out/NODOS.sha256"
python3 -B "$root/firmado.py" "$tmp" "$out" 900000
python3 -B "$root/firmado.py" "$tmp" "$out" 900128
python3 -B "$root/balance.py" "$repo" "$tmp" "$out"
python3 -B "$root/validar.py" "$repo" "$tmp/raw" "$tmp" "$out"
python3 -B "$root/continuo.py" "$tmp" "$out"
python3 -B "$root/pruebas.py" "$out"
(cd "$out" && sha256sum -c "$root/EVIDENCIA.sha256")
