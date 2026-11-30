"""Compare complete local energies with identical face support and frozen history."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from types import SimpleNamespace
import gzip,hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
AUDIT=HERE.parent/"nucleo_30875_20261130"
SX=HERE.parent/"sx_proyectado_30875_20261130"
spec=spec_from_file_location("auditoria_nuclear_publicada",AUDIT/"auditar.py")
native=module_from_spec(spec);spec.loader.exec_module(native)
m,d=native.m,native.d
face=m.variant.face
J=native.END
H=native.h
P=native.P
PROFILES=((.5,.5),(.25,.25),(.35,.35),(.45,.45),(.65,.35),(.35,.65),(.20,.40),(.40,.20))
AUDIT_SHA="8b21ca788f42860b5afbd4d4a5258eb8b19128c19418ae67af276b0ca4128fe3"
SX_SHA="7ed2b9a184a6f10ac41b29084c049ecfcebe3a35c52f4e658eba33ce8597552e"

def packet(folder,sha):
    p=gzip.decompress(b"".join(f.read_bytes() for f in sorted(folder.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(p).hexdigest()==sha
    return p

def study(step,march,table):
    expected=packet(AUDIT,AUDIT_SHA)
    baseline=json.loads(expected)
    prior_sx=json.loads(packet(SX,SX_SHA))
    cls=face.cls
    orig_cap=cls.caps
    current={};tables={};series={};last={};models={}
    _,_,_,bk=face.prepare(None)
    B=bk[0]
    shapes,rates=d.geometry()
    nominal=face.core.w.copy()
    r=d.g.r
    l,h=r[B["plateau"]]
    support=np.flatnonzero(np.any(d.floor_operator()[1]!=0,axis=(1,2)))
    assert support[-1]<d.bands[1].stop
    for left,right in PROFILES:
        w=np.exp(-left*np.maximum(l-r,0.)-right*np.maximum(r-h,0.))
        f=np.sqrt(w)
        assert np.all(w[B["plateau"][0]:B["plateau"][1]+1]==1.)
        rate=face.rate(w)*face.P
        kernel=d.causal.gains(rate,np.arange(J+1))[1]*face.P
        masks=np.array([max(f[s]) for s in d.bands])*face.P
        ratio=float(max(f/shapes[1]))*face.P
        shift=float(max((f/shapes[1])[support]))*face.P
        models[left,right]=dict(w=w,f=f,masks=masks,ratio=ratio,shift=shift,rate=rate,kernel=kernel)
    np.testing.assert_array_equal(models[.5,.5]["f"],B["f"])
    assert models[.5,.5]["rate"]==B["lam"]
    def capture(self,j,radii,row,cr):
        out=orig_cap(self,j,radii,row,cr)
        if out is not None and j>=prior_sx["primer_j"]:
            current.update(j=j,cr={k:cr[k] for k in ("D","Q","beta")})
            if not tables:
                assert max(abs(face.core.w-nominal))>.001 and np.all(face.core.w[support]>0)
                current["base_w"]=face.core.w.copy()
                start=int(support[0]);mid=int(np.searchsorted(r,10.));stop=int(support[-1])+1
                for (left,right),M in models.items():
                    if left in tables:
                        cache=next(X["f"] for (a,b),X in models.items() if a==left)
                        assert np.array_equal(cache[support],M["f"][support])
                        continue
                    arr=shapes.copy()
                    arr[1]=M["f"]
                    def geometry():return arr,rates
                    proxy=SimpleNamespace(o=d.o,geometry=geometry,floor_operator=d.floor_operator,
                                          bands=(slice(start,mid),slice(mid,stop)))
                    tables[left]=face.proj.setup(proxy,face.core)
            np.testing.assert_array_equal(face.core.w,current["base_w"])
        return out
    def observe(z):
        j=z["j"]
        mem=z["mem"];cur=z["cur"];pair=z["pair"];X=z["X"];best=z["best"]
        cr=current["cr"] if current.get("j")==j else None
        emissions=[];guards=[]
        W=z["W"]
        for (left,right),M in models.items():
            force=float(np.linalg.norm(M["f"]*best))*face.P
            fb=min(cur["fuerza_resto"][1]*M["ratio"],float(np.linalg.norm(M["masks"]*mem["rem"]*X)))
            guard=None
            if pair is not None:
                cap,guard=m.variant.ext.dual(W,X**2,M["w"]*z["gain"]**2,z["u"],1)
                assert guard>=0.
                fb=min(fb,cap)
            sx=cur["cota_Sx"][1]*M["shift"]
            if cr is not None:sx=min(sx,face.proj.cap(tables[left],cr)*face.P)
            if left==right==.5:
                native.a.same(force,z["fs"])
                native.a.same(fb,z["fb"])
                sx=float(z["sh"]) if cr is None else min(z["sh"],face.proj.cap(tables[left],cr)*face.P)
            emissions.append([force,fb,float(sx),mem["pos"],mem["vel"]])
            guards.append(None if guard is None else float(guard))
        series[j]=dict(salto=mem["jump"],emisiones=emissions,margenes_duales=guards)
    src=(AUDIT/"auditar.py").read_text()
    for anchor,by in [('    def trial(self,*args,**kwargs):','        observe_transport(z)\n'),
                      ('    def screen(D,Q,B):','    observe_scales(cf,ck,cb)\n')]:
        assert src.count(anchor)==1
        src=src.replace(anchor,by+anchor)
    def scales(*coeff):last["coef"]=np.asarray(coeff).copy()
    state=dict(vars(native),__name__="cribado_transporte",observe_transport=observe,observe_scales=scales)
    exec(compile(src,str(AUDIT/"auditar.py"),"exec"),state)
    cls.caps=capture
    try:rep=state["study"](step,march,table)
    finally:cls.caps=orig_cap
    assert (json.dumps(rep,separators=(",",":"),allow_nan=False)+"\n").encode()==expected
    assert list(series)==list(range(J+1))
    led=baseline["serie"]
    F,I,Z,f,sep,orig=(np.array([x[k] for x in led]) for k in ("F","I","Z","caras","separado","directo"))
    gamma=np.array([x["gamma"] for x in led])
    emit=np.array([x["emisiones"] for x in series.values()])
    assert np.all(emit>=0) and np.isfinite(emit).all()
    jumps=np.array([x["salto"] for x in series.values()])
    envelope=np.zeros((J+1,len(PROFILES),5))
    for j in range(J+1):
        mult=np.r_[np.cumprod(jumps[j:0:-1])[::-1],1.]
        for q,M in enumerate(models.values()):
            envelope[j,q]=(M["kernel"][:j+1][::-1]*mult)@emit[:j+1,q]
    local=np.array([sum(x["energia_local"]) for x in baseline["historia"]])
    assert np.all(envelope[:,0].sum(axis=1)<=local*(1+1e-11))
    end=led[-1];cf,ck,cb=last["coef"]
    def compare(y):
        work=np.minimum(F+sep+y,P*(F+P*np.hypot(I,Z+y)))
        saved=np.cumsum(H*(orig-work))
        beta=0.
        for x,dt in zip(led,saved):
            b,_,p=x["beta_coef"]
            beta=0. if x["beta_rama"]==0 else p*(beta+H*b*dt)
        point=float(P*max(cf*(end["D"]-saved[-1])+np.hypot(ck*end["Q"],cb*(end["beta"]-beta))))
        return dict(cota=point,recorte_D=float(saved[-1]),recorte_beta=float(beta),pasaria=bool(point<=d.tube),
                    pasos_con_mejora=int(np.sum(y<f)),caras_final=float(y[-1]))
    native.a.same(compare(f)["cota"],end["punto"])
    bounds=gamma[:,None]*envelope.sum(axis=2)*face.P
    evaluated=[]
    for q,(tag,M) in enumerate(models.items()):
        a={}
        for n in (32,64,96,J+1-native.FACE_ON):
            cut=J+1-n
            y=f.copy()
            y[cut:]=np.minimum(f[cut:],bounds[cut:,q])
            a[n]=compare(y)
        evaluated.append(dict(perfil=tag,tasa=M["rate"],final=envelope[-1,q].tolist(),ventanas=a))
    merged={}
    for n in (32,64,96,J+1-native.FACE_ON):
        cut=J+1-n
        y=f.copy()
        y[cut:]=np.minimum(f[cut:],bounds[cut:].min(axis=1))
        merged[n]=compare(y)
        merged[n]["perfiles_activos"]=np.bincount(bounds[cut:].argmin(axis=1),minlength=len(PROFILES)).tolist()
    print("candidatos",[{k:x[k] for k in ("perfil","tasa")}|{"final":x["ventanas"][J+1-native.FACE_ON]} for x in evaluated],
          "combinado",merged,flush=True)
    return dict(control_sha256=AUDIT_SHA,sx_sha256=SX_SHA,prefijo=baseline["prefijo"],fila_fija=baseline["rechazo"],
                cota_original=end["punto"],comparador_previo_Sx=prior_sx["ventanas"]["96"]["cota"],meseta=[float(l),float(h)],evaluados=evaluated,
                minimos=merged,certificados_Sx=list(tables.items()),filas=list(series.values()))

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
