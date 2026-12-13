#!/usr/bin/env bash
set -euo pipefail
unset PYTHONOPTIMIZE PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
repo=$(realpath "$1"); partes=$(realpath "$2"); out=$(realpath -m "$3"); adj=$(realpath "$4")
here=$(cd "$(dirname "$0")" && pwd)
mkdir "$out"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
bash "$adj/reproducir.sh" "$repo" "$partes" "$out/replica" >"$out/adjunto.log"
cp "$adj/"*.{c,py} "$tmp/"
cp "$here/"*.{c,py} "$tmp/"
B="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
python3 -B "$B/residuos_abiertos_20261208/reconstruir.py" "$partes" "$tmp/raw" >"$out/datos.log"
for script in prueba_bloques historia_rapida weyl_tabla gmp256 cadena; do
  python3 -B "$tmp/$script.py" "$repo" "$tmp/raw" "$out"
done
sed -e "s/archivo='bloques.c'/archivo='real128.c'/" -e s/BLOQUES_/REAL128_/g "$tmp/prueba_bloques.py" > "$tmp/prueba_real128.py"
python3 -B "$tmp/prueba_real128.py" "$repo" "$tmp/raw" "$out"
for script in enlace_fisico cuerda_local; do
  python3 -B "$tmp/$script.py" "$repo" "$out/replica" "$out"
done
python3 -B "$tmp/cruce_separable.py" "$out"
python3 -B "$tmp/auditoria.py" "$tmp/raw" "$out"
