"""Reproduce la ventana convexa y mide el objetivo congelado de Sx."""
from pathlib import Path
from types import SimpleNamespace
import gzip
import hashlib
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"ventana_convexa_20261129"
sys.path.insert(0,str(PRIOR))
import probar_ventana_convexa as cv
import proyeccion

audit,cont,d=cv.audit,cv.cont,cv.d


def study(step,march,table):
    receipt=json.loads((PRIOR/"RECUPERACION.json").read_text())
    raw=gzip.decompress(b"".join((PRIOR/p).read_bytes() for p in receipt["partes"]))
    assert hashlib.sha256(raw).hexdigest()==receipt["sha256"]["resultado.json"]
    base=json.loads(raw)["ensayos"]["causal"]["resultado"]
    profile=json.loads((PRIOR/"perfil.json").read_text())
    native,old,n=audit.signed,audit.BASE,audit.N
    audit.signed=SimpleNamespace(study=lambda a,b,c,_:cv.trial(a,b,c,profile,False)["resultado"])
    audit.BASE,audit.N=base,round(base["ultima"]["t"]/d.h)
    analysis={}
    cls=audit.current.old.start.fb.sx.Refiner
    caps0=cls.caps
    captured={}
    geometry=[]
    def collect(self,j,radii,current,cr):
        published=caps0(self,j,radii,current,cr)
        if published is not None:
            if not geometry:
                geometry.extend(proyeccion.setup(d,cv.core))
            candidate=proyeccion.cap(geometry,cr)
            captured[j]=dict(presupuestos=[cr["D"],cr["Q"],cr["beta"]],
                            calculado=float(candidate),techo_refinador=float(published[1]))
        return published
    cls.caps=collect
    original=audit.assemble

    def assemble(log,raw,kernels,banks,coef):
        out=original(log,raw,kernels,banks,coef)
        F=np.array([q["caras"] for q in log])
        E=np.array([q["E1"] for q in raw])
        G=np.array([q["gamma"] for q in log])
        I,Z=np.array([q["trabajo"] for q in log]).T
        Fpr=np.array([q["F"] for q in log])
        sep=np.array([q["no_lineal"] for q in log])
        a,b,c=coef
        last=log[-1]

        def work(f):
            p=audit.pad
            return np.minimum(Fpr+sep+f,p*(Fpr+p*np.hypot(I,Z+f)))

        def project(f):
            delta=np.cumsum(d.h*(work(F)-work(f)))
            phase=0.
            for q,v in zip(log,delta):
                cd,_,scale=q["coef_fase"]
                phase=0. if q["rama_beta"]=="volumen" else scale*(phase+d.h*cd*v)
            return float(audit.pad*np.max(a*(last["D"]-delta[-1])+np.hypot(
                b*last["Q"],c*(last["beta"]-phase))))

        audit.same(project(F),last["punto"])
        # Retain every jump and the original positive causal kernel.
        scenarios={}
        for window in (1,8,16,32,55,len(log)):
            j0=len(log)-window
            delta=[]
            for i in range(len(log)):
                if i<j0:
                    delta.append([0.]*5)
                    continue
                J=np.r_[np.cumprod([raw[k]["salto"] for k in range(i,j0,-1)])[::-1],1.]
                # A cada emisión le corresponden los saltos estrictamente posteriores.
                scales=J*kernels[:i-j0+1,1][::-1]
                forces=np.array([p["fuerzas"] for p in raw[j0:i+1]])
                delta.append(scales@forces)
            delta=np.array(delta)
            if window==len(log):
                audit.same(delta.sum(axis=1),E)
            table={}
            for idx,name in enumerate(out["orden_E1"]):
                def target(frac):
                    return project(np.minimum(F,G*np.maximum(E-frac*delta[:,idx],0.)))
                audit.same(target(0.),last["punto"])
                value=target(1.)
                low,high=0.,1.
                if value<=d.tube:
                    for _ in range(52):
                        mid=(low+high)/2
                        if target(mid)>d.tube:
                            low=mid
                        else:
                            high=mid
                table[name]=dict(remocion_total=value,recorte_necesario=high if value<=d.tube else None,
                                 fraccion_E1_final=float(delta[-1,idx]/E[-1]))
            scenarios[str(window)]=table
        old_force=np.array([r["fuerzas"][2] for r in raw])
        cut=np.zeros_like(old_force)
        for j,q in captured.items():
            old_force_j=float(old_force[j])
            audit.assert_bound(old_force_j,q["techo_refinador"])
            q["Sx_anterior"]=old_force_j
            q["candidato_aplicado"]=min(q["calculado"],old_force_j)
            cut[j]=old_force_j-q["candidato_aplicado"]
        assert len(captured)>32
        checks={}
        for window in (32,55,len(log)):
            first=len(log)-window
            delta=np.zeros_like(old_force)
            for i in range(first,len(log)):
                survival=np.r_[np.cumprod([raw[k]["salto"] for k in range(i,first,-1)])[::-1],1.]
                delta[i]=(survival*kernels[:i-first+1,1][::-1])@cut[first:i+1]
            revised=np.minimum(F,G*np.maximum(E-delta,0.))
            checks[str(window)]=dict(E1_ahorrado=delta[-1],
                fraccion_emitida=float(sum(cut[first:])/sum(old_force[first:])),
                filas_que_mejoran=int(np.count_nonzero(cut[first:])),
                punto=project(revised))
        analysis.update(escenarios=scenarios,emisiones=raw,proyeccion=dict(
            constantes=geometry,emisiones=captured,contrastes=checks))
        return out
    audit.assemble=assemble
    try:
        out=audit.study(step,march,table)
    finally:
        audit.signed,audit.BASE,audit.N,audit.assemble=native,old,n,original
        cls.caps=caps0
    return dict(auditoria=out,**analysis)


if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
