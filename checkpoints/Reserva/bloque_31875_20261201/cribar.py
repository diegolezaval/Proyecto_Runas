"""Techo certificado del residuo dual, conservando el bloque 3×3 por celda."""
import gzip,json
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np
from itertools import product
HERE=Path(__file__).resolve().parent
DIAG=HERE.parent/"diagonal_31875_20261201"
SHA="7c6bc7c29102f9b498dfb42c54e0a5d1fafd14d7b9988fffc0e239554ab98f09"
def load(path):
    s=spec_from_file_location("diagonal_publicada",path);o=module_from_spec(s);s.loader.exec_module(o);return o
prior=load(DIAG/"cribar.py")
d,rec,LD,P=prior.d,prior.rec,prior.LD,prior.P

def block(H,p,t):
    # A coupled, feasible point is only a profile generator and a lower witness.
    # Each coordinate maximizes the one-dimensional quadratic with the others fixed.
    v=p.copy()
    for _ in range(16):
        for i in range(3):
            cross=sum(H[:,i,k]*v[:,k] for k in range(3) if k!=i)
            denom=t-H[:,i,i]
            v[:,i]=np.minimum(p[:,i],np.divide(cross,denom,out=p[:,i].copy(),where=denom>0))
    assert np.all(v>=0) and np.all(v<=p)
    floor=np.maximum(p.max(axis=1,keepdims=True)*LD("1e-12"),LD("1e-50"))
    z=np.maximum(v,floor)
    # Tilt Z away from zero only for the proof, not for the witness.
    g=np.einsum("nij,nj->ni",H,z)/z*P
    q=(p*p)*P
    roof=np.sum(np.maximum(0,g-t)*q,axis=1)*P
    pos=(v*np.einsum("nij,nj->ni",H,v)).sum(axis=1)
    neg=t*(v*v).sum(axis=1)
    witness=np.maximum(0.,pos-neg-(pos+neg)*(P-1))
    # Independent alternative: shift each subbox and retain the off-diagonal
    # linear terms 2(Hl)_i. The width is proportional to p in this split.
    width=p/2
    g2=np.einsum("nij,nj->ni",H,np.maximum(width,floor))/np.maximum(width,floor)*P
    curvature=g2-t
    gridroof=np.zeros(len(H),dtype=LD)
    for bits in product((0,1),repeat=3):
        low=width*np.array(bits,dtype=LD)
        hlow=np.einsum("nij,nj->ni",H,low)
        constpos=(low*hlow).sum(axis=1); constneg=t*(low*low).sum(axis=1)
        lin=2*(hlow-t*low)
        end=curvature*width*width+lin*width
        ac=np.maximum(0,end)
        # Concave segment maximum occurs at vertex if it lies in the box.
        peak=np.divide(-lin,2*curvature,out=np.zeros_like(lin),where=curvature<0)
        valid=(curvature<0)&(peak>0)&(peak<width)
        at_peak=curvature*peak*peak+lin*peak
        ac=np.where(valid,np.maximum(ac,at_peak),ac)
        scale=constpos+constneg+((g2+t)*width*width+2*(hlow+t*low)*width).sum(axis=1)
        candidate=(constpos-constneg)+ac.sum(axis=1)+scale*(P-1)
        gridroof=np.maximum(gridroof,candidate)
    roof=np.minimum(roof,gridroof)
    assert np.all(roof>=witness)
    return roof,witness,int(np.count_nonzero(gridroof<np.sum(np.maximum(0,g-t)*q,axis=1)*P))

def checks():
    rng=np.random.default_rng(31875)
    count=0
    for _ in range(18):
        V=rng.uniform(0.,2.,(7,3,3)).astype(LD)
        H=np.einsum("nki,nkj->nij",V,V)
        p=rng.uniform(.0,2.,(7,3)).astype(LD)
        p[0,1]=0
        t=LD(rng.uniform(0.,23.))
        roof,lower,_=block(H,p,t)
        for a,b,c in product(np.linspace(0.,1.,9,dtype=LD),repeat=3):
            v=p*np.array([a,b,c],LD)
            exact=(v*np.einsum("nij,nj->ni",H,v)).sum(axis=1)-t*(v*v).sum(axis=1)
            assert np.all(exact<=roof+LD("1e-17"))
            count+=len(H)
        assert np.all(lower<=roof)
    return count

def certificate(U,w,p,snorm,X,native_t):
    old=prior.cert(U,w,p,snorm,X,native_t)
    chosen=min(old,key=lambda r:r["dual"])
    if chosen["dual"]==0:return old
    V=U.astype(LD)*w.astype(LD)[:,None,None]
    p=np.asarray(p,LD)
    H=np.einsum("nki,nkj->nij",V,V)*P
    A=(np.einsum("nij,nj->ni",V,p)**2).sum(axis=1)*P
    B=(w.astype(LD)*snorm.astype(LD))**2*P
    t0=LD(chosen["lambda_dual"])
    tlist=np.unique(np.r_[LD(native_t),t0*np.array([.8,.9,1.,1.08,1.20],LD)])
    opts=[]
    for t in tlist:
        assert t>=0
        local,witness,cnt=block(H,p,t)
        cell=prior.dual_cell(A,B,X,t)*P
        roof=np.minimum(local,cell)
        # Witness is diagnostic for the block objective with rounded H; the
        # proof uses only positive residual ceilings and the global budget.
        valid=np.clip(witness,0,roof)
        val=(t*(LD(X)**2*P)+roof.sum(dtype=LD))*P
        opts.append(dict(perfil="bloque_3x3",dual=float(np.nextafter(float(np.sqrt(val)),np.inf)),
                         lambda_dual=float(t),celdas_bloque=int(np.sum(local<cell)),celdas_subcaja=cnt,
                         holgura_residuo_rel=float((roof-valid).sum(dtype=LD)/max(roof.sum(dtype=LD),LD("1e-80")))))
    return old+[min(opts,key=lambda r:r["dual"])]

def work(step,march,table):
    raw=gzip.decompress((DIAG/"resultado.json.gz").read_bytes()); assert rec.sha(raw)==SHA
    old=json.loads(raw)
    n=checks()
    # Copy the module scope, not the disk file or historical solver.
    ns=dict(vars(prior),__name__="bloque_acoplado",cert=certificate)
    src=(DIAG/"cribar.py").read_text()
    a='def cert(U,w,p,snorm,X,native_t):'
    assert src.count(a)==1; src=src.replace(a,'def diagonal_no_reemplazada(U,w,p,snorm,X,native_t):')
    exec(compile(src,str(DIAG/"cribar.py"),"exec"),ns)
    result=ns["work"](step,march,table)
    assert old["tramo"]==result["tramo"] and old["n"]==result["n"]
    assert len(old["serie"])==len(result["serie"])
    improved=[]
    for a,b in zip(old["serie"],result["serie"]):
        assert a["j"]==b["j"] and a["punto_control"]==b["punto_control"]
        assert b["punto"]<=a["punto"]+1e-15
        final=b["iteraciones"][-1]; forms=final["formas"]
        for f in forms:
            if f["perfil"]=="bloque_3x3":improved.append(dict(j=b["j"],gana=f["dual"]<min([final["antes"]]+[s["dual"] for s in forms if s is not f]),**f))
    result.update(sha_diagonal=SHA,cota_diagonal=old["punto"][0],pruebas_bloque=n,bloques=improved)
    return result

if __name__=="__main__":
    prior.prev.prev.m.m.cont.main(work,HERE/"resultado.json")
