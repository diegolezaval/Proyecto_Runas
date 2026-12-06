#!/bin/bash
# Reproduce el resumen a partir de resultados guardados, en una copia sin __pycache__.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
a="$(pwd -P)"
b="$(mktemp -d)"
trap 'rm -f "$b"/auditoria_reloj "$b"/lecturas "$b"/CONTRASTE.json; rm -rf "$b"' EXIT
cp resumir_reloj.py "$b/"
ln -s "$a/auditoria_reloj" "$b/auditoria_reloj"
ln -s "$a/lecturas" "$b/lecturas"
ln -s "$a/CONTRASTE.json" "$b/CONTRASTE.json"
cd "$b"
python resumir_reloj.py auditoria_reloj CONTRASTE.json > copia.json
cmp copia.json "$a/auditoria_reloj/RESULTADOS.json"
sha256sum copia.json
