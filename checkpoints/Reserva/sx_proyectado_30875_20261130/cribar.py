"""Certify a directly weighted Sx projection on the untouched nuclear replay."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from types import SimpleNamespace
import gzip,hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
AUDIT=HERE.parent/"nucleo_30875_20261130"
spec=spec_from_file_location("auditoria_nuclear_publicada",AUDIT/"auditar.py")
native=module_from_spec(spec);spec.loader.exec_module(native)
m,d=native.m,native.d
face=m.variant.face
J=native.END
H=native.h
P=native.P
START=J+1-96
SHA="8b21ca788f42860b5afbd4d4a5258eb8b19128c19418ae67af276b0ca4128fe3"

def study(step,march,table):
    expected=gzip.decompress(b"".join(f.read_bytes() for f in sorted(AUDIT.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(expected).hexdigest()==SHA
    baseline=json.loads(expected)
    cls=face.cls
    cap0=cls.caps
    current={};tables={};series={};last={"per_row":{}}
    _,_,_,bk=face.prepare(None)
    B=bk[0]
    shapes=d.geometry()[0]
    nominal=face.core.w.copy()
    def capture(self,j,radii,row,cr):
        out=cap0(self,j,radii,row,cr)
        if out is not None and j>=START:
            current.update(j=j,cr={k:cr[k] for k in ("D","Q","beta")})
            if not tables:
                assert max(abs(face.core.w-nominal))>.001
                _,signed,_,_=d.floor_operator()
                mask=np.flatnonzero(np.any(signed!=0,axis=(1,2)))
                assert mask[0]>=0 and mask[-1]<d.bands[1].stop
                assert max(abs(B["f"][B["plateau"][0]:B["plateau"][1]+1]-1.))==0.
                assert np.all(face.core.w[mask]>0)
                weighted=shapes.copy()
                weighted[1]=B["f"]
                def geometry():return weighted,d.geometry()[1]
                first=int(mask[0]);stop=int(mask[-1])+1
                for r in (5.,8.,10.,11.):
                    mid=int(np.searchsorted(d.g.r,r))
                    assert first<mid<stop
                    proxy=SimpleNamespace(o=d.o,geometry=geometry,floor_operator=d.floor_operator,
                              bands=(slice(first,mid),slice(mid,stop)))
                    cert=face.proj.setup(proxy,face.core)
                    assert all(x["n_celdas"]>0 and x["amplitud"][0]>0 and x["fase"][0]>0 for x in cert)
                    tables[r]=cert
        return out
    def observe(z):
        j=z["j"]
        last["per_row"][j]=np.asarray(z["weights"]).copy()
        if j==J:
            last.update(weights=np.asarray(z["weights"]).copy(),face_kernel=np.asarray(z["kernel"]).copy())
        if j<START:
            series[j]=dict(viejo=float(z["sh"]),nuevo=float(z["sh"]))
            return
        assert current["j"]==j and z["B"]["tag"]==B["tag"] and np.array_equal(z["B"]["f"],B["f"])
        cr=current["cr"]
        weighted=[float(face.proj.cap(x,cr)*face.P) for x in tables.values()]
        assert all(np.isfinite(weighted)) and min(weighted)>0
        series[j]=dict(viejo=float(z["sh"]),nuevo=float(min(z["sh"],min(weighted))),
                       candidatos=weighted,nucleo=cr)
    src=(AUDIT/"auditar.py").read_text()
    # The narrow hook is immediately after construction of the archived local
    # source. Its pulse is never fed back into the solver.
    anchor='    def trial(self,*args,**kwargs):'
    assert src.count(anchor)==1
    src=src.replace(anchor,'        observe_projection(z)\n'+anchor)
    # Retrieve the exact point coefficients from the reconstructed audit.
    anchor='    def screen(D,Q,B):'
    assert src.count(anchor)==1
    src=src.replace(anchor,'    observe_scales(cf,ck,cb)\n'+anchor)
    def scales(*coeff):last["coef"]=np.asarray(coeff).copy()
    state=dict(vars(native),__name__="cribado_Sx",observe_projection=observe,observe_scales=scales)
    exec(compile(src,str(AUDIT/"auditar.py"),"exec"),state)
    cls.caps=capture
    try:rep=state["study"](step,march,table)
    finally:cls.caps=cap0
    assert (json.dumps(rep,separators=(",",":"),allow_nan=False)+"\n").encode()==expected
    assert list(series)==list(range(J+1))
    led=baseline["serie"]
    F,I,Z,f,sep,orig=(np.array([r[k] for r in led]) for k in ("F","I","Z","caras","separado","directo"))
    gamma=np.array([r["gamma"] for r in led])
    incumbent=np.array([r["caras_previas"] for r in led])
    local=np.array([sum(r["energia_local"]) for r in baseline["historia"]])
    assert np.all(gamma==gamma[-1])
    end=led[-1];cf,ck,cb=last["coef"]
    def compare(y):
        work=np.minimum(F+sep+y,P*(F+P*np.hypot(I,Z+y)))
        saved=np.cumsum(H*(orig-work))
        beta=0.
        for r,dt in zip(led,saved):
            b,_,p=r["beta_coef"]
            beta=0. if r["beta_rama"]==0 else p*(beta+H*b*dt)
        point=float(P*max(cf*(end["D"]-saved[-1])+np.hypot(ck*end["Q"],cb*(end["beta"]-beta))))
        return point,float(saved[-1]),float(beta)
    native.a.same(compare(f)[0],end["punto"])
    delta=np.array([r["viejo"]-r["nuevo"] for r in series.values()])
    sx=np.array([r["viejo"] for r in series.values()])
    answers={}
    for n in (16,32,64,96):
        begin=J+1-n
        improvement=np.zeros(J+1)
        for j in range(begin,J+1):
            kj=last["per_row"][j][begin:j+1]
            improvement[j]=kj@delta[begin:j+1]
        newer=f.copy()
        newer[begin:]=np.minimum(incumbent[begin:],gamma[begin:]*(local[begin:]-improvement[begin:])*face.P)
        assert np.all(newer<=f*(1+1e-12))
        ans=compare(newer)
        answers[n]=dict(cota=ans[0],recorte_D=ans[1],recorte_beta=ans[2],pasaria=bool(ans[0]<=d.tube),
                        recorte_Sx_ponderado=float(last["weights"][-n:]@delta[-n:]/(last["weights"][-n:]@sx[-n:])),
                        pasos_con_mejora=int(np.sum(delta[-n:]>0)),recorte_caras=1.-float(newer[-1]/f[-1]))
    print("proyeccion",answers,flush=True)
    return dict(control_sha256=SHA,prefijo=baseline["prefijo"],fila_fija=baseline["rechazo"],
                cota_original=end["punto"],primer_j=START,cortes=list(tables),
                certificados=list(tables.values()),ventanas=answers,filas=list(series.values()))

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
