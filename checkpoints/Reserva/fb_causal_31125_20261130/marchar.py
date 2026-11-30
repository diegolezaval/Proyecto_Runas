"""Causally install only the independently screened feedback certificate."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"exterior_31_causal_20261130"
GATE=HERE.parent/"dual_31125_20261130"
B_SHA="3224c8b1e73ddf2a1ca8f7a1728535c429165a166080c17c907d10204c00e120"
G_SHA="3f021e0b4a518f2764bf05157bbeea36040e1217cc5bd2b9d50c46ad6dbad769"
ACT=241
spec=spec_from_file_location("exterior31_causal_publicado",BASE/"marchar.py")
base=module_from_spec(spec);spec.loader.exec_module(base)
m,d=base.m,base.d

def packet(folder,check):
    raw=gzip.decompress(b"".join(p.read_bytes() for p in sorted(folder.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(raw).hexdigest()==check
    return json.loads(raw)

def study(step,march,table):
    archived=packet(BASE,B_SHA)
    old=archived["causal"]
    screen=packet(GATE,G_SHA)
    assert old["prefijo"]==31. and screen["ventanas"]["8"]["FB"]["pasa"]
    assert screen["ventanas"]["8"]["Sx"]["fraccion_ponderada_recortada"]==0.
    assert len(old["filas"])-8==ACT and old["rechazo"]["fila"]==screen["fila_fija"]
    def improve(z,w,current):
        W=z["W"];b=z["X"]**2;c=w*z["gain"]**2;u=z["u"]
        ids=(c>0)&(u>0)
        if not np.any(ids):return 0.,dict(previa=float(current),cota=0.,margen=0.,aplicada=0.)
        W,c,u=W[:,ids],c[ids],u[ids]
        div=np.maximum(b,1e-300);obj=c*u;scale=obj.max()
        fit=linprog(-obj/scale,A_ub=(W*u)/div[:,None],b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
        if not fit.success:return current,dict(previa=float(current),cota=None,margen=None,aplicada=float(current))
        lam=np.maximum(0.,-fit.ineqlin.marginals)*(scale/div)
        value,margin=m.variant.ext.evaluate_dual(W,b,c,u,lam)
        assert margin>=0 and value>=0 and np.isfinite(value)
        applied=min(current,value)
        return applied,dict(previa=float(current),cota=value,margen=margin,aplicada=float(applied),multiplicadores=lam.tolist())

    def modify_faces(src):
        k='        guard=None\n        if pair is not None:'
        assert src.count(k)==1
        src=src.replace(k,'        extra=None\n'+k)
        k='            fb=min(fb,cap)\n        sx='
        assert src.count(k)==1
        src=src.replace(k,'            fb=min(fb,cap)\n            if j>=FB_ON:fb,extra=certify_FB(z,w,fb)\n        sx=')
        k='    def use(self,mem,base):'
        assert src.count(k)==1
        return src.replace(k,'        if extra is not None:mem["tr025"]["FB_certificado"]=extra\n'+k)
    src=(BASE/"marchar.py").read_text()
    k='    src=(CTRL/"marchar.py").read_text()'
    assert src.count(k)==1
    src=src.replace(k,'    src=modify_faces((CTRL/"marchar.py").read_text())')
    k='propose_far31=propose,combine_far31=combine,record_far31=record)'
    assert src.count(k)==1
    src=src.replace(k,k[:-1]+',FB_ON=FB_ON,certify_FB=certify_FB)')
    start=src.index('    assert c["filas"][:ON]')
    stop=src.index('    assert len(rows)==len(c["filas"])',start)
    modified=src[start:stop].replace("[:ON]","[:FB_ON]").replace("[ON]","[FB_ON]")
    src=src[:start]+modified+src[stop:]
    k='filas_sin_cambios=ON,'
    assert src.count(k)==1
    src=src.replace(k,'filas_sin_cambios=FB_ON,')
    ns=dict(vars(base),__name__="reproduccion_dual_local",FB_ON=ACT,modify_faces=modify_faces,certify_FB=improve)
    exec(compile(src,str(BASE/"marchar.py"),"exec"),ns)
    result=ns["study"](step,march,table)
    c=result["causal"]
    f=result["transporte025"]
    assert all(c[k][:ACT]==old[k][:ACT] for k in ("filas","detalles"))
    assert c["E8"]["serie"][:ACT]==old["E8"]["serie"][:ACT]
    assert f["filas"][:ACT]==archived["transporte025"]["filas"][:ACT]
    assert result["exterior31"]["serie"][:ACT]==archived["exterior31"]["serie"][:ACT]
    assert all("FB_certificado" not in t for t in f["filas"][:ACT])
    assert c["filas"][ACT]["entrada"]==old["filas"][ACT]["entrada"]
    first=next(x for x in screen["certificados"] if x["j"]==ACT)
    assert c["filas"][ACT]["radios"]==old["filas"][ACT]["radios"]
    observed=f["filas"][ACT]["FB_certificado"]
    np.testing.assert_allclose(observed["cota"],first["FB"]["cota"],rtol=7e-13,atol=2e-23)
    for j,(a,b) in enumerate(zip(f["filas"],c["filas"])):
        assert a["aceptado"]==b["aceptado"]
        if "FB_certificado" in a:
            g=a["FB_certificado"]
            assert j>=ACT and g["aplicada"]==a["fuentes"][1] and g["aplicada"]<=g["previa"]
    accepted=sum(r["aceptado"] for r in c["filas"])
    assert accepted==f["confirmadas"] and accepted*d.h==c["prefijo"]
    print("dual local",ACT,"prefijo",c["prefijo"],"archivo del rechazo",c["rechazo"],flush=True)
    result["FB_causal"]=dict(activacion=ACT,filas_previas_identicas=ACT,congelado=screen["ventanas"]["8"]["FB"],
                             primer_certificado=observed,confirmadas=accepted)
    return result

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
