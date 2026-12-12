#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "${1:?copia de db593dbc}")
partes=$(realpath "${2:?ocho partes}")
salida=$(realpath -m "${3:?salida nueva}")
unset PYTHONOPTIMIZE PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir "$salida"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
a="$p/paquete/Reserva_cola_pareada_db593dbc"
(cd "$a" && sha256sum -c HUELLAS.sha256)
bash "$a/reproducir.sh" "$repo" "$partes" "$salida/adjunto"
B="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
python -B "$B/residuos_abiertos_20261208/reconstruir.py" "$partes" "$tmp/raw"
python -B "$p/propio/rampa.py" "$repo" "$salida/adjunto"
python -B "$p/propio/rampa_refinada.py" "$repo" "$salida/adjunto"
python -B "$p/propio/actualizar_auditoria.py" "$salida/adjunto" "$salida/DECISION.json"
mv "$salida/adjunto/ANILLO_REFINADO.json" "$salida/"
python -B "$p/propio/auditoria.py" "$salida/adjunto" "$salida/AUDITORIA_PARES.json"
python -B "$p/propio/masa_extremo.py" "$repo" "$salida/adjunto" "$tmp/raw"
python -B "$p/propio/masa_refinada.py" "$repo" "$salida/adjunto" "$tmp/raw"
mv "$salida/adjunto/"{ANILLO,MASA_EXTREMO,MASA_REFINADA}.json "$salida/"
for N in 2097152 4194304; do
 J=64000; if [ "$N" = 4194304 ]; then J=80000; fi
 for f in chi Phi; do
  for s in original adelantada; do
   python -B "$p/propio/diagnostico.py" "$repo" "$tmp/raw" "$tmp/${s}_${f}_${N}.npz" "$s" "$f" "$N" "$J"
  done
 done
 python -B "$p/propio/pares_fisicos.py" "$tmp" "$salida/PARES_FISICOS_$N.json" "$N"
 python -B "$p/propio/diagonal.py" "$tmp" "$salida/DIAGONAL_$N.json" "$N"
done
(cd "$salida" && sha256sum -c "$p/EVIDENCIA.sha256")
