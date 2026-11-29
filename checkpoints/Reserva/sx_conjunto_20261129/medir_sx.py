"""Cota de Sx conjunta y recorte de historial al congelar el comparador."""
from pathlib import Path
import gzip,json,sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"realimentacion_conjunta_20261128"))
import conjunto as ext

d,cont,old=ext.d,ext.cont,ext.old
work=old.work
basepath=HERE.parent/"presupuesto_nucleo_20261128"
packet=b"".join(q.read_bytes() for q in sorted(basepath.glob("resultado.json.gz.parte*")))
BASE=json.loads(gzip.decompress(packet))
with gzip.open(ext.HERE/"resultado.json.gz","rt") as f:
    PUB=json.load(f)
N=BASE["n_filas"]
START=N-63
h=d.h
pad=old.work.pad
BANDS=(0,1)

def model_gamma():
    return old.q.wj.prior["metrica"]["gamma"]

def close(a,b):
    np.testing.assert_allclose(a,b,rtol=6e-12,atol=1e-23)

def tighten(ref,rad,old_cr,x):
    # The published cell boxes apply to the same error and candidate.
    m=ref.model
    o=d.o
    caps=[];gains=[]
    for k,(diag,kap,phase) in enumerate([(m.diag,m.kr,m.ur),(m.local,m.k1,m.u1)]):
        sl=d.bands[k]
        w=old.q.core.w[sl,None]
        cut=diag*old_cr["D"]+kap*old_cr["Q"]+phase*old_cr["beta"]
        box=np.broadcast_to(rad[k]*ref.units,cut.shape).copy()
        box=np.minimum(box,np.divide(old.start.fb.sx.screen.pad*cut,w,out=box.copy(),where=w>0))
        p=box*o.sw[sl,None]
        caps.append(np.linalg.norm(np.einsum("nij,nj->ni",ref.matrix[sl],p),axis=1))
        gains.append(np.max(ref.gain[:,sl],axis=0))
    local=np.concatenate(caps)
    # Recover unweighted eigen-gain, not a maximum over different weights.
    W=ref.shape[:,:len(local)]**2
    scal=np.concatenate([ref.gain[k,d.bands[k]] for k in BANDS])
    assert all(np.all(ref.shape[k,d.bands[k]]==1) for k in BANDS)
    close(scal,np.concatenate(gains))
    mass=np.divide(local**2,scal**2,out=np.zeros_like(local),where=scal>0)
    result=np.full(5,np.inf);margins=[]
    for k in BANDS:
        result[k],m0=ext.dual(W,x*x,W[k]*scal*scal,mass,k)
        margins.append(m0)
    return result,min(margins)

def run(step,march,table,install=False):
    bands={}
    save=cont.solve
    caps={}
    def instrument(*a,**kw):
        shift=kw["shift_refiner"]
        obs=kw["budget_observer"]
        def proposed(j,radii,current,cr):
            previous=shift(j,radii,current,cr)
            if j<START:return previous
            x=np.array(current["volumen"])
            bound,margin=tighten(shift.__self__,radii,cr,x)
            caps[j]=(previous.copy(),bound,margin)
            if install:return np.minimum(previous,bound)
            return previous
        def observe(state,best,rem,jump,op,row,cr,ok):
            obs(state,best,rem,jump,op,row,cr,ok)
            j=len(state.rows)-1
            if j<START:return
            prev,next_,margin=caps[j]
            r=state.rows[-1]
            old_applied=np.array(r["cota_Sx"])
            new=np.minimum(old_applied,next_)
            bands[j]=dict(t=row["t"],salto=jump,X=r["volumen"],E=r["energia"],
                anterior=old_applied[:2].tolist(),techo_viejo=prev[:2].tolist(),
                techo_nuevo=next_[:2].tolist(),aplicada=new[:2].tolist(),margen=margin)
        kw.update(shift_refiner=proposed,budget_observer=observe)
        return save(*a,**kw)
    cont.solve=instrument
    try:
        baseline,trace=ext.run(step,march,table,variant=1)
    finally:
        cont.solve=save
    return baseline,trace,[bands[j] for j in sorted(bands)]

def project(hist):
    X,E=d.geometry()
    _,_,S,r=d.floor_operator()
    obj=d.Comparison("firmado",X,E,S,r)
    jmp=np.array([q["salto"] for q in hist])
    cut=np.array([np.array(q["anterior"])-q["aplicada"] for q in hist])
    gamma=BASE["ultima"]["gamma"]
    q=BASE["core"]
    D0,Q0,b0=(q[-1][a] for a in ("D","Q","beta"))
    model=work.Model(model_gamma())
    F=np.array([r["caras"] for r in q])
    I,Z=np.array([r["trabajo"] for r in q]).T
    Fpr=np.array([r["F"] for r in q])
    other=np.array([r["no_lineal"] for r in q])
    wk=np.minimum(Fpr+other+F,pad*(Fpr+pad*np.hypot(I,Z+F)))
    delta=np.zeros(N)
    for i in range(len(hist)):
        fac=np.r_[np.cumprod(jmp[1:i+1][::-1])[::-1],1.]*obj.E[:i+1,1][::-1]
        delta[START+i]=fac@cut[:i+1,1]
    # Match the sliding window decision from the previous audit, but also
    # retain the earlier valid savings for its forward-use diagnostic.
    def assess(n):
        f=F.copy()
        f[-n:]=np.minimum(F[-n:],gamma*(np.array([q0["E1"] for q0 in q])[-n:]-delta[-n:]))
        assert np.min(f)>=0
        w1=np.minimum(Fpr+other+f,pad*(Fpr+pad*np.hypot(I,Z+f)))
        D=np.cumsum(h*(wk-w1))
        db=0.
        for row,a in zip(q,D):
            c,_,s=row["coef_fase"]
            db=0. if row["rama_beta"]=="volumen" else s*(db+h*c*a)
        bound=pad*(model.coef*(D0-D[-1])+np.hypot(model.kap*Q0,model.phase*(b0-db)))
        return dict(n_caras=n,punto=float(bound.max()),r=float(d.g.r[bound.argmax()]),
                    recorte_D=float(D[-1]),recorte_beta=db)
    Sx=np.array([r["anterior"][1] for r in hist])
    limits=PUB["ultima"]["punto"].copy()
    latest=assess(32); all_=assess(len(hist))
    limits[0]=latest["punto"]
    return dict(fraccion_Sx_final=cut[-1,1]/Sx[-1],fraccion_media_emision_Sx_32=float(sum(cut[-32:,1])/sum(Sx[-32:])),
        emisiones_banda1_con_ahorro=int((cut[:,1]>0).sum()),reduccion_E1_final=delta[-1],
        ultima32=latest,todas=all_,cinco_cotas_congeladas=limits,cierra=bool(max(limits)<=d.tube))

def study(step,march,table):
    b,t,hist=run(step,march,table)
    assert b["filas"][ext.FIRST:]==PUB["marcha"] and t==PUB["presupuestos"]
    assert b["prefijo"]==PUB["prefijo"] and len(b["filas"])==N
    assert len(hist)==63
    a=project(hist)
    print("Sx",json.dumps(a),flush=True)
    answer=dict(cribado=a,filas=hist,verificacion=ext.checks(),
                prefijo=b["prefijo"],primera_no_acreditada=b["filas"][-1])
    if a["cierra"]:
        later,_,tx=run(step,march,table,install=True)
        assert later["filas"][:START]==b["filas"][:START]
        answer.update(prefijo=later["prefijo"],primera_no_acreditada=later["filas"][-1],
                      filas_causales=later["filas"][START:],presupuestos_causales=tx)
    return answer

if __name__=="__main__":
    cont.main(study,HERE/"sx.json")
