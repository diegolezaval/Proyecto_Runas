#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "${1:?Copia de la revisión de GitHub}" && pwd)
input=$(realpath "${2:?ZIP íntegro, su carpeta extraída o carpeta de las ocho partes}")
dest=$(realpath -m "${3:?Carpeta nueva para los resultados}")
unset PYTHONOPTIMIZE PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$dest"
python3 -B - "$here" "$repo" "$input" "$work" <<'PY'
import sys,hashlib,zipfile,json,subprocess
from pathlib import Path
here,repo,z,w=map(Path,sys.argv[1:])
def sha(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
for f,h in json.loads((here/'FUENTES.json').read_text()).items():
    assert sha(repo/f)==h,f
if z.is_file():
    assert sha(z)=='21526e2575a81e47a3674238e4e5ed551d6d6578588319efed6da2fbe67dd679'
    with zipfile.ZipFile(z) as x:x.extractall(w/'raw')
elif (z/'HUELLAS.json').is_file():
    assert sha(z/'HUELLAS.json')=='150b26ee30972c48d3d66b27bcb4c376457c3f2bc9d4d48df116d542cf9874cf'
    (w/'raw').symlink_to(z,target_is_directory=True)
else:
    cmd=repo/'checkpoints/Reserva/proyector_origen_real_20261208/residuos_abiertos_20261208/reconstruir.py'
    subprocess.run([sys.executable,'-B',cmd,z,w/'raw'],check=True,stdout=subprocess.DEVNULL)
assert sha(w/'raw'/'HUELLAS.json')=='150b26ee30972c48d3d66b27bcb4c376457c3f2bc9d4d48df116d542cf9874cf'
PY
python3 -B "$here/puente.py" "$repo" "$work/raw" "$dest"
python3 -B "$here/integrar.py" "$repo" "$dest"
python3 -B "$here/contraste.py" "$repo" "$dest"
python3 -B "$here/separacion.py" "$repo" "$dest"
if [[ -f "$here/SALIDAS.sha256" ]]; then
    (cd "$dest" && sha256sum -c "$here/SALIDAS.sha256")
fi
