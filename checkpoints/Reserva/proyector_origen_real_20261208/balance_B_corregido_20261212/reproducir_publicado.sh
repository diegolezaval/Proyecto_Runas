#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
base=$(cd "${1:?Copia Git fijada a 09f7c92c}" && pwd)
parts=$(realpath "${2:?Carpeta con las ocho partes originales}")
dest=$(realpath -m "${3:?Carpeta nueva de resultados}")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$here"/*.py "$here"/DEPENDENCIAS.json "$here"/SALIDAS.sha256 "$here"/reproducir.sh "$tmp"
gzip -dc "$here/WEYL.json.gz" > "$tmp/WEYL.json"
bash "$tmp/reproducir.sh" "$base" "$parts" "$dest"
