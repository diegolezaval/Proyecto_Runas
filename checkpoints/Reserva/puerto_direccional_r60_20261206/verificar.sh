#!/bin/bash
# Copia limpia de código + mismos archivos nativos verificados, sin integrar.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
a="$(pwd -P)"
b="$(realpath "${1:?carpeta del histórico Duhamel}")"
c="$(mktemp -d)"
trap 'rm -f "$c"/datos "$c"/origen "$c"/lecturas; rm -rf "$c"' EXIT
cp ./*.py "$c/"
ln -s "$a/datos" "$c/datos"
ln -s "$(realpath "$a/origen")" "$c/origen"
ln -s "$a/lecturas" "$c/lecturas"
cd "$c"
python controles.py > CONTROLES.json
python frontera.py > FRONTERA.json
python balances.py datos > BALANCES.json
python cotejar.py datos "$b" > COTEJO.json
python contrastar.py lecturas > CONTRASTE.json
python evaluar.py . > RESUMEN.json
for f in CONTROLES FRONTERA BALANCES COTEJO CONTRASTE RESUMEN; do
  cmp "$f.json" "$a/$f.json"
  sha256sum "$f.json"
done
