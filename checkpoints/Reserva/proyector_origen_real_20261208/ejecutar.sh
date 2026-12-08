#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/deps"
mkdir -p ciego
python fabricar.py
mv datos/visible_*.npz ciego/
python leer.py ciego
mv ciego/*.npz datos/
python puntuar.py >RESULTADO.json
