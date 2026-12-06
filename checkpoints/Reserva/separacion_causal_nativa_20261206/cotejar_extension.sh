#!/bin/bash
# Resume únicamente la lectura de resultados archivados y verifica byte por byte.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
a="$(pwd -P)"; b="$(mktemp -d)"
trap 'rm -f "$b"/datos "$b"/vacio "$b"/origen; rm -rf "$b"' EXIT
cp causal_nativo/resumir_extension.py causal_nativo/guard_lineal.py "$b/"
cp adquirir.py controles.py "$b/"
ln -s "$a/causal_nativo/vacio_r1024" "$b/vacio"
ln -s "$(realpath "$a/origen")" "$b/origen"
cd "$b"
python resumir_extension.py vacio > COLA.json
cmp COLA.json "$a/causal_nativo/COLA.json"
python guard_lineal.py vacio > GUARDA.json
cmp GUARDA.json "$a/causal_nativo/GUARDA.json"
sha256sum COLA.json GUARDA.json
