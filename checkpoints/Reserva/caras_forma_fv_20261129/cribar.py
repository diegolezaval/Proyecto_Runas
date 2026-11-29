"""Full signed FV restriction of the archived face commutator, fixed history."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
from importlib.util import spec_from_file_location, module_from_spec

import numpy as np
from scipy.linalg import cholesky_banded
from scipy.sparse import bsr_matrix, diags, eye, kron
from scipy.sparse.linalg import eigsh, splu, LinearOperator

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent/"gram_hombro_29_20261129"
spec=spec_from_file_location("gram29_archivado",PARENT/"cribar.py")
prior=module_from_spec(spec)
spec.loader.exec_module(prior)

ref, d, audit, cont, core = prior.ref, prior.d, prior.audit, prior.cont, prior.core
P=1+2e-10


def cert(K,A,block):
    n=K.shape[0]
    w=2*block
    reserve=5e-9
    I=eye(n,format="csc")
    def factor(ga,r):
        M=ga**2*K-A-r*I
        L=np.zeros((w+1,n))
        for i in range(w+1):
            L[i,:n-i]=M.diagonal(-i)
        return cholesky_banded(L,lower=True),M
    lo,hi=0.,1.
    for _ in range(40):
        m=(hi+lo)/2
        try:factor(m,0.)
        except np.linalg.LinAlgError:lo=m
        else:hi=m
    ga=hi*1.00001
    arr,M=factor(ga,reserve)
    L=diags([arr[i,:n-i] for i in range(w+1)],-np.arange(w+1),shape=(n,n),format="csc")
    err=float(abs(M-L@L.T).sum(axis=1).max())
    rnd=float(128*np.finfo(float).eps*(1+abs(ga**2*K).sum(axis=1).max()+abs(A).sum(axis=1).max()))
    margin=reserve-err-rnd
    assert margin>0
    inv=splu(K.tocsc())
    _,v=eigsh(A,k=1,M=K,Minv=LinearOperator(K.shape,matvec=inv.solve),which="LA",tol=1e-10,
              v0=np.sin(.734*np.arange(n))+np.cos(.12345*np.arange(n)))
    v=v[:,0]
    ak,kq=float(v@(A@v)),float(v@(K@v))
    assert min(ak,kq)>0
    witness=float(np.sqrt(ak/kq)/P)
    assert 0<witness<=ga and ga/witness < 1.00003
    return dict(gamma=ga,testigo=witness,margen=margin,residuo=err,redondeo=rnd,
                reserva=reserve,insumos=n,banda=w)


def geometria():
    cv=prior.CV
    v=cv.v
    old=v.change_window(1.,.10)[0]
    prof=json.loads((cv.HERE/"perfil.json").read_text())
    window=old.copy()
    window[prof["indices"]]=prof["ventana"]
    W=diags(window)
    C=(core.o.T@W-W@core.o.T).tocsc()
    rows,cols=C.nonzero()
    for new,base in zip(C.nonzero(),core.comm.nonzero(),strict=True):np.testing.assert_array_equal(new,base)
    reach=(int(min(cols)),int(max(cols))+1)
    valid1=d.geometry()[0][1]==1.
    V,S,*_=d.floor_operator()
    B=(V+S+(V+S).transpose(0,2,1))/2
    # Pad the actual symmetric cell matrix downward before asserting ranges.
    delta=2e-10*np.maximum(1.,np.max(np.sum(abs(V)+abs(S),axis=2),axis=1))
    exact=B-delta[:,None,None]*np.eye(3)[None,:,:]
    floor=np.linalg.eigvalsh(exact)[:,0]-2e-10
    assert np.min(floor[valid1])>.16, np.min(floor[valid1])
    out={}
    for label,buf,kind in (("control",0,"uniforme"),("piso_local",0,"local"),
                           ("piso_local_y_caras",1,"local"),("matriz_y_caras",1,"matriz"),
                           ("matriz_meseta_completa",None,"matriz")):
        if buf is None:
            p=np.flatnonzero(valid1)
            lo,hi=int(p.min()),int(p.max())+1
        else:
            lo,hi=reach[0]-buf,reach[1]+buf
        p=np.arange(lo,hi)
        assert np.all(valid1[p])
        n=len(p)
        face=4*np.pi*d.loc.face[p[:-1]]
        sw=d.o.sw[p]
        G=diags([-np.sqrt(face)/sw[:-1],np.sqrt(face)/sw[1:]],[0,1],shape=(n-1,n))
        T=core.o.T[p][:,p]
        assert np.max(abs((G.T@G).diagonal(1)-T.diagonal(1)))<1e-9
        assert np.max(abs(G@sw))<1e-9
        Cp=C[np.unique(rows)][:,p].tocsc()
        assert Cp.nnz == C.nnz
        A=Cp.T@Cp
        if kind=="matriz":
            # FV faces act identically on the three canonical coordinates.
            M=bsr_matrix((exact[p],np.arange(n),np.arange(n+1)),shape=(3*n,3*n)).tocsc()
            K=kron(G.T@G,np.eye(3),format="csc")+M
            A=kron(A,np.eye(3),format="csc")
            b=3
        else:
            f=np.full(n,.17-1e-10) if kind=="uniforme" else floor[p]
            if kind=="uniforme":
                assert np.min(np.linalg.eigvalsh(B[p])[:,0])>f[0]
            K=G.T@G+diags(f)
            b=1
        out[label]=dict(cert(K.tocsc(),A.tocsc(),b),radio=d.g.r[p[[0,-1]]].tolist(),
                        celdas=n,piso_min=float(min(floor[p])),piso_max=float(max(floor[p])))
    assert abs(out["control"]["gamma"]-prof["metrica"]["gamma"])<1e-10
    return out


def study(step,march,table):
    certs=geometria()
    control=json.loads((PARENT/"RECUPERACION.json").read_text())
    data=gzip.decompress(b"".join((PARENT/f).read_bytes() for f in control["partes"]))
    assert hashlib.sha256(data).hexdigest()==control["sha256"]["resultado.json"]
    diag=json.loads(data)
    compare=prior.audit.assemble
    extra={}
    def finish(log,raw,kernels,banks,coef):
        initial=compare(log,raw,kernels,banks,coef)
        faces=np.asarray([q["caras"] for q in log])
        I,Z=np.asarray([q["trabajo"] for q in log]).T
        forces=np.asarray([q["F"] for q in log])
        remainder=np.asarray([q["no_lineal"] for q in log])
        energy=np.asarray([q["E1"] for q in raw])
        discount=np.asarray(diag["nucleo"]["emisiones"])[:,2].astype(float)
        assert len(faces)==diag["filas"]
        ca,cq,cb=coef
        tail=log[-1]
        def work(f):
            p=audit.pad
            return np.minimum(forces+remainder+f,p*(forces+p*np.hypot(I,Z+f)))
        good0=work(faces)
        def nuclear(f):
            de=np.cumsum(d.h*(good0-work(f)))
            ph=0.
            for q,z in zip(log,de):
                c0,_,scale=q["coef_fase"]
                ph=0. if q["rama_beta"]=="volumen" else scale*(ph+d.h*c0*z)
            return float(audit.pad*np.max(ca*(tail["D"]-de[-1])+np.hypot(cq*tail["Q"],cb*(tail["beta"]-ph))))
        audit.same(nuclear(faces),diag["nucleo"]["control"])
        fixed_G=np.asarray([q["gamma"] for q in log])
        fG=np.minimum(faces,fixed_G*np.maximum(energy-discount,0.))
        audit.same(nuclear(fG),diag["nucleo"]["cota"])
        active=np.asarray([q["rama_cara"]=="E" for q in log])
        cut={}
        for width in (32,55,96,len(log)):
            def test(frac):
                a=fG.copy()
                a[-width:]*=1-frac
                return nuclear(a)
            cut[str(width)]=ref.required(test,d.tube)
        out={}
        for name, row in certs.items():
            ga=row["gamma"]
            # The current proof applies only when the archived E1 face route is active.
            f=np.where(active,np.minimum(faces,ga*energy),faces)
            f_gc=np.where(active,np.minimum(fG,ga*np.maximum(energy-discount,0.)),fG)
            out[name]=dict(geometria=row,solo_gamma=nuclear(f),gamma_y_Gram=nuclear(f_gc),
                           fraccion_caras_ultimas_32=float(1-f[-32:].sum()/faces[-32:].sum()))
        extra.update(contrastes=out,recorte_directo_pendiente=cut,cota_control=nuclear(faces),
                     cota_Gram=nuclear(fG),filas_energia=int(sum(active)))
        return initial
    # Reproduce the already tested combined scenario and add an observer at the final comparison.
    prior.audit.assemble=finish
    try:rerun=prior.study(step,march,table)
    finally:prior.audit.assemble=compare
    assert json.loads(json.dumps(rerun,allow_nan=False))==diag
    return dict(prefijo=diag["prefijo"],rechazo=diag["rechazo"],filas=diag["filas"],
                exterior_congelado=min(c["cota"] for c in diag["exterior"]["candidatos"]),
                cierra_ambos=any(c["gamma_y_Gram"]<=d.tube for c in extra["contrastes"].values()),**extra)


if __name__=="__main__":
    if "--certificado" in sys.argv:
        print(json.dumps(geometria(),indent=2))
    else:
        cont.main(study,HERE/"resultado.json")
