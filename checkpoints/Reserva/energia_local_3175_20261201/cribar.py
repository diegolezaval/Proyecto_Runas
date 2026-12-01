"""Independent localized-energy observer at the first rejected slab, s=31.75."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"doble_3175_20261201"
OVER=HERE.parent/"solapamiento_3175_20261201"
PREV_SHA="c48470ffdb2c8f34ed39274585ea05ee81689d52ed17bbcd04df1a34b24f1c06"
OVER_SHA="ab58544335b9c6e2b1119c4047dbe526885fcb72491b50e5ce5cffaed8ba6f96"
J=253
P=1+2e-12
PROFILES=((90.,94.,.15),(88.,96.,.15),(85.,99.,.15),(90.,94.,.25),(88.,96.,.25),(85.,99.,.25))
sp=spec_from_file_location("control",PREV/"cribar.py")
old=module_from_spec(sp);sp.loader.exec_module(old)

def packet(path,sha):
    a=gzip.decompress(b"".join(p.read_bytes() for p in sorted(path.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(a).hexdigest()==sha,(path,hashlib.sha256(a).hexdigest())
    return json.loads(a)

def work(step,march,table):
    over=packet(OVER,OVER_SHA)
    m,d=old.m,old.d
    r=d.g.r
    geom=d.geometry()[0]
    support=d.floor_operator()[2].max(axis=1)>0
    bands=d.bands
    models=[]
    for l,h,p in PROFILES:
        w=np.exp(-p*np.maximum.reduce([l-r,r-h,0*r]))
        root=np.sqrt(w)
        relative=root[None,:]/geom
        edge=d.loc.face[:-1]*np.diff(w)**2/(w[:-1]+w[1:])
        rate=float(.5*np.sqrt(max((np.r_[edge,0]+np.r_[0,edge])/(d.g.w*w)))*m.variant.P)
        models.append(dict(w=w,root=root,ratio=np.max(relative,axis=1)*P,
          sx=np.max(relative[:,support],axis=1)*P,masks=np.array([max(root[b]) for b in bands])*P,
          rate=rate,ker=d.causal.gains(rate,np.arange(J+1))[1]))
    sample={}
    extra={}
    def capture(z):
        j=z["j"]
        mem=z["mem"];cur=z["cur"];rem=mem["rem"];X=z["X"]
        assert j<=J
        out=[]
        for v in models:
            F=float(np.linalg.norm(v["root"]*z["best"])*m.variant.P)
            fb=float(min(cur["fuerza_resto"][4]*v["ratio"][4],z["chosen"][0]*v["ratio"][4],
                    np.linalg.norm(v["masks"]*rem*X)*m.variant.P))
            sx=float(min(cur["cota_Sx"][4]*v["sx"][4],cur["cota_Sx"][3]*v["sx"][3]))
            out.append([F,fb,sx,float(mem["pos"]),float(mem["vel"])])
        assert np.all(np.array(out)>=0.)
        sample[j]=dict(salto=float(mem["jump"]),fuentes=out)
    def finish(f):
        assert list(sample)==list(range(J+1)) and f["f"]["c"]["prefijo"]==31.625
        middle=f["middle"]
        base=(f["env"].copy())
        for a in f["tests"]:
            v,g=f["calc"](a["collar"],a["alpha"],a["lam"])
            assert g==a["margen_LDL"]
            base=np.minimum(base,v)
        assert float(base.max())==over["banda_media"]["cota"]
        sl=bands[3];rr=r[sl]
        old_bad=base>f["radios"][3]
        assert int(np.count_nonzero(old_bad))==58
        raw=f["f"]["arc"]["seguimiento"][str(J)]
        e2,e3=map(np.longdouble,(raw["E2"],raw["E3"]))
        # Use the exact same potential floor and independent LDL/LU guard as the middle-band control.
        path=HERE.parent/"cota_exterior_20261128"/"formas.py"
        s=path.read_text()
        s=old.replace(s,'def coefficient(band,extend,lam,alpha=0):','def coefficient(band,extend,lam,alpha=0,beta=0,local=None,gamma=1):')
        s=old.replace(s,'k=weights[band,cut]+np.longdouble(alpha)*weights[3 if band==4 else 4,cut]',
             'k=np.longdouble(gamma)*weights[band,cut]+np.longdouble(alpha)*weights[2,cut]+np.longdouble(beta)*local[cut]')
        ns=dict(vars(middle.formas),__name__="forma_local")
        exec(compile(s,str(path),"exec"),ns)
        assert ns["ext"] is middle.formas.ext
        coef=ns["coefficient"]
        jumps=np.array([v["salto"] for v in sample.values()])
        jm=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]*m.P
        src=np.array([q["fuentes"] for q in sample.values()],dtype=float)
        assert src.shape==(J+1,len(models),5)
        assert np.all(jm>0)
        assert np.array_equal(jumps,np.array([q["salto"] for q in f["tr"]]))
        energy=np.array([float((v["ker"][::-1]*jm)@src[:,i].sum(axis=1)) for i,v in enumerate(models)])
        trials=[]
        env=base.copy()
        index=np.full(len(rr),-1,dtype=int)
        for i,v in enumerate(models):
            E9=np.longdouble(energy[i])
            for n in (80,320):
                for gamma,alpha,beta in [(0.,0.,1.),(1.,0.,1.),(1.,0.,16.)]+[(1.,a,b) for a in (32768.,131072.,262144.) for b in (.25,1.,4.,16.)]:
                    c,margin=coef(3,n,0.,alpha,beta,v["w"],gamma)
                    val=c*float(np.sqrt(gamma*e3**2+alpha*e2**2+beta*E9**2))*middle.P
                    improves=val<env
                    env[improves]=val[improves];index[improves]=len(trials)
                    bound=np.minimum(base,val)
                    a=int(np.argmax(bound));b=int(np.argmax(val[old_bad]))
                    trials.append(dict(perfil=i,collar=n,E3=gamma,E2=alpha,E9=beta,margen_LDL=margin,
                       cota=float(bound[a]),r=float(rr[a]),cota_local=float(val[old_bad][b]),
                       celdas_resueltas=int(np.count_nonzero(old_bad&(val<=f["radios"][3])))))
        i=int(env.argmax())
        pt=np.asarray(over["resultado"]["punto"]);pt[3]=env[i]
        gap=f["radios"]-np.maximum(pt,f["entry"])
        extra.update(energia=[dict(perfil=list(p),tasa=v["rate"],E9=float(e)) for p,v,e in zip(PROFILES,models,energy)],
           piso=float(ns["ext"].floor),envolvente=dict(antes=float(base.max()),cota=float(env[i]),r=float(rr[i]),
           celdas_fuera_antes=int(old_bad.sum()),celdas_fuera=int(np.count_nonzero(env>f["radios"][3])),
           mejora=int(np.count_nonzero(env<base)),forma_activa=int(index[i]),n_activas=len(set(index)-{-1})),
           formas=trials,resultado=dict(punto=pt.tolist(),margen=gap.tolist(),pasa=bool(np.all(gap>=0.))))
    s=(PREV/"cribar.py").read_text()
    s=old.replace(s,'        if j is None or j<J+1-96 or z.get("pair") is None:return',
       '        if isinstance(arg,type(None)) and j is not None: capture_local(z)\n        if j is None or j<J+1-96 or z.get("pair") is None:return')
    s=old.replace(s,'        n=min(nuclear,key=lambda z:z["cota"])',
       '        finish_local({**globals(),**locals()})\n        n=min(nuclear,key=lambda z:z["cota"])')
    ns=dict(vars(old),__name__="cribado_localizado",capture_local=capture,finish_local=finish)
    exec(compile(s,str(PREV/"cribar.py"),"exec"),ns)
    reference=ns["work"](step,march,table)
    raw=(json.dumps(reference,separators=(",",":"),allow_nan=False)+"\n").encode()
    assert hashlib.sha256(raw).hexdigest()==PREV_SHA
    print("Cribado local",extra["envolvente"],extra["resultado"],flush=True)
    return dict(control_sha256=PREV_SHA,solapamiento_sha256=OVER_SHA,prefijo=reference["prefijo"],
          filas=reference["filas"],selector=reference["selector"],emisiones=sample,**extra)

if __name__=="__main__":
    old.m.m.cont.main(work,HERE/"resultado.json")
