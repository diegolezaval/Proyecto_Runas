#!/usr/bin/env bash
set -euo pipefail
unset PYTHONOPTIMIZE PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
root=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "$1")
partes=$(realpath "$2")
out=$(realpath -m "$3")
tmp=$(realpath -m "$4")
(cd "$repo" && sha256sum -c "$root/BASE.sha256")
mkdir "$out"
mkdir -p "$tmp"
base="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
python3 -B "$base/residuos_abiertos_20261208/reconstruir.py" "$partes" "$tmp/raw"
python3 -B "$root/propio/test_arbol.py" "$out/ARBOL.json"
calcular_malla() {
    local i="$1" grado="$2" paso="$3" j="$4" p="$5" k="$6" l="$7" r="$8" eta="$9"
    local dir="$tmp/g$i"
    python3 -B "$root/propio/radial.py" "$repo" "$tmp/raw" "$dir" "$grado" "$paso" "$j" "$p" "$k"
    cp "$dir/RADIAL.json" "$out/RADIAL_$i.json"
    python3 -B "$root/propio/caras.py" "$repo" "$tmp/raw" "$dir" "$l"
    python3 -B "$root/propio/integral.py" "$dir" "$out/LIBRE_$i.json" "$r" "$eta" 1 1
    python3 -B "$root/propio/fuerza.py" "$repo" "$tmp/raw" "$dir"
    cp "$dir/FUERZA_FRONTERA.json" "$out/FUERZA_$i.json"
    python3 -B "$root/propio/aportes.py" "$dir" "$out/FRONTERA_$i.json" "$r" "$eta" "$out/LIBRE_$i.json"
}
calcular_malla 1 48 .00056 64000 1e-19 1e-8 22 30 .27
calcular_malla 2 64 .00048 78000 1e-21 3e-9 23 36 .25
