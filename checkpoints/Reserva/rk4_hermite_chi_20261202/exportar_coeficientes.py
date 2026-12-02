"""Recover the complete signed coefficient fields of one recorded step."""
import argparse
import ctypes as ct
import gzip
import json
from pathlib import Path
import subprocess
import tempfile
import numpy as np
import ejecutar as e

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("caso",choices=["gota_a010","gemelo"])
    cli.add_argument("fase",type=int,choices=[-1,1])
    cli.add_argument("paso",type=int,help="Índice global desde 1")
    cli.add_argument("salida",type=Path,help="Destino .npy para 10×320×896×6 números float64")
    args=cli.parse_args()
    rec=json.loads(gzip.decompress((e.HERE/"resultado.json.gz").read_bytes()))
    case=next(v for v in rec["casos"] if v["caso"]==args.caso and v["fase"]==args.fase)
    if not 1<=args.paso<=len(case["bloques"])*e.STEPS:
        cli.error("Se solicita un paso fuera de la prueba registrada.")
    if args.salida.suffix!=".npy" or args.salida.exists():
        cli.error("Indica un archivo nuevo con extensión .npy.")
    dep=json.loads((e.RES/"contacto_interno_20261126/resultado.json").read_text())["insumos"]
    def state(p):return e.p.by.State(e.p.by.ROOT/p,dep[p])
    D=state(f"checkpoints/Reserva/paso3_20261118/datos/dt0005/{args.caso}/tau300.npz")
    R=state("checkpoints/Reserva/paso2_20261117/datos/preparacion.npz")
    grid=e.p.by.Cylinder(160,224,.5)
    with tempfile.TemporaryDirectory() as td:
        so=Path(td)/"r.so"
        subprocess.run(["cc","-O3","-ffp-contract=off","-shared","-fPIC",str(e.HERE/"residuo.c"),"-o",str(so)],check=True)
        k=e.Kernel(ct.CDLL(str(so)),grid)
        x,v,H,base,rd,rr,_=e.p.setup(grid,80,D,R,args.fase)
        ac=e.a.Accounting(grid,H,base,rd,rr)
        x,v=np.concatenate((ac.B,x),axis=-1),np.concatenate((ac.U,v),axis=-1)
        for _ in range(args.paso-1):x,v=k.advance(x,v)
        xp,vp=k.advance(x,v)
        pol=e.hermite(x,v,xp,vp)
        arr=np.empty((10,*x.shape))
        _,_,digest=k.residual(pol,arr)
        b,j=divmod(args.paso-1,e.STEPS)
        expect=case["bloques"][b]["huellas_coeficientes_por_paso"][j]
        if digest!=expect:raise RuntimeError("Los coeficientes no reproducen la huella archivada.")
        np.save(args.salida,arr,allow_pickle=False)
        print("Campos completos verificados:",digest)
if __name__=="__main__":main()
