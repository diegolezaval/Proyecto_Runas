#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="$PWD:$PWD/causal_nativo"
bash causal_nativo/leer_extension.sh
python causal_nativo/guard_lineal.py causal_nativo/vacio_r1024 > causal_nativo/GUARDA.json.tmp
mv causal_nativo/GUARDA.json.tmp causal_nativo/GUARDA.json
python causal_nativo/resumir_extension.py causal_nativo/vacio_r1024 > causal_nativo/COLA.json.tmp
mv causal_nativo/COLA.json.tmp causal_nativo/COLA.json
