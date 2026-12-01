"""Observational Sx bound using the full signed Gram and quadratic dual."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json,sys
import numpy as np
from scipy.linalg import cholesky, cho_solve, eigh
from scipy.sparse import bmat,csc_matrix
from scipy.sparse.linalg import splu

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/"triple_31625_20261201"
control_sha="248333e4d3e54268b08a0b82d1cd8f60e18e7789b69073b971c35dadd8f5846c"
J=252
BEGIN=J+1-96
spec=spec_from_file_location("cribado_triple",SOURCE/"cribar.py")
triple=module_from_spec(spec);spec.loader.exec_module(triple)
orig_build=triple.build

def assemble(d,face,root):
    o=d.o;core=face.core;n=core.n
    S=d.floor_operator()[1]
    s=np.flatnonzero(np.any(S!=0,axis=(1,2)))
    mixed=S[s,0,2]
    assert np.any(mixed!=0.)
    w=root[s]/core.w[s]
    assert np.all(w>0.)
    # Tiny roundoff-induced phase/amplitude couplings are not discarded.
    cross_a=float(np.linalg.norm(w[:,None]*S[s,1][:,[0,2]]))*(1+2e-10)
    cross_p=float(np.linalg.norm(w[:,None]*S[s][:,[0,2],1]))*(1+2e-10)
    assert max(cross_a,cross_p)<1e-9
    r=np.arange(len(s));m=len(s)
    # Rows of T are input coordinates; columns correspond to output tests.
    T=np.zeros((2*n,2*m))
    T[s,r]=w*S[s,0,0];T[s+n,r]=w*mixed
    T[s,r+m]=w*S[s,2,0];T[s+n,r+m]=w*S[s,2,2]
    U=np.zeros((n,m));U[s,r]=w*S[s,1,1]
    v=csc_matrix(core.v[:,None]);u=csc_matrix(core.u[:,None])
    ia=splu(bmat([[o.A,v],[v.T,csc_matrix([[-1/(4*o.om**2)]])]],format="csc"))
    ip=splu(bmat([[o.P,u],[u.T,None]],format="csc"))
    Y=ia.solve(np.vstack([T,np.zeros(2*m)]))[:-1]
    RA=T-o.A@Y-4*o.om**2*core.v[:,None]*(core.v@Y)
    P=U-core.u[:,None]*(core.u@U)
    Z=ip.solve(np.vstack([P,np.zeros(m)]))[:-1]
    Z-=core.u[:,None]*(core.u@Z)
    RP=P-o.P@Z;RP-=core.u[:,None]*(core.u@RP)
    HA=T.T@Y;HP=P.T@Z
    ca=T.T@o.kap;cb=U.T@core.u
    def guard(raw,operator,resid,shift,sol,metric):
        dim=len(raw)
        H=(raw+raw.T)/2
        # Matrix product rounding and weighted inverse residual are bounded in Frobenius norm.
        eps=np.finfo(float).eps
        rounding=2048*eps*max(1.,np.linalg.norm(operator)*np.linalg.norm(sol),np.linalg.norm(H))
        ra=np.linalg.norm(resid)+2048*eps*max(1.,np.linalg.norm(operator),np.linalg.norm(metric)*np.linalg.norm(sol))
        bump=2e-10+4*(rounding+np.linalg.norm(operator)*ra/o.gap)
        H.flat[::dim+1]+=bump
        lam,vec=eigh(H,subset_by_index=[dim-1,dim-1])
        lam=float(lam[0]);lift=max(1e-9,1e-8*abs(lam))
        top=lam+lift
        I=np.eye(dim)
        L=cholesky(top*I-H,lower=True)
        err=np.linalg.norm(L@L.T+H-top*I)
        assert err<lift/4.
        peak=top+4*err+2048*eps*max(1.,abs(top),np.linalg.norm(H))
        tests=[vec[:,0]]
        if np.linalg.norm(shift)>0.:tests.append(shift/np.linalg.norm(shift))
        rng=np.random.default_rng(31+dim)
        tests.extend(v/np.linalg.norm(v) for v in rng.normal(size=(32,dim)))
        tests=np.array(tests)
        E=np.sum((tests@H)*tests,axis=1)
        assert np.min(E)>0.
        return H,shift,peak,np.sqrt(E),abs(tests@shift),dict(
            residual=float(ra),inflado=float(bump),factor=float(err),lambda_max=float(peak),
            norma_traslado=float(np.linalg.norm(shift)))
    # The constrained phase metric is tested in its projected subspace.
    A=guard(HA,T,RA,ca,Y,o.A.data)
    B=guard(HP,P,RP,cb,Z,o.P.data)
    hi=max(A[2],B[2]);assert hi>0.
    mus=hi*(1.+np.geomspace(.0005,50.,41))
    def dual(g,mu):
        H,c,top,*_=g;dim=len(H);loss=mu-top
        assert loss>0.
        M=-H.copy();M.flat[::dim+1]+=mu
        L=cholesky(M,lower=True)
        y=cho_solve((L,True),c)
        eps=np.finfo(float).eps
        rounding=2048*eps*max(1.,np.linalg.norm(c),np.linalg.norm(M)*np.linalg.norm(y))
        resid=np.linalg.norm(c-M@y)+rounding
        # J(y) is a variational estimate; exact optimum differs by r^T M^-1 r.
        est=2*(c@y)-y@(M@y)
        bound=est+8*rounding*max(1.,np.linalg.norm(y))+resid**2/loss
        return float(mu*max(0.,bound)),float(resid)
    rows=[(dual(A,mu),dual(B,mu)) for mu in mus]
    arr=np.array(rows)
    def cap(D,Q,Beta):
        by=np.sqrt(np.min(mus*D*D+arr[:,0,0]*Q*Q+arr[:,1,0]*Beta*Beta))*(1+2e-10)
        # Independent dual-vector witnesses, incl. maximal Gram vectors and sign-aligned shifts.
        ca0=A[4]*Q;cb0=B[4]*Beta
        E=np.r_[A[3]**2,B[3]**2];shift=np.r_[ca0,cb0]
        tests=[np.max(D*np.sqrt(E)+shift)]
        for theta in np.linspace(0,np.pi/2.,17):
            a,b=np.cos(theta),np.sin(theta)
            tests.append(np.max(D*np.sqrt(a*a*A[3][:,None]**2+b*b*B[3][None,:]**2)+a*ca0[:,None]+b*cb0[None,:]))
        hit=float(max(tests))
        assert hit<=by*(1+1e-12)
        correction=max(cross_a,cross_p)*D/np.sqrt(o.gap)+cross_a*np.linalg.norm(o.kap)*Q+cross_p*np.linalg.norm(core.u)*Beta
        return float((by+correction)*(1+2e-10)),hit
    return cap,dict(N=len(s),offdiag_max=float(max(abs(mixed))),amplitud=A[-1],fase=B[-1],
                    cruce_fase_amplitud=[cross_a,cross_p],multiplicadores=len(mus),residuo_dual=float(np.max(arr[:,:,1])))

def study(step,march,table):
    direct={}; info={}; trial={}
    def wrapping():
        ns=orig_build(); d,m=ns["d"],ns["m"]; face=m.variant.face
        original=ns["study"];g=original.__globals__
        prev_collect=g["collector"];cls=face.cls;cap0=cls.caps
        p=d.g.r
        _,_,_,bk=face.prepare(None)
        l,r=p[bk[0]["plateau"]]
        root=np.sqrt(np.exp(-.25*np.maximum(l-p,0.)-.25*np.maximum(p-r,0.)))
        def observe_cap(self,j,radii,row,cr):
            out=cap0(self,j,radii,row,cr)
            if out is not None and BEGIN<=j<=J:
                val=(cr["D"],cr["Q"],cr["beta"])
                trial.update(j=j,val=val)
                if "fn" not in trial:
                    trial["w"]=face.core.w.copy()
                    trial["fn"],meta=assemble(d,face,root)
                    info.update(meta)
                np.testing.assert_array_equal(trial["w"],face.core.w)
            return out
        def collector(data,m2):
            reco=prev_collect(data,m2)
            file=str(HERE.parent/"caras_025_causal_20261130"/"marchar.py")
            def cb(frame,event,result):
                reco(frame,event,result)
                if event!="return" or frame.f_code.co_name!="propose" or frame.f_code.co_filename!=file:return
                loc=frame.f_locals;j=loc["j"]
                if j<BEGIN or j>J:return
                assert trial["j"]==j,(trial.get("j"),j)
                D,Q,B=trial["val"]
                val,test=trial["fn"](D,Q,B)
                old=float(loc["terms"][2]);new=float(val*face.P)
                direct[j]=dict(anterior=old,candidata=new,prueba=test*face.P,D=D,Q=Q,beta=B)
            return cb
        def screened(*args):
            prior=sys.getprofile()
            def extract(frame,event,result):
                if event=="return" and frame.f_code is original.__code__ and isinstance(result,dict):
                    frozen.update(frame.f_locals)
                    frozen.update(a=g["a"],face=face)
            cls.caps=observe_cap;g["collector"]=collector
            sys.setprofile(extract)
            try:return original(*args)
            finally:
                sys.setprofile(prior);cls.caps=cap0;g["collector"]=prev_collect
        ns["study"]=screened
        return ns
    frozen={}
    triple.build=wrapping
    try:r=triple.study(step,march,table)
    finally:triple.build=orig_build
    # Use exactly the same serialization and byte stream as the pinned report.
    control=(json.dumps(r,separators=(",",":"),allow_nan=False)+"\n").encode()
    assert hashlib.sha256(control).hexdigest()==control_sha
    assert list(direct)==list(range(BEGIN,J+1))
    K,E,faces,caps=(frozen[k] for k in ("K","energy","faces","caps"))
    cost=frozen["cost"];start=frozen["onset"];gamma=frozen["gamma"];pad=frozen["face"].P
    original=np.asarray([q["fuentes"][2] for q in frozen["tr"]])
    delta=np.zeros(J+1)
    for j,q in direct.items():
        frozen["a"].same(q["anterior"],original[j])
        delta[j]=max(0.,q["anterior"]-q["candidata"])
    base=np.asarray(r["fila"]["punto"])
    radios=np.array(r["fila"]["radios"]);entry=np.array(r["fila"]["entrada"])
    middle=next(x for x in r["formas_medias"] if x["collar"]==80 and x["alpha"]==16384.)
    outer=next(x for x in r["exterior"]["formas"] if x["coef_E4_E6_E7_E8"]==[0,0,1,0])
    opts=[]
    for first_fb in (209,185):
        old,db=frozen["head_at"](first_fb)
        for window in (0,8,16,32,64,96):
            ds=K@np.where(np.arange(J+1)>=J+1-window,delta,0.)
            bound=old.copy()
            assert np.all(E-db-ds>=0.)
            bound[start:]=np.minimum(caps[start:],(E-db-ds)[start:]*gamma*pad)
            new=base.copy();new[[0,3,4]]=cost(bound),middle["cota"],outer["cota"]
            gaps=radios-np.maximum(new,entry)
            sx0=K[-1,J+1-window:]@original[J+1-window:]
            opts.append(dict(fb=first_fb,ventana=window,recorte=float(ds[-1]/sx0) if sx0 else 0.,
                             punto=new.tolist(),margen=gaps.tolist(),pasa=bool(np.all(gaps>=0.))))
    print("Gram firmado",info,"ensayos",opts,flush=True)
    return dict(control_sha256=control_sha,prefijo=r["prefijo"],filas=r["filas_verificadas"],selector=r["fila"],
                certificado=info,emisiones=direct,escenarios=opts)

if __name__=="__main__":
    orig_build()["m"].m.cont.main(study,HERE/"resultado.json")
