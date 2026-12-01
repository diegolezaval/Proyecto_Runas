"""Cota firmada intervalar de la transición, en una trayectoria auxiliar."""
import gzip,json
from itertools import product
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np

HERE=Path(__file__).resolve().parent
BLOCK=HERE.parent/"bloque_31875_20261201"
SHA="5b1a805d0a595b0862caba76a872fa89faceaad1e5138fc19ae6984657699dba"
def load(path):
    s=spec_from_file_location("bloque_base",path); o=module_from_spec(s);s.loader.exec_module(o);return o
prior=load(BLOCK/"cribar.py")
d,rec=prior.d,prior.rec
P=1+2e-11
SIGN=np.array(list(product((-1.,1.),repeat=3)))
ORTH=np.array([(1.,a,b) for a,b in product((-1.,1.),repeat=2)])
PAT=np.array([np.outer(t,s) for s in ORTH for t in SIGN])
assert PAT.shape==(32,3,3)

def gram(C,R,w):
    L=C[None,:,:,:]*PAT[:,None,:,:]+R[None,:,:,:]
    V=L*w[None,:,None,None]
    G=np.einsum("snki,snkj->snij",V,V)
    # Enclose cancellations by the absolute input scale, before discarding
    # only off-diagonal terms that can safely be dropped for v>=0.
    B=(abs(C)+R)*w[:,None,None]
    scale=np.einsum("nki,nkj->nij",B,B)
    H=np.maximum(0,G+scale[None]*(P-1))*P
    return H

def cap(H,p,X,grid):
    z=np.maximum(p,np.maximum(p.max(axis=1,keepdims=True)*1e-9,1e-45))
    Hh=np.einsum("snij,nj->sni",H,p)
    A=np.sum(Hh*p[None],axis=-1)*P
    G=(np.einsum("snij,nj->sni",H,z)/z[None])*P
    U=H.sum(axis=-1)*P
    # Each of these diagonals separately majorizes the same block.
    B=np.minimum(G.max(axis=-1),U.max(axis=-1))*P
    p2=p*p*P
    terms=[]
    for t in grid:
        assert t>=0
        r0=A*np.divide(np.maximum(0.,B-t),B,out=np.zeros_like(B),where=B>0)*P
        r1=(np.maximum(0,G-t)*p2[None]).sum(axis=-1)*P
        r2=(np.maximum(0,U-t)*p2[None]).sum(axis=-1)*P
        rr=np.minimum(np.minimum(r0,r1),r2)
        best=rr.argmax(axis=0)
        res=float(rr[best,np.arange(len(p))].sum(dtype=np.longdouble))
        total=float((np.longdouble(t)*np.longdouble(X)**2*P+np.longdouble(res))*P)
        terms.append(dict(t=float(t),cota=float(np.nextafter(np.sqrt(total),np.inf)),
                          patrones_activos=int(len(set(best.tolist())))))
    return min(terms,key=lambda x:x["cota"])

def checks():
    rng=np.random.default_rng(8118)
    out=[]
    for _ in range(24):
        C=rng.normal(size=(7,3,3));R=rng.uniform(0.,.4,size=C.shape)
        w=rng.uniform(.05,1.,7);p=rng.uniform(0.,.9,(7,3));p[0,1]=0
        X=.85
        H=gram(C,R,w)
        result=cap(H,p,X,[0.,.1,1.,3.,8.])
        for _ in range(64):
            v=p*rng.uniform(0.,1.,p.shape); v*=min(1.,X/np.linalg.norm(v))
            x=v*rng.choice([-1.,1.],v.shape)
            # Independently obtain the exact interval supremum for this x.
            residual=(abs(np.einsum("nij,nj->ni",C,x))+np.einsum("nij,nj->ni",R,abs(x)))*w[:,None]
            val=(residual*residual).sum(axis=1)
            bound=(v[None]*np.einsum("snij,nj->sni",H,v)).sum(axis=-1).max(axis=0)
            assert np.all(val<=bound+1e-15)
            assert val.sum()<=result["cota"]**2
        out.append(result["cota"])
    return len(out)*64

def work(step,march,table):
    raw=gzip.decompress((BLOCK/"resultado.json.gz").read_bytes());assert rec.sha(raw)==SHA
    old=json.loads(raw); n=checks()
    sl=d.bands[1]
    def extension(U,w,p,snorm,X,native_t,mdl=None,cell=None):
        original=prior.certificate(U,w,p,snorm,X,native_t)
        if mdl is None:return original
        _,dr=d.columnas.jac_box(mdl.centre,mdl.width+cell)
        C=d.blocks(mdl.signed)[sl]
        R=d.blocks(np.minimum(dr,mdl.rad))[sl]
        assert np.array_equal(abs(C)+R,U)
        H=gram(C,R,w)
        t=min(original,key=lambda z:z["dual"])["lambda_dual"]
        grid=np.unique(np.r_[0.,native_t,t*np.array([.75,.9,1.,1.1,1.3])])
        f=cap(H,p,X,grid)
        return original+[dict(perfil="firmado",dual=f["cota"],lambda_dual=f["t"],
                               patrones_activos=f["patrones_activos"],celdas_signo=int(np.sum((abs(C)>R).any(axis=(1,2)))))]
    def patch(text):
        a='alternatives=cert(upper[sl],w,p,snorm[sl],X,a.detail["lambda_optima"])'
        assert text.count(a)==1
        return text.replace(a,a[:-1]+',a,cell)')
    src=(BLOCK/"cribar.py").read_text()
    a='    exec(compile(src,str(DIAG/"cribar.py"),"exec"),ns)'
    assert src.count(a)==1
    src=src.replace(a,'    src=signed_patch(src)\n'+a)
    ns=dict(vars(prior),__name__="escenario_firmado",certificate=extension,signed_patch=patch)
    # Do not redefine the callback put into the private module scope.
    a='def certificate(U,w,p,snorm,X,native_t):'
    assert src.count(a)==1
    exec(compile(src.replace(a,'def certificado_no_usado(U,w,p,snorm,X,native_t):'),str(BLOCK/"cribar.py"),"exec"),ns)
    rep=ns["work"](step,march,table)
    assert rep["tramo"]==old["tramo"] and rep["n"]==old["n"] and rep["sha_diagonal"]==old["sha_diagonal"]
    signed=[]
    for a,b in zip(old["serie"],rep["serie"]):
        assert a["j"]==b["j"] and a["punto_control"]==b["punto_control"]
        assert b["punto"]<=a["punto"]+1e-15
        q=b["iteraciones"][-1]; f=next(x for x in q["formas"] if x["perfil"]=="firmado")
        plain=min([q["antes"]]+[x["dual"] for x in q["formas"] if x is not f])
        signed.append(dict(j=b["j"],control=plain,ahorro=max(0.,plain-f["dual"]),**f))
    assert len(signed)==65
    rep.update(sha_bloque=SHA,cota_bloque=old["punto"][0],pruebas_signo=n,firmado=signed)
    return rep

if __name__=="__main__":
    prior.prior.prev.prev.m.m.cont.main(work,HERE/"resultado.json")
