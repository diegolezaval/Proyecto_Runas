"""Repetición histórica R512 con la misma fuerza FV y copia pasiva a paso nativo."""
import argparse
import ctypes as ct
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import numpy as np
from numpy.lib.format import open_memmap

HERE = Path(__file__).resolve().parent
P = HERE.parent
sys.path.insert(0,str(P/"mision_extraccion_radial_20261124"))
import ejecutar as old
from ensayo import sha, dump

S2, S3 = old.PASO2, old.PASO3
WIDE = P/"mision_paquete_negativo_20261125"
EVIDENCE = P/"retorno_radial_20261202"
GRID, H = 512,.025
NST, J0 = 360000,240000
BRANCH = {"cargada":"gota_a010","gemela":"gemelo"}
CSVKEYS = ["flujoE60","flujoQ60","salidaE60"]


def compiler(tmp):
    # Keep force, integration statements, and the reduction order from radial.c.
    src = (S2/"radial.c").read_text()
    original = src.split("void advance(",1)[1]
    marker = "double *v, double *integrals)"
    assert original.count(marker)==1
    fn = original.replace(marker,"double *v, double *integrals, double *trace)")
    marker = "    }\n}\n"
    assert fn.endswith(marker)
    fn = fn[:-len(marker)] + '''
        for (int k=0;k<3;++k) for (int d=0;d<2;++d) {
            int j=k*stride+faces[1]+d;
            trace[12*step+2*k+d]=q[j];
            trace[12*step+6+2*k+d]=v[j];
        }
    }
}
'''
    path = Path(tmp)/"traza.c"
    path.write_text(src+"\nvoid advance_trace("+fn)
    so = Path(tmp)/"traza.so"
    subprocess.run(["cc","-std=c11","-O3","-march=native","-ffp-contract=off","-shared","-fPIC",str(path),"-lm","-o",str(so)],check=True)
    lib = ct.CDLL(str(so))
    v = np.ctypeslib.ndpointer(dtype=np.float64,flags="C_CONTIGUOUS")
    lib.advance_trace.argtypes=[ct.c_int,ct.c_int,ct.c_double,ct.c_double]+[v]*7
    lib.advance_trace.restype=None
    return lib


def phase_idx(t):
    return round(t/.001) if t <= 240 else J0+round((t-240)/.0005)


def check_state(g,q,v,c,t):
    tag=BRANCH[c]
    rel=f"datos/dt0005/{tag}/tau{t}.npz"
    if t==240:
        p=S2/f"datos/{tag}.npz"
        expected=json.loads((S2/"MANIFIESTO.json").read_text())["archivos"][f"datos/{tag}.npz"]["sha256"]
    else:
        p=S3/rel
        expected=json.loads((S3/"MANIFIESTO_RETENCION.json").read_text())[rel]["sha256"]
    assert sha(p)==expected
    qo,vo=old.leer_campos(p,float(t),H,.001 if t==240 else .0005)
    cut=g.port
    # Includes both cells for the face, still inside the latest common causal radius.
    dq=np.max(abs(q[:,1:cut+2]-qo[:,:cut+1]),axis=1)
    dv=np.max(abs(v[:,1:cut+2]-vo[:,:cut+1]),axis=1)
    a=old.con_halo((qo,vo),g.n)
    ein=old.inventario(g,q,v,old.referencia(q))[2:]-old.inventario(g,*a,old.referencia(a[0]))[2:]
    assert max(np.max(dq),np.max(dv),np.max(abs(ein)))<=1e-8
    ans={"tau":t,"referencia_R256_sha":expected,"radios_ultima_celda":float(g.r[cut]),
         "abs_q":dq.tolist(),"abs_v":dv.tolist(),"delta_E40_Q40_E60_Q60":ein.tolist()}
    if t==300:
        rel=f"datos/estados_iniciales/R512_h0.025_{c}.npz"
        expected={p:s for s,p in (l.split(maxsplit=1) for l in (WIDE/"SHA256SUMS").read_text().splitlines())}[rel]
        assert sha(WIDE/rel)==expected
        with np.load(WIDE/rel,allow_pickle=False) as z:
            ds=[float(np.max(abs(x[:,1:-1]-z[k]))) for x,k in ((q,"q"),(v,"v"))]
            ans["R512"]={"sha256":expected,"max_abs_q_v":ds,"arreglos_byte_a_byte":bool(
                q[:,1:-1].tobytes()==z["q"].tobytes() and v[:,1:-1].tobytes()==z["v"].tobytes())}
            assert max(ds)<=1e-8
    return ans


def flux(trace):
    q,v=trace[:,0],trace[:,1]
    a,b,_=q.transpose(1,0,2)
    dq=q[:,:,1]-q[:,:,0]
    vv=v[:,:,0]+v[:,:,1]
    area=12.56637061435917295385*(3600./H)
    en=-area*((vv[:,0]*dq[:,0] + vv[:,1]*dq[:,1])+(.5*vv[:,2])*dq[:,2])
    ch=-2*area*(a[:,0]*b[:,1]-b[:,0]*a[:,1])
    return np.column_stack([en,ch,np.maximum(0,en)])


def integral(f):
    steps=np.r_[np.full(J0,.001),np.full(NST-J0,.0005)]
    x=.5*steps[:,None]*(f[:-1]+f[1:])
    return np.vstack((np.zeros(f.shape[1]),np.cumsum(x,axis=0)))


def archived(c):
    tag=BRANCH[c]
    s2=json.loads((S2/"MANIFIESTO.json").read_text())
    zpath=S2/"datos/fina_series.zip"
    assert sha(zpath)==s2["archivos"]["datos/fina_series.zip"]["sha256"]
    with ZipFile(zpath) as z:
        with z.open(f"{tag}/serie.csv") as f:
            early=np.genfromtxt(io.BytesIO(f.read()),delimiter=",",names=True)
    rel=f"datos/dt0005/{tag}/serie.csv"
    assert sha(S3/rel)==json.loads((S3/"MANIFIESTO_RETENCION.json").read_text())[rel]["sha256"]
    late=np.genfromtxt(S3/rel,delimiter=",",names=True)
    return [early,late]


def run(g, lib, prep, out, c):
    q,v=old.con_halo(prep,g.n)
    if c=="cargada":
        dq,dv=old.ensayo.packet(g.r,.010)
        q[:,1:-1]+=dq
        v[:,1:-1]+=dv
    path=out/f"{c}.npy"
    trace=open_memmap(path,mode="w+",dtype="<f8",shape=(NST+1,2,3,2))
    trace[0]=np.stack([q[:,g.port:g.port+2],v[:,g.port:g.port+2]])
    k=0
    t=0.
    f=np.zeros(6)
    rows=[f[3:].copy()]
    controls=[]
    for dt,num in ((.001,480),(.0005,120)):
        for _ in range(num):
            n=round(.5/dt)
            lib.advance_trace(g.n,n,dt,g.dx,g.lo,g.hi,g.theta,q,v,f,trace[k+1:k+n+1])
            k+=n
            t+=.5
            rows.append(f[3:].copy())
            if t in (240,260,280,300):
                controls.append(check_state(g,q,v,c,int(t)))
                print(c,"tau",int(t),flush=True)
    assert k==NST and t==300
    trace.flush()
    assert np.isfinite(trace).all()
    integ=integral(flux(trace))
    internal=np.max(abs(integ[[phase_idx(i/2) for i in range(601)]]-rows),axis=0)
    assert np.max(internal)<=1e-12
    rep={}
    for name,arr in zip(("carga","espera"),archived(c)):
        ii=[phase_idx(t) for t in arr["tau"]]
        target=np.column_stack([arr[k] for k in CSVKEYS])
        measured=integ[ii]-integ[ii[0]]
        dif=np.max(abs(measured-target),axis=0)
        assert np.max(dif)<=1e-8,(c,name,dif)
        rep[name]={"filas":len(ii),"max_abs":dif.tolist(),"final_traza":measured[-1].tolist(),
                   "final_archivo":target[-1].tolist()}
    return {"sha256_traza":sha(path),"bytes_traza":path.stat().st_size,"estado":controls,
            "max_discrepancia_integrador_C":internal.tolist(),"flujos_archivados":rep}


def history_interference(out):
    # Bilinear flux identity: F(L)-F(T) = F(L-T) + cross(T,L-T).
    l=np.load(out/"cargada.npy",mmap_mode="r")
    t=np.load(out/"gemela.npy",mmap_mode="r")
    fl,ft,fd=[flux(u)[:,:2] for u in (l,t,l-t)]
    fi=fl-ft-fd
    def acc(x):
        a=integral(x)
        return {"carga":a[J0].tolist(),"espera":(a[-1]-a[J0]).tolist()}
    return {"E_Q_traza_historica_interferencia_con_gemela":acc(fi),
            "E_Q_traza_historica_componente_diferencial":acc(fd),
            "E_Q_traza_historica_cargada_menos_gemela":acc(fl-ft)}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("salida",type=Path)
    out=ap.parse_args().salida
    out.mkdir(parents=True,exist_ok=False)
    _,prep,_,insumos=old.entradas()
    old.ensayo.RADIUS=GRID
    g=old.ensayo.Grid(H)
    assert np.allclose(g.r[g.port-1:g.port+1],[59.9875,60.0125],atol=1e-12,rtol=0)
    with TemporaryDirectory() as tmp:
        lib=compiler(tmp)
        result={c:run(g,lib,prep,out,c) for c in BRANCH}
    old_gate=json.loads((EVIDENCE/"RESULTADO.json").read_text())
    dump(out/"RESULTADO.json",{
         "pasos":2*NST,"caja":GRID,"h":H,"columnas_flujo":["E","Q","E positivo"],
         "insumos_iniciales_verificados":insumos,"ramas":result,
         "interferencia_historica":history_interference(out),
         "interaccion_inicial_ambas_donantes_recorte_fijado":
             {b:{k:v for k,v in row.items() if k.startswith("interaccion_")}
              for b,row in old_gate["cajas"]["R512_h0.025"]["recortes"].items()},
         "cota_flujo_posterior":None,
         "presupuesto_E_Q":[4.16036e-8,4.61906e-8],
         "decision":"Traza histórica; no hay cota para la respuesta no lineal posterior. No se reabre el retorno."})


if __name__ == "__main__":
    main()
