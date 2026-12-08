#!/bin/bash
set -euo pipefail
d=$(cd "$(dirname "$0")" && pwd)
arg=$(cd "${1:?Directorio con ocho ZIP o con HUELLAS.json}" && pwd)
mode=${2:-repo}
origin=$(cd "$d/.." && pwd); reserve=$(cd "$origin/.." && pwd)
base="$origin/residuos_abiertos_20261208"; enlace="$origin/semieje_borde_superior_20261208"
if [[ "$mode" == local ]]; then base="$origin/runica-polos"; enlace="$origin/runica-enlace"; fi
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
mkdir "$w/base" "$w/enlace"
cp "$d"/{larga.py,prueba_larga.py,regular.c,datos.py,geometria.py,cap.py,modos_corte.py,control_archivo.py,extremo.py} "$w/"
cp "$base"/{calcular.py,reconstruir.py} "$w/base/"
cp "$enlace"/{nativo.c,semieje.py,umbral.py} "$w/enlace/"
if [[ "$mode" == local ]]; then
 cp "$base"/{par.py,modos.py,coeficientes.py,PAR_RECIBO.json,FUERZAS.json,BLOQUES.json} "$w/base/"
else
 cp "$origin"/{par.py,PAR_RECIBO.json} "$w/base/"
 cp "$origin/cola_real/RESULTADO.json" "$w/base/BLOQUES.json"
 cp "$reserve/proyector_espacial_20261207/modos.py" "$w/base/"
 cp "$reserve/calibracion_ciega_lector_20261207/coeficientes.py" "$w/base/"
 cp "$origin/separacion_ligado_real/correccion_fuerza/FUERZAS.json" "$w/base/"
fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$w"
if [[ ! -f "$arg/HUELLAS.json" ]]; then
 python base/reconstruir.py "$arg" insumos >/dev/null
 arg="$w/insumos"
fi
python prueba_larga.py base LARGA.json
python cap.py base enlace "$arg" TERMINAL.json
python modos_corte.py TERMINAL.json MODOS.json
python control_archivo.py base/BLOQUES.json CONTROL.json
python extremo.py TERMINAL.json MODOS.json EXTREMO.json
for a in LARGA.json TERMINAL.json MODOS.json CONTROL.json EXTREMO.json; do cmp "$a" "$d/$a"; done
sha256sum LARGA.json TERMINAL.json MODOS.json CONTROL.json EXTREMO.json
