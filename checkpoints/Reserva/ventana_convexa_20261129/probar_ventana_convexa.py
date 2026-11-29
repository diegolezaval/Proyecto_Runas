"""Reconcile both signed-source controls, then test the constrained design."""
from pathlib import Path
import gzip,json
import numpy as np
from scipy.sparse import diags
import disenar_ventana as opt
saved,v,d=opt.saved,opt.v,opt.d
audit=saved.audit
signed,cont,core=audit.signed,audit.cont,opt.core
HERE=Path(__file__).resolve().parent
BASE=json.loads(gzip.decompress(b"".join(q.read_bytes() for q in sorted(
    audit.HERE.glob("rampas.json.gz.parte*")))))
START=saved.START
N=round(BASE["0.1"]["causal"]["resultado"]["ultima"]["t"]/d.h)

def arch(step,march,table,frac):
    save0,base0,n0=v.run,audit.BASE,audit.N
    key=str(frac)
    q=BASE[key]["causal"]["resultado"]
    audit.BASE,audit.N=q,N
    v.run=lambda a,b,c,ratio:save0(a,b,c,ratio,fraction=frac)
    try:out=audit.study(step,march,table)
    finally:v.run,audit.BASE,audit.N=save0,base0,n0
    return dict(ultima=out["ultima"],acumulado=out["acumulado"][-1],orden_D=out["orden_D"],
        E1=out["E1_historial"][-1],contrastes=out["contrastes"],
        caras_por_fila=[z["caras"] for z in out["core"]],
        gamma=out["ultima"]["gamma"])

def trial(step,march,table,profile,fixed):
    native,changed,solve0=v.run,v.change_window,cont.solve
    prior=BASE["0.1"]["causal"]["resultado"]
    metrics={}
    def shape(ratio,fraction):
        w=changed(1.,.10)[0].copy()
        w[np.array(profile["indices"])]=profile["ventana"]
        W=diags(w); C=(core.o.T@W-W@core.o.T).tocsc()
        for a,b in zip(C.nonzero(),core.comm.nonzero(),strict=True):np.testing.assert_array_equal(a,b)
        assert np.max(abs(d.g.A@w))<=opt.CURVE_MAX
        assert np.max(np.diff(w))<=0
        return w,W,C
    def run(step,march,table,ratio):
        q=native(step,march,table,ratio,fraction=.10)
        metrics.update(metrica=q["metrica"],curvatura=q["curvatura"])
        return q
    def solve(*args,**kw):
        policy=kw["radii_policy"]
        first,test=policy.start,policy.test
        def arch_start(j,ladder,idx,log):
            proposed=first(j,ladder,idx,log)
            if j<START:return proposed
            r=prior["filas"][j-START]["radios"]
            out=np.searchsorted(ladder,r)
            np.testing.assert_array_equal(ladder[out],r)
            return out
        def arch_test(j,ladder,idx,entry,pt,cr,**ka):
            ok,out=test(j,ladder,idx,entry,pt,cr,**ka)
            return (True,idx) if j>=START else (ok,out)
        if fixed:
            policy.start,policy.test=arch_start,arch_test
            kw["limit"]=N
        try:return solve0(*args,**kw)
        finally:policy.start,policy.test=first,test
    v.run,v.change_window,cont.solve=run,shape,solve
    try:q=signed.study(step,march,table,True)
    finally:v.run,v.change_window,cont.solve=native,changed,solve0
    assert metrics["metrica"]==profile["metrica"]
    if fixed:
        for i,row in enumerate(q["filas"]):
            assert row["radios"]==prior["filas"][i]["radios"]
    return dict(resultado=q,**metrics)

def study(step,march,table):
    profile=json.loads((HERE/"perfil.json").read_text())
    ctl={str(f):arch(step,march,table,f) for f in (.12,.10)}
    need=ctl["0.1"]["contrastes"]["solos_recortes_caras"]["32"]["fase_variable"]
    gain=1-profile["metrica"]["gamma"]/ctl["0.1"]["gamma"]
    assert need is not None and abs(need-.0164872677909762)<3e-12
    out=dict(controles=ctl,necesario_fijo=float(need),gamma_geometrica=float(gain),ensayos={})
    if gain>need:
        fixed=trial(step,march,table,profile,True)
        out["ensayos"]["fijo"]=fixed
        if fixed["resultado"]["prefijo"]>=N*d.h:
            out["ensayos"]["causal"]=trial(step,march,table,profile,False)
    return out

if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
