"""Empaqueta la evidencia sin redondear ni perder filas; verifica su lectura."""
import argparse
import hashlib
import shutil
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

NAMES=("cargada.npy","gemela.npy","RESULTADO.json")


def digest(file):
    return hashlib.file_digest(file,"sha256").hexdigest()


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("carpeta",type=Path)
    ap.add_argument("zip",type=Path)
    x=ap.parse_args()
    hashes={}
    with ZipFile(x.zip,"x",compression=ZIP_DEFLATED,compresslevel=6) as z:
        for n in NAMES:
            info=ZipInfo(n)
            info.compress_type=ZIP_DEFLATED
            with (x.carpeta/n).open("rb") as f:
                hashes[n]=digest(f)
                f.seek(0)
                with z.open(info,"w") as g:
                    shutil.copyfileobj(f,g)
        z.writestr("SHA256SUMS","".join(f"{h}  {n}\n" for n,h in hashes.items()))
    with ZipFile(x.zip) as z:
        assert z.testzip() is None
        for n,h in hashes.items():
            with z.open(n) as f:
                assert digest(f)==h
    with x.zip.open("rb") as f:
        print(digest(f),x.zip.stat().st_size,x.zip.name)


if __name__=="__main__":
    main()
