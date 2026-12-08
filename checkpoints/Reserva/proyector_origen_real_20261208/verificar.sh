#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/deps"
cp "$here"/{fabricar,leer,puntuar}.py "$here/ejecutar.sh" "$work/"
if [[ -d "$here/deps" ]]; then
 cp "$here"/deps/*.py "$work/deps/"
else
 base="$here/.."
 cp "$base/calibracion_ciega_lector_20261207"/{calibracion,coeficientes}.py "$work/deps/"
 cp "$base/proyector_espacial_20261207"/{modos,lector_proyectado}.py "$work/deps/"
 cp "$base/separacion_causal_nativa_20261206/lector.py" "$work/deps/"
 cp "$base/puerto_direccional_r60_20261206/controles.py" "$work/deps/"
fi
(cd "$work"; ./ejecutar.sh)
cmp "$work/RESULTADO.json" "$here/RESULTADO.json"
sha256sum "$here/RESULTADO.json" | cut -d' ' -f1
