#!/usr/bin/env bash
set -euo pipefail
aqui=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "${1:?Ruta de la copia 09f7c92c}" && pwd)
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
for f,d in json.loads((a/"DEPENDENCIAS.json").read_text()).items():assert sha(r/f)==d,f
B=r/'checkpoints/Reserva/proyector_origen_real_20261208'
assert sha(a/'WEYL.json')==json.loads((B/'banda_abierta_20261211/RECIBO.json').read_text())['adjunto']['sha256_cotas_Weyl']
if z.is_file():
 assert sha(z)=='21526e2575a81e47a3674238e4e5ed551d6d6578588319efed6da2fbe67dd679'
 with zipfile.ZipFile(z) as f:f.extractall(w/'raw')
else:
 subprocess.run([sys.executable,'-B',B/'residuos_abiertos_20261208/reconstruir.py',z,w/'raw'],check=True,stdout=subprocess.DEVNULL)
assert sha(w/'raw'/'HUELLAS.json')=='150b26ee30972c48d3d66b27bcb4c376457c3f2bc9d4d48df116d542cf9874cf'
PY
base="$repo/checkpoints/Reserva/proyector_origen_real_20261208"
prev="$base/cruces_exteriores_20261212"
python3 -B "$prev/auditar_separacion.py" "$base/cruces_banda_20261211/RESULTADO.json" "$prev/evidencia/SEPARACION.json" "$prev/evidencia/RESULTADO.json" "$work/RESTO.json"
cmp "$prev/RESTO.json" "$work/RESTO.json"
python3 -B "$aqui/calcular.py" "$repo" "$work/raw" "$dest"
rm -f "$dest/compacto.so"
python3 -B "$aqui/banda_cotas.py" "$repo" "$dest"
python3 -B "$aqui/fuentes.py" "$repo" "$work/raw" "$dest"
for d in 1 4; do python3 -B "$aqui/integral.py" "$dest" "$d"; done
python3 -B "$aqui/contraste.py" "$dest"
python3 -B "$aqui/verificar.py" "$dest"
if [[ -f "$aqui/SALIDAS.sha256" ]];then (cd "$dest" && sha256sum -c "$aqui/SALIDAS.sha256");fi
