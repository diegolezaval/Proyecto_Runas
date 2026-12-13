#!/usr/bin/env bash
# Una ejecución en serie. No usar este modo si sólo se desea comprobar los JSON publicados.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE PYTHONPATH
T=$(cd "$(dirname "$0")" && pwd)
R=$(realpath "$1")
PARTES=$(realpath "$2")
E=$(realpath -m "$3")
B="$R/checkpoints/Reserva/proyector_origen_real_20261208"
C="$B/continuo_global_20261213"
(cd "$T" && sha256sum -c HUELLAS.sha256)
(cd "$R" && sha256sum -c "$T/BASE.sha256")
mkdir "$E"
W=$(mktemp -d)
trap 'rm -rf -- "$W"' EXIT
python3 -B "$B/residuos_abiertos_20261208/reconstruir.py" "$PARTES" "$W/raw" >"$W/reconstruccion.log"
python3 -B "$T/propio/retomar.py" "$R" "$W/raw" "$W/hist" "$E/REPLICA.json"
python3 -B "$T/propio/prefijo.py" "$R" "$W/raw" "$W/hist" "$E/PREFIJO.json"
python3 -B "$T/propio/fijo.py" "$R" "$W/raw" "$W/hist" "$E/ESTATICO.json"
python3 -B "$T/propio/salto900.py" "$R" "$E"
python3 -B "$T/propio/umbral.py" "$R" "$E"
python3 -B "$T/propio/primitiva.py" "$R" "$E"
python3 -B "$T/propio/polo.py" "$R" "$E"
hacer_malla(){
    local i=$1 m="$W/m$1" j="$W/j$1"
    python3 -B "$C/propio/radial.py" "$R" "$W/raw" "$m" "$2" "$3" "$4" "$5" "$6"
    cmp "$m/RADIAL.json" "$C/evidencia/RADIAL_$i.json"
    python3 -B "$C/propio/caras.py" "$R" "$W/raw" "$m" "$7"
    if [ "$i" = 1 ]; then
        python3 -B "$C/propio/integral.py" "$m" "$W/libre1.json" 30 .27 1 1
        cmp "$W/libre1.json" "$C/evidencia/LIBRE_1.json"
        python3 -B "$T/propio/cuenta.py" "$R" "$m" "$m" - "$E/LIBRE_1.json" 1 1 1 1
    fi
    python3 -B "$T/propio/historia.py" "$R" "$W/raw" "$W/hist" "$m" "$j" "$8" "$9"
    python3 -B "$T/propio/cuenta.py" "$R" "$m" "$m" "$j" "$E/CUENTA_$i.json" "$i" 1 1 1
}
hacer_malla 1 48 .00056 64000 1e-19 1e-8 22 78000 23
hacer_malla 2 64 .00048 78000 1e-21 3e-9 23 82000 24
python3 -B "$T/propio/contraste.py" "$R" "$W" "$E"
python3 -B "$T/propio/transponer.py" "$R" "$W" "$E"
python3 -B "$T/propio/ventana.py" "$R" "$W/hist" "$W/m2" "$W/j2" "$W/v2" "$E/VENTANA.json"
python3 -B "$T/propio/cuenta.py" "$R" "$W/m2" "$W/j2" "$W/v2" "$E/SENSIBILIDAD.json" 2 1 0 0
python3 -B "$T/propio/cortes.py" "$R" "$W/raw" "$W/hist" "$E"
python3 -B "$T/propio/balance.py" "$R" "$E"
(cd "$E" && sha256sum -c "$T/EVIDENCIA.sha256")
