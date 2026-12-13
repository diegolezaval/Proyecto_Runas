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
bash "$root/arco/reproducir.sh" "$repo" "$partes" "$out/arco"
bash "$root/mallas.sh" "$repo" "$partes" "$out/global" "$tmp"
bash "$root/controles.sh" "$repo" "$out/global" "$tmp"
(cd "$out/global" && sha256sum -c "$root/EVIDENCIA.sha256")
