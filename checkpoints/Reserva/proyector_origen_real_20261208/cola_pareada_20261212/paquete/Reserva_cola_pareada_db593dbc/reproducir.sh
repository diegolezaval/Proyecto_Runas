#!/usr/bin/env bash
set -euo pipefail
aqui=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "${1:?Ruta de la copia db593dbc}" && pwd)
input=$(realpath "${2:?Carpeta de las ocho partes o ZIP entero}")
dest=$(realpath -m "${3:?Carpeta de resultados nueva}")
unset PYTHONOPTIMIZE PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$dest"
python3 -B - "$aqui" "$repo" "$input" "$work" <<'PY'
import sys,hashlib,zipfile,json,subprocess
from pathlib import Path
a,r,z,w=map(Path,sys.argv[1:])
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
for f,d in json.loads((a/"ENTRADAS.json").read_text()).items():assert sha(r/f)==d,f
B=r/'checkpoints/Reserva/proyector_origen_real_20261208'
if z.is_file():
 assert sha(z)=='21526e2575a81e47a3674238e4e5ed551d6d6578588319efed6da2fbe67dd679'
 with zipfile.ZipFile(z) as f:f.extractall(w/'raw')
else:
 subprocess.run([sys.executable,'-B',B/'residuos_abiertos_20261208/reconstruir.py',z,w/'raw'],check=True,stdout=subprocess.DEVNULL)
assert sha(w/'raw'/'HUELLAS.json')=='150b26ee30972c48d3d66b27bcb4c376457c3f2bc9d4d48df116d542cf9874cf'
PY
prev="$repo/checkpoints/Reserva/proyector_origen_real_20261208/complemento_flujo_20261212/adjunto"
for M in 2200000 2600000; do
 python3 -B "$prev/estatico.py" "$repo" "$work/raw" "$dest" "$M"
 python3 -B "$prev/masa.py" "$repo" "$dest" "$M"
 python3 -B "$prev/prueba.py" "$repo" "$dest" "$M"
done
python3 -B "$prev/control.py" "$repo" "$dest"
(cd "$dest" && sha256sum -c "$prev/SALIDAS.sha256")
python3 -B "$aqui/ventana.py" "$repo" "$dest"
python3 -B "$aqui/cola.py" "$repo" "$dest" "$work/raw"
for name in resto phi balance referencia; do
 python3 -B "$aqui/$name.py" "$repo" "$dest"
done
python3 -B "$aqui/independiente.py" "$repo" "$dest" "$work/raw"
python3 -B "$aqui/pareado.py" "$dest"
python3 -B "$aqui/controles.py" "$dest"
(cd "$dest" && sha256sum -c "$aqui/SALIDAS.sha256")
