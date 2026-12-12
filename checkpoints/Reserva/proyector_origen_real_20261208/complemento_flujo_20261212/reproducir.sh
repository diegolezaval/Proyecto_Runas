#!/usr/bin/env bash
set -euo pipefail
d=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "${1:?Copia de 8a123e1c}")
partes=$(realpath "${2:?Carpeta de las ocho partes}")
out=$(realpath -m "${3:?Salida nueva}")
unset PYTHONPATH PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir "$out"
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
(cd "$d/adjunto" && sha256sum -c HUELLAS.sha256)
bash "$d/adjunto/reproducir.sh" "$repo" "$partes" "$out/adjunto"
python -B "$d/barrera.py" "$out/adjunto" "$out/barrera.json"
PYTHONPATH="$d/adjunto" python -B "$d/umbral.py" "$out/adjunto" "$out/umbral.json"
python -B "$d/criterio.py" "$out/adjunto" "$out/criterio.json"
python -B "$d/chequeo.py" "$repo" "$out/chequeo.json"
python -B "$d/fracciones.py" "$out/fracciones.json"
python -B "$repo/checkpoints/Reserva/proyector_origen_real_20261208/residuos_abiertos_20261208/reconstruir.py" "$partes" "$w/raw" >/dev/null
python -B "$d/diagnostico.py" "$repo" "$w/raw" "$out/phi_a_1.json" adelantada Phi 2097152 64000
python -B "$d/diagnostico.py" "$repo" "$w/raw" "$out/phi_a_2.json" adelantada Phi 4194304 80000
python -B "$d/diagnostico.py" "$repo" "$w/raw" "$out/phi_a_3.json" adelantada Phi 8388608 100000
python -B "$d/resumen.py" "$out" "$out/resumen.json"
(cd "$out" && sha256sum -c "$d/EVIDENCIA.sha256")
