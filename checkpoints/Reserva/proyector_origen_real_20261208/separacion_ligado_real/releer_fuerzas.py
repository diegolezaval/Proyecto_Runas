"""Sólo las proyecciones de fuerza; no integra ni necesita las trazas."""
from pathlib import Path
import argparse
import json
import numpy as np
from ligado import spatial, LD, sha
from fuerzas_m2 import benchmark, force

def read(root, repo):
    _, basis, _, _, _, w, _ = spatial()
    theta = benchmark(repo)
    result = {}
    for name in ('original','adelantada'):
        d = root / ('abierto_'+name)
        receipt = json.loads((d/'COMPLETO.json').read_text())
        snaps = sorted(k for k in receipt['sha256'] if k.startswith('tau') and k.endswith('.npz'))
        assert snaps
        data = {}
        for namefile in snaps:
            p = d/namefile
            h = sha(p)
            assert h == receipt['sha256'][namefile], namefile
            with np.load(p) as a:
                q = a['q'][:,1:].astype(LD)
            n = min(q.shape[1],len(w))
            data[namefile] = dict(sha256=h, proyeccion_F_en_retoma_no_en_intervalo=(
                (force(q[:,:n],theta)*np.sqrt(w[:n])) @ basis[:,:n].T).astype(float).tolist())
        result[name] = data
    return dict(theta=theta.tolist(),retomas=result,pasos_M2_nuevos=0)

if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('par_datos', type=Path)
    cli.add_argument('repo',type=Path)
    args = cli.parse_args()
    print(json.dumps(read(args.par_datos,args.repo),indent=2,sort_keys=True,allow_nan=False))
