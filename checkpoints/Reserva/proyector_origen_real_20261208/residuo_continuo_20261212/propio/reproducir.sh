#!/usr/bin/env bash
set -euo pipefail
unset PYTHONOPTIMIZE PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
repo=$(realpath "$1")
zip_partes=$(realpath "$2")
out=$(realpath -m "$3")
nuevo=$(realpath "$4")
scripts=$(cd "$(dirname "$0")" && pwd)
B="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
P="$B/cola_pareada_20261212/propio"
mkdir "$out"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
{ time bash "$nuevo/reproducir.sh" "$repo" "$zip_partes" "$out/adjunto"; } 2>"$out/adjunto.tiempo"
python -B "$B/residuos_abiertos_20261208/reconstruir.py" "$zip_partes" "$tmp/raw"
{ time for n in 2097152 4194304; do
 J=64000; if [[ $n == 4194304 ]]; then J=80000; fi
 for f in chi Phi; do
  for s in original adelantada; do
   python -B "$P/diagnostico.py" "$repo" "$tmp/raw" "$tmp/${s}_${f}_${n}.npz" "$s" "$f" "$n" "$J"
  done
 done
done; } 2>"$out/nodos.tiempo"
{ time for n in 2097152 4194304; do
 for a in 0 600000; do
  python -B "$scripts/cuadricula.py" "$tmp" "$out/spectral_${n}_${a}.json" "$n" 2 "$a"
 done
 python -B "$scripts/cardinal.py" "$tmp" "$out/cardinal_$n.json" "$n" 100000
done; } 2>"$out/pares.tiempo"
PYTHONPATH="$nuevo" python -B "$scripts/auditar.py" "$out/AUDITORIA.json"
PYTHONPATH="$nuevo" python -B "$scripts/masa_anillo.py" "$repo" "$out/adjunto" "$tmp/raw"
mv "$out/adjunto/ANILLO_MASA_1_MENOS_W2.json" "$out/"
python -B "$scripts/carta.py" "$out/CARTA.json"
