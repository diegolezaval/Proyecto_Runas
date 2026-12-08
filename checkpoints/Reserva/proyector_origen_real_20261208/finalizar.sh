#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
test -f par_datos/PAR_COMPLETO.json
export PYTHONPATH="$PWD/deps" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
{ time python leer_par.py par_datos --historico R1024_HISTORICO.json > PAR_RESULTADO.tmp; } 2>PAR_COSTE_NEGRA.txt
mv PAR_RESULTADO.tmp PAR_RESULTADO.json
{ time ./verificar_par.sh > PAR_LIMPIA.tmp; } 2>PAR_COSTE_LIMPIA.txt
cmp PAR_RESULTADO.json PAR_LIMPIA.tmp
sha256sum PAR_RESULTADO.json > PAR_LIMPIA.sha256
rm PAR_LIMPIA.tmp
