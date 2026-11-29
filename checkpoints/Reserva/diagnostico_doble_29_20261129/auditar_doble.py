"""Libro conjunto de núcleo, energía exterior y energía localizada en s=29."""
import gzip,hashlib,json,sys
from types import SimpleNamespace
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"energia_localizada_20261129"
sys.path.insert(0,str(PRIOR))
import marchar_local as runner

q=runner.q
d,cont,old=q.d,q.cont,q.q
audit=q.q.cv.audit
NAME=["prescrita","resto","Sx","defecto_posicion","defecto_velocidad"]

def packet(name):
    rec=json.loads((PRIOR/"RECUPERACION.json").read_text())
    b=gzip.decompress(b"".join((PRIOR/f).read_bytes() for f in rec["partes"][name]))
    assert hashlib.sha256(b).hexdigest()==rec["sha256"][name+".json"]
    return b

def required(fn,target):
    if fn(0)<=target:return 0.
    if fn(1)>target:return None
    lo,hi=0.,1.
    for _ in range(52):
        mid=(lo+hi)/2
        if fn(mid)>target:lo=mid
        else:hi=mid
    return hi

def study(step,march,table):
    archive=json.loads(packet("marcha"))
    base=archive["actual"]["marcha"]["ensayo"]["resultado"]
    n=round(base["ultima"]["t"]/d.h)
    sparse={}
    six={}
    entry={}
    Eker={}
    native_advance=d.Comparison.advance
    native_assemble=audit.assemble
    prior_base,prior_n,prior_runner=audit.BASE,audit.N,audit.signed
    confidence={}
    out_file=PRIOR/"resultado.json"
    ready=out_file.exists()
    if not ready:out_file.write_bytes(packet("resultado"))

    def collect(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
        native_advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=shift_cap,feedback_cap=feedback_cap)
        r=self.rows[-1]
        pos=np.sqrt(self.op**2+op_extra)*row["pos"]
        vel=row["vel"]
        all_=np.stack([np.linalg.norm(self.shapes*best,axis=1),r["fuerza_resto"],r["cota_Sx"],
                       np.full(5,pos),np.full(5,vel)],axis=1)
        sparse[len(self.rows)-1]=(all_,r["energia"],r["volumen"],jump)
        Eker["old"]=self.E
    point_file=Path(runner.__file__).resolve()
    def profile(frame,event,value):
        code=frame.f_code
        if event=="return" and code.co_name=="point" and code.co_filename==str(point_file) and value is not None:
            v=frame.f_locals
            f=v["work"]
            j=v["j"]
            six[j]=(np.array([v["F"],v["Fb"],v["Sx"],f["pos"],f["vel"]]),f["jump"],v["E6"])
            entry[j]=np.asarray(v["entry"]).tolist()
            Eker["six"]=v["kernel"].copy()
    def relay(step,march,table,_):
        save=sys.getprofile()
        sys.setprofile(profile)
        try:out=runner.study(step,march,table)
        finally:sys.setprofile(save)
        assert json.loads(json.dumps(out,allow_nan=False))==archive
        return out["actual"]["marcha"]["ensayo"]["resultado"]

    def cap_ledger(log,raw,kernels,banks,coef):
        proven=native_assemble(log,raw,kernels,banks,coef)
        assert set(six)==set(sparse)==set(range(n))
        five,ep,xp,hopp=(np.array(v) for v in zip(*(sparse[j] for j in range(n))))
        sixth,hop6,tot6=(np.array(v) for v in zip(*(six[j] for j in range(n))))
        np.testing.assert_array_equal(hopp,hop6)
        np.testing.assert_array_equal(hopp,[r["salto"] for r in raw])
        np.testing.assert_array_equal(entry[n-1],base["filas"][-2]["punto"])
        jump=np.r_[np.cumprod(hopp[:0:-1])[::-1],1.]
        energies=five*Eker["old"][:n][::-1,:,None]*jump[:,None,None]
        localized=sixth*Eker["six"][:n][::-1,None]*jump[:,None]*q.pad
        audit.same(energies.sum(axis=(0,2)),ep[-1])
        audit.same(ep[-1],base["presupuestos"][-1]["E"])
        audit.same(localized.sum(),tot6[-1])
        assert tot6[-1]==archive["muestras"][str(n-1)]["E6"]
        e1=np.asarray([r["E1"] for r in raw])
        audit.same(e1,ep[:,1])
        shape=archive["forma"]
        _,_,forms=q.geometry()
        w=next(s[2] for s in forms if s[:2]==(shape["tope"],shape["decaimiento"]))
        oldsh=d.geometry()[0]**2
        ci,bn=shape["coef_6"],shape["coef_vecina"]
        co,margin=q.conversion(oldsh[4]+bn*oldsh[3]+ci*w,1.,ci)
        bank=old.boxes.banks()

        def outside(e4,e6,e3):
            e=ep[-1].copy()
            e[4],e[3]=e4,e3
            f1=old.boxes.env(bank,4,xp[-1],e)
            f2=co*(float(np.sqrt(np.longdouble(e4)**2+bn*np.longdouble(e3)**2+ci*np.longdouble(e6)**2))*q.pad)
            f=np.minimum(f1,f2)
            i=int(np.argmax(f))
            return float(f[i]),float(d.g.r[q.sl][i]),"localizada" if f2[i]<=f1[i] else "original",float(f1[i]),float(f2[i])
        ext0=outside(ep[-1,4],tot6[-1],ep[-1,3])
        assert ext0[0]==base["ultima"]["punto"][4]
        assert ext0[1]==archive["muestras"][str(n-1)]["r"]
        F=np.array([l["caras"] for l in log]);G=np.array([l["gamma"] for l in log])
        I,Z=np.asarray([l["trabajo"] for l in log]).T
        Fpr=np.asarray([l["F"] for l in log]); sep=np.asarray([l["no_lineal"] for l in log])
        def work(f):
            p=audit.pad
            return np.minimum(Fpr+sep+f,p*(Fpr+p*np.hypot(I,Z+f)))
        ca,cq,cb=coef
        tail=log[-1]
        def inside(f):
            delta=np.cumsum(d.h*(work(F)-work(f)))
            ph=0.
            for row,z in zip(log,delta):
                c0,_,sigma=row["coef_fase"]
                ph=0. if row["rama_beta"]=="volumen" else sigma*(ph+d.h*c0*z)
            return float(audit.pad*np.max(ca*(tail["D"]-delta[-1])+np.hypot(
                cq*tail["Q"],cb*(tail["beta"]-ph))))
        audit.same(inside(F),base["ultima"]["punto"][0])

        targets={}
        for width in (8,32,55,96,n):
            first=n-width
            delta=np.zeros((n,5))
            for i in range(first,n):
                coeffs=np.r_[np.cumprod(hopp[first+1:i+1][::-1])[::-1],1.]
                coeffs*=kernels[:i-first+1,1][::-1]
                delta[i]=coeffs@five[first:i+1,1,:]
            audit.same(delta[-1],energies[-width:,1,:].sum(axis=0))
            external=energies[-width:].sum(axis=0)
            local=localized[-width:].sum(axis=0)
            out={}
            for source in (0,1,2):
                def test_core(frac):
                    return inside(np.minimum(F,G*np.maximum(e1-frac*delta[:,source],0.)))
                def test_ext(frac):
                    return outside(ep[-1,4]-frac*external[4,source],tot6[-1]-frac*local[source],
                                   ep[-1,3]-frac*external[3,source])[0]
                t0=required(test_core,d.tube);t4=required(test_ext,d.tube)
                out[NAME[source]]=dict(recorte_nucleo=t0,recorte_exterior=t4,
                    recorte_ambos=max(t0,t4) if t0 is not None and t4 is not None else None,
                    sin_fuente=[test_core(1.),test_ext(1.)])
            targets[str(width)]=out

        isolated={}
        for name in ("E4","E6","E3"):
            keep=[ep[-1,4],tot6[-1],ep[-1,3]]
            k=int(["E4","E6","E3"].index(name))
            def test(frac):
                values=keep.copy()
                values[k]*=1-frac
                return outside(*values)[0]
            frac=required(test,d.tube)
            isolated[name]=dict(fraccion=frac,ahorro=None if frac is None else frac*keep[k],eliminacion=test(1.))
        confidence.update(entrada=entry[n-1],salto_max=float(max(hopp)),fuentes=NAME,
            E4=energies[:,4].sum(axis=0).tolist(),E6=localized.sum(axis=0).tolist(),
            E4_reciente=energies[-32:,4].sum(axis=0).tolist(),E6_reciente=localized[-32:].sum(axis=0).tolist(),
            E1=energies[:,1].sum(axis=0).tolist(),exterior=dict(control=ext0,margen_LDL=margin,
                aislados=isolated),objetivos=targets,
            emisiones=[dict(t=(j+1)*d.h,E1=five[j,1].tolist(),E4=five[j,4].tolist(),E6=sixth[j].tolist(),
                            salto=float(hopp[j])) for j in range(n)])
        return proven

    audit.BASE,audit.N,audit.signed=base,n,SimpleNamespace(study=relay)
    audit.assemble=cap_ledger
    d.Comparison.advance=collect
    try:diagnosis=audit.study(step,march,table)
    finally:
        audit.BASE,audit.N,audit.signed=prior_base,prior_n,prior_runner
        audit.assemble=native_assemble
        d.Comparison.advance=native_advance
        if not ready:out_file.unlink()
    return dict(nucleo=diagnosis,**confidence)

if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
