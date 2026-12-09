#!/bin/bash
set -euo pipefail
d=$(cd "$(dirname "$0")" && pwd)
arg=$(cd "${1:?Directorio con los ocho ZIP}" && pwd)
o=$(cd "$d/.." && pwd); reserve=$(cd "$o/.." && pwd)
prev="$o/extremo_weyl_20261208"; base="$o/residuos_abiertos_20261208"; enlace="$o/semieje_borde_superior_20261208"
mode=${2:-repo}
if [[ "$mode" == local ]]; then prev="$o/runica-extremo"; base="$o/runica-polos"; enlace="$o/runica-enlace"; fi
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
mkdir "$w/base" "$w/enlace"
cp "$d"/{curvatura.py,discos.py,cerrar.py} "$w/"
cp "$prev"/{datos.py,geometria.py,larga.py,regular.c,TERMINAL.json,EXTREMO.json} "$w/"
cp "$base"/{calcular.py,reconstruir.py} "$w/base/"
cp "$enlace"/{nativo.c,semieje.py,umbral.py} "$w/enlace/"
if [[ "$mode" == local ]]; then
 cp "$base"/{par.py,modos.py,coeficientes.py,PAR_RECIBO.json,FUERZAS.json} "$w/base/"
else
 cp "$o"/{par.py,PAR_RECIBO.json} "$w/base/"
 cp "$reserve/proyector_espacial_20261207/modos.py" "$w/base/"
 cp "$reserve/calibracion_ciega_lector_20261207/coeficientes.py" "$w/base/"
 cp "$o/separacion_ligado_real/correccion_fuerza/FUERZAS.json" "$w/base/"
fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$w"
python base/reconstruir.py "$arg" insumos >/dev/null
python curvatura.py WEYL.json
python discos.py base enlace insumos DISCOS.json
python cerrar.py DISCOS.json EXTREMO.json TERMINAL.json WEYL.json CRUCE.json
for a in WEYL.json DISCOS.json CRUCE.json; do cmp "$a" "$d/$a"; done
sha256sum WEYL.json DISCOS.json CRUCE.json
