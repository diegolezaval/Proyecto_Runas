"""Contrafactuales de sensibilidad, sin atribución física ni cambio del control."""
import copy,gzip,json
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"adelanto_31875_20261201"
SHA="dfaeb0331def4285fdc949782c2748985f8cc3c626178222e418b8776143ce46"
PROJ_PAD=1+2e-11
# Pairs of hypothetical fractional reductions: transition norm, projection on band 1.
CASES=((0.,0.),(.05,0.),(.1,0.),(.2,0.),(.4,0.),(1.,0.),
       (0.,.05),(0.,.1),(0.,.2),(0.,.4),(0.,1.),
       (.05,.05),(.1,.1),(.2,.2))
def load(path):
    s=spec_from_file_location("adelanto_vigente",path);o=module_from_spec(s);s.loader.exec_module(o);return o
prev=load(PRIOR/"cribar.py")
d,rec=prev.d,prev.rec

def work(step,march,table):
    raw=gzip.decompress((PRIOR/"resultado.json.gz").read_bytes())
    assert rec.sha(raw)==SHA
    archive=json.loads(raw)
    pending={}
    def perturb(model,refine0,args,j,enter,cap,initial,active,baseline,current):
        assert j==prev.ON or j-1 in pending
        st=prev.KEYS
        orig=np.array([baseline[k] for k in st])
        out=[]
        for i,(t,q) in enumerate(CASES):
            a=copy.copy(model)
            incoming=enter if j==prev.ON else np.asarray(pending[j-1]["ensayos"][i]["propagada"])
            assert np.all(incoming<=enter+1e-15)
            a.D,a.Q,a.beta=incoming
            a.face_bound=lambda *_:cap
            g=a.transition_force
            pg=a.charge_source
            def transition(*z):
                val=g(*z)
                assert val>=0
                return val*(1.-t)
            def projected(*z):
                value=pg(*z)
                v=np.asarray(a.parts["proyeccion"],np.longdouble)
                assert len(v)==5 and np.all(v>=0)
                v[1]*=(1.-q)
                return min(value,float(v.sum()*PROJ_PAD))
            if t>0:a.transition_force=transition
            if q>0:a.charge_source=projected
            cr=refine0(a,*args[:-1],float(incoming[2]))
            native=np.array([cr[k] for k in st])
            reduced=np.minimum(native,np.minimum([initial[k] for k in st],[active[k] for k in st]))
            assert np.all(reduced<=current+1e-15)
            assert cr["punto"]<=baseline["punto"]+1e-15
            if not (t or q):
                assert cr["punto"]==baseline["punto"] and np.array_equal(native,orig)
                assert np.array_equal(reduced,current)
            out.append(dict(cortes=[t,q],entrada=incoming.tolist(),salida=native.tolist(),
                            propagada=reduced.tolist(),punto=float(cr["punto"]),dq=float(cr["dq"]),
                            trabajo_total=list(map(float,[cr["trabajo_conjunto"][k] for k in ("interior","transicion","caras","conjunto")])),
                            proyeccion1=float(a.parts["proyeccion"][1])))
        pending[j]=dict(j=j,cara=cap,ensayos=out)
    src=(PRIOR/"cribar.py").read_text()
    a='        original=ledger(self,active,bounds[0],args)'
    src=prev.base.prior.replace(src,a,'        contrastar(self,refine0,args,j,enter,cap,initial,active,trial,candidate)\n'+a)
    ns=dict(vars(prev),__name__="sensibilidad_31875",contrastar=perturb)
    exec(compile(src,str(PRIOR/"cribar.py"),"exec"),ns)
    original=ns["work"](step,march,table)
    assert rec.sha(rec.serialize(original))==SHA
    logs=list(pending.values())
    assert len(logs)==len(archive["serie"])
    assert all(a["j"]==b["j"] and a["cara"]==b["aplicada"] for a,b in zip(logs,archive["serie"]))
    results=[]
    old=archive["historia_fija"]["punto"][0];limit=d.tube
    for k,case in enumerate(CASES):
        z=logs[-1]["ensayos"][k];assert z["cortes"]==list(case)
        results.append(dict(cortes=list(case),punto=z["punto"],D_Q_beta=z["salida"],recorte=old-z["punto"],
                            bajo_limite=z["punto"]<=limit))
    for group in ((0,1,2,3,4,5),(0,6,7,8,9,10),(0,11,12,13)):
        assert all(results[a]["punto"]>=results[b]["punto"] for a,b in zip(group,group[1:]))
    assert results[0]["punto"]==old
    return dict(sha_adelanto=SHA,tramo_causal=archive["prefijo"],s=archive["s"],control=old,radio=limit,
                exterior=archive["historia_fija"]["punto"][4],resultado=results,serie=logs,
                ajustes_certificados=False,cambio_instalado=False,piloto=False)

if __name__=="__main__":
    prev.prev.m.m.cont.main(work,HERE/"resultado.json")
