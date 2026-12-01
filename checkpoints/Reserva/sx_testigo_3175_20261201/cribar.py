"""Primal signed-source witness for the relaxed Sx norm used by the nuclear certificate."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import hashlib,json,sys
import numpy as np
from scipy.linalg import eigh

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"fb_sx_regiones_3175_20261201"
SHA="bd01c3a25ed45ca5c6eaa68a4d458d87484dd1ebf69cdbd9d6987cc682953b0a"
J=253
sp=spec_from_file_location("regiones_publicadas",BASE/"cribar.py")
prior=module_from_spec(sp);sp.loader.exec_module(prior)

def work(step,march,table):
    data=prior.packet(BASE,SHA)
    causal=prior.packet(HERE.parent/"caras_causal_31625_20261201","1f2d274f3052b58cf11c45d90621583c3c05f6169542b2d9161d946bbc900a85")
    rows=causal["causal"]["filas"]
    mod=prior.prior.load();face=mod.m.variant.face;d=mod.d;o=d.o
    sgn=d.floor_operator()[1];inds=np.flatnonzero(np.any(sgn!=0.,axis=(1,2)))
    r=d.g.r;_,_,_,bk=face.prepare(None);left,right=r[bk[0]["plateau"]]
    root=np.sqrt(np.exp(-.25*np.maximum(left-r,0.)-.305*np.maximum(r-right,0.)))
    state={}; result={}; caps={}
    def bind(T,U,Y,Z,HA,HP,ca,cb):
        A=(HA+HA.T)/2;B=(HP+HP.T)/2
        def eig(H):
            val,V=eigh(H,driver="evd")
            return [V[:,-1],V[:,-2]],float(val[-1])
        va,ma=eig(A);vb,mb=eig(B)
        state.update(A=A,B=B,Y=Y,Z=Z,sa=ca,sb=cb,va=va,vb=vb,peaks=[ma,mb])
    gram=prior.load("gram_primal",prior.GRAM)
    src=(prior.GRAM/"cribar.py").read_text()
    src=prior.prior.replace(src,'    A=guard(HA,T,RA,ca,Y,o.A.data)',
                               '    bind_primal(T,U,Y,Z,HA,HP,ca,cb)\n    A=guard(HA,T,RA,ca,Y,o.A.data)')
    ns=dict(vars(gram),__name__="primal_matrix",bind_primal=bind)
    def last(H,subset_by_index):
        vals,vec=eigh(H,driver="evd");lo,hi=subset_by_index
        return vals[lo:hi+1],vec[:,lo:hi+1]
    ns["eigh"]=last
    exec(compile(src,str(prior.GRAM/"cribar.py"),"exec"),ns)
    def build():
        state["cap"],_=ns["assemble"](d,face,root)
        state["core_w"]=face.core.w.copy()
    def witness(D,Q,Beta,radios,X):
        A,B,Y,Z,sa,sb=(state[k] for k in ("A","B","Y","Z","sa","sb"))
        sa=sa*Q;sb=sb*Beta
        def unit(a,b):
            n=np.sqrt(a@a+b@b)
            assert n>0
            return a/n,b/n
        seeds=[]
        for theta in (.1,.4,.8,1.2,1.5):
            x,y=state["va"][0],state["vb"][0]
            seeds.append((x*np.cos(theta)*(1 if x@sa>=0 else -1),y*np.sin(theta)*(1 if y@sb>=0 else -1)))
        seeds.append(unit(sa,sb))
        winner=None
        for a,b in seeds:
            for _ in range(24):
                x=A@a;y=B@b
                sn=np.sqrt(a@x+b@y)
                a,b=unit(D*x/sn+sa,D*y/sn+sb)
            sn=np.sqrt(a@(A@a)+b@(B@b))
            obj=float(D*sn+sa@a+sb@b)
            if winner is None or obj>winner[0]:winner=(obj,a,b,sn)
        _,a,b,sn=winner
        da=Y@a;db=Z@b
        # Phase on the prescribed complement. The padding reserves floating-point slack.
        u=face.core.u;v=face.core.v
        db-=u*(u@db)/(u@u)
        ea=da@(o.A@da)+4*o.om**2*(v@da)**2
        eb=db@(o.P@db)
        assert ea>=0. and eb>=0. and abs(np.sqrt(ea+eb)-sn)<=1e-9*sn
        pad=1-2e-8
        g=D/np.sqrt(ea+eb)*pad
        amp=g*da+pad*Q*o.kap;phase=g*db+pad*Beta*u
        n=d.g.n
        x=np.stack([amp[inds],phase[inds],amp[n+inds]],axis=1)/state["core_w"][inds,None]
        assert np.all(state["core_w"][inds]>0.)
        phys=x/o.sw[inds,None]
        y=np.einsum("nij,nj->ni",sgn[inds],x*root[inds,None])
        # Explicitly intersect the witness with the archived input coordinate boxes
        # and the band norms on this support (necessary constraints, not a full trajectory).
        ratio=[]
        for k,sl in enumerate(d.bands):
            mask=(inds>=sl.start)&(inds<sl.stop)
            if np.any(mask):
                peak=float(np.max(np.abs(phys[mask])/np.array([2**.5,2**.5,1.])))
                vol=float(np.linalg.norm(x[mask]))
                ratio.append((peak/radios[k],vol/X[k]))
        required=max(1.,*(a for tup in ratio for a in tup))
        witness=float(np.linalg.norm(y)*pad/required)
        cap,check=state["cap"](D,Q,Beta)
        assert witness<=cap and check<=cap
        return dict(testigo=witness,cap_G=cap,fraccion=witness/cap,restricciones=ratio,
                    normalizacion=float(required),energia_D=float(g*np.sqrt(ea+eb)/required))
    def analyze(f,old_src,regional,cross_bound,transport):
        frames=f["frames"];rs=rows
        tr=f["tr"]
        K=f["K"];radios=f["radios"];entry=f["entry"]
        assert len(frames)==len(rs)==len(tr)==254 and rs[-1]["t"]==31.75
        assert "core_w" in state and all(j in caps for j in old_src)
        delta=np.zeros(len(tr))
        wdata={}
        for j,prev in old_src.items():
            fr=frames[j];row=rs[j]; u,Q,Beta=caps[j]
            cert=witness(u,Q,Beta,np.asarray(row["radios"]),np.asarray(row["X"]))
            _,fb,sx,_,_=map(np.longdouble,tr[j]["fuentes"])
            frac=cert["testigo"]/float(sx)
            assert frac<=1+1e-7
            lo=min(np.longdouble(cert["testigo"]),sx)
            # Simulate replacement of the source cap without re-fitting their certified overlap.
            cross=(lo*min(fb,np.longdouble(prev["cota"])))
            if j in regional:
                cross=cross_bound(regional[j],fb,sx,np.longdouble(prev["cota"]),max(0.,1.-float(lo/sx)))
            joint=np.sqrt(fb**2+lo**2+2*cross)*(1+5e-12)
            delta[j]=max(0.,fb+sx-joint)
            cert.update(Sx_archivada=float(sx),fraccion_archivada=float(frac),recorte_max=float(max(0.,sx-lo)),
                        entrada_caps=[u,Q,Beta],entrada_final=[fr[k] for k in ("D","Q","beta")])
            assert np.isclose(cert["cap_G"]*face.P,float(sx),rtol=3e-9,atol=0.) or cert["cap_G"]*face.P>=float(sx)
            wdata[j]=cert
        assert len(wdata)==91
        bound=transport(K@delta)
        assert bound<=data["resultado"]["punto"][0]+1e-16
        form=np.asarray(data["resultado"]["punto"]);form[0]=bound
        margin=radios-np.maximum(form,entry)
        rec=np.array([q["fraccion_archivada"] for q in wdata.values()])
        result.update(picos=state["peaks"],testigos=wdata,fraccion_archivada=[float(rec.min()),float(np.median(rec)),float(rec.max())],
                      cota_condicional_optima=float(bound),punto=form.tolist(),margen=margin.tolist(),
                      pasa_condicional=bool(np.all(margin>=0.)))
    text=(BASE/"cribar.py").read_text()
    text=prior.prior.replace(text,'        best=results[-1]','        inspect_witness(f,old_src,regional,cross_bound,cost_delta)\n        best=results[-1]')
    bank=dict(vars(prior),__name__="witness_replay",inspect_witness=analyze)
    exec(compile(text,str(BASE/"cribar.py"),"exec"),bank)
    raw_profile=sys.setprofile
    def profiler(fn):
        if fn is None or getattr(fn,"__name__","")!="observe":
            return raw_profile(fn)
        def hook(frame,event,arg):
            if event=="return" and frame.f_code.co_name=="cap" and frame.f_code.co_filename.endswith("/caras_causal_31625_20261201/marchar.py"):
                z=frame.f_locals; j=z["j"]
                if j>=157:
                    if "core_w" not in state:build()
                    np.testing.assert_array_equal(state["core_w"],face.core.w)
                    caps[j]=tuple(float(z["cr"][k]) for k in ("D","Q","beta"))
            fn(frame,event,arg)
        return raw_profile(hook)
    sys.setprofile=profiler
    try:old=bank["work"](step,march,table)
    finally:sys.setprofile=raw_profile
    raw=(json.dumps(old,separators=(",",":"),allow_nan=False)+"\n").encode()
    assert hashlib.sha256(raw).hexdigest()==SHA
    print("Testigo primal",result["fraccion_archivada"],result["cota_condicional_optima"],flush=True)
    return dict(control_sha256=SHA,filas=old["filas"],prefijo=old["prefijo"],**result)

if __name__=="__main__":
    prior.prior.load().m.m.cont.main(work,HERE/"resultado.json")
