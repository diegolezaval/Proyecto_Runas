"""Conserva series completas de ambas superficies y estados finales verificables."""
import argparse
import hashlib
import shutil
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def empacar(src,dst):
    names=sorted([*src.glob("*.npy"),*src.glob("*.npz"),src/"RESULTADO.json",src/"COSTE.json"])
    hashes={p.name:sha(p) for p in names}
    with ZipFile(dst,"x",compression=ZIP_DEFLATED,compresslevel=6) as z:
        for p in names:
            i=ZipInfo(p.name)
            i.compress_type=ZIP_DEFLATED
            with p.open("rb") as f,z.open(i,"w") as out:
                shutil.copyfileobj(f,out)
        z.writestr("SHA256SUMS","".join(f"{h}  {p}\n" for p,h in hashes.items()))
    with ZipFile(dst) as z:
        assert z.testzip() is None
        for p,h in hashes.items():
            with z.open(p) as f:
                assert hashlib.file_digest(f,"sha256").hexdigest()==h
    print(sha(dst),dst.stat().st_size,len(names))


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("carpeta",type=Path)
    ap.add_argument("archivo",type=Path)
    a=ap.parse_args()
    empacar(a.carpeta,a.archivo)
