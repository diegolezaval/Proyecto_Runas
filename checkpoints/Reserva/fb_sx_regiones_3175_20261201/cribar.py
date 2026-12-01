"""Certified partitions of the FB–Sx overlap on the unchanged s=31.75 history."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from types import SimpleNamespace
import gzip, hashlib, json
import numpy as np
from scipy.optimize import linprog
from scipy.linalg import eigh as scipy_eigh

HERE=Path(__file__).resolve().parent
OVER=HERE.parent/"solapamiento_3175_20261201"
SHA="ab58544335b9c6e2b1119c4047dbe526885fcb72491b50e5ce5cffaed8ba6f96"
MED=HERE.parent/"dual_local_3175_20261201"
MSHA="3b04c075667b64a1bc012601593087501fd4285b31c7df84d585d9c6158494fd"
GRAM=HERE.parent/"sx_gram_31625_20261201"
J=253; WIN=96; CUTS=(3.,6.,9.)

def load(k,p):
    sp=spec_from_file_location(k,p/"cribar.py")
    x=module_from_spec(sp);sp.loader.exec_module(x);return x
prior=load("overlap_control",OVER)

def packet(path,sha):
    raw=gzip.decompress(b"".join(p.read_bytes() for p in sorted(path.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(raw).hexdigest()==sha
    return json.loads(raw)

def work(step,march,table):
    old=packet(OVER,SHA);med=packet(MED,MSHA)
    base=prior.load(); face=base.m.variant.face; d=base.d
    gram=load("gram_region",GRAM)
    # The subset driver can return an empty largest-index slice on these small restricted Grams.
    # Use a full symmetric solve and retain the original independent Cholesky guard.
    def largest(a,subset_by_index):
        values,vectors=scipy_eigh(a,driver="evd")
        lo,hi=subset_by_index
        return values[lo:hi+1],vectors[:,lo:hi+1]
    gram.eigh=largest
    r=d.g.r
    physical=d.floor_operator()
    S=physical[1]
    support=np.any(S!=0.,axis=(1,2))
    classes=np.searchsorted(CUTS,r,side="right")
    masks=[support&(i==classes) for i in range(len(CUTS)+1)]
    np.testing.assert_array_equal(np.sum(masks,axis=0),support)
    regional={}; state={}; out={}
    def capture(z,w,guard):
        j=z["j"]
        if j<J+1-WIN:return
        if "fn" not in state:
            state["w"]=face.core.w.copy()
            pieces=[]; info=[]
            for mask in masks:
                ident=S*mask[:,None,None]
                proxy=SimpleNamespace(o=d.o,floor_operator=lambda ident=ident: (physical[0],ident,physical[2],physical[3]))
                func,cert=gram.assemble(proxy,face,np.sqrt(w))
                pieces.append(func)
                info.append(dict(r=[float(r[mask].min()),float(r[mask].max())],**cert))
            state.update(fn=pieces,cert=info)
        np.testing.assert_array_equal(face.core.w,state["w"])
        W=z["W"]; b=z["X"]**2
        ext=z["extension_outer"]
        if j>=ext.first:
            assert ext.checked[j]>0
            loc=np.stack([v["w"] for v in z["models"]])
            outer=loc.copy();outer[:,:ext.o]=0
            W=np.vstack([W,outer,loc*ext.floor])
            b=np.r_[b,guard*z["first"]**2/.189,guard*np.asarray(z["mem"]["energias"])**2]
        c=w*z["gain"]**2; u=z["u"]
        regs=[]
        for mask in masks:
            hit=(c>0)&(u>0)&mask
            if not np.any(hit):
                regs.append(dict(FB=0.,margen=0.,n=0,multiplicadores=[]));continue
            A,cc,cap=W[:,hit],c[hit],u[hit]
            obj=cc*cap; scale=float(max(obj)); den=np.maximum(b,1e-300)
            if scale<=0:return
            sol=linprog(-obj/scale,A_ub=(A*cap)/den[:,None],b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
            if not sol.success:return
            lam=np.maximum(0.,-sol.ineqlin.marginals)*(scale/den)
            val,margin=base.m.variant.ext.evaluate_dual(A,b,cc,cap,lam)
            assert np.isfinite(val) and val>=0. and margin>=0.
            regs.append(dict(FB=float(val),margen=float(margin),n=int(np.count_nonzero(hit)),multiplicadores=lam.tolist()))
        regional[j]=regs
    def evaluate(f,old_src):
        # f originates in the original double screen, whose rows carry the native D/Q/beta.
        frames=f["frames"]; tr=f["tr"]; src=np.array([q["fuentes"] for q in tr],dtype=np.longdouble)
        start=f["start"]; E=f["E"]; K=f["K"]; faces=f["faces"]; cost=f["cost"]; gamma=f["gamma"]
        radios=f["radios"]; entry=f["entry"]
        assert len(frames)==len(tr)==J+1
        caps=np.array([q.get("cara_control",faces[j]) for j,q in enumerate(tr)])
        def cost_delta(delta):
            v=faces.copy()
            assert np.all(E-delta>=0.)
            v[start:]=np.minimum(caps[start:],(E-delta)[start:]*gamma*face.P)
            return cost(v)
        def budget_bound(weights, caps, total):
            # Maximize a nonnegative linear objective given a total and box caps.
            # Choose a nonnegative dual threshold; no subtraction from the result.
            v=[q*total+np.sum(np.maximum(0.,weights-q)*caps) for q in np.r_[0.,weights]]
            return min(v)*(1+5e-12)
        def cross_bound(regs,fb,sx,cap,shrink):
            x=np.array([q["Sx"] for q in regs],dtype=np.longdouble)
            y=np.array([q["FB"] for q in regs],dtype=np.longdouble)
            sx=sx*(1-np.longdouble(shrink))
            fb=min(fb,cap)
            cross=min(sx*fb,np.sum(x*y)*(1+5e-12))
            x=np.minimum(x,sx);y=np.minimum(y,fb)
            active=(x>0)&(y>0)
            if not np.any(active):return np.longdouble(0.)
            x=x[active]; y=y[active]
            for a in (.25,.5,1.,2.,4.):
                t=a*y/x
                u=budget_bound(t,x**2,sx**2)
                v=budget_bound(1/t,y**2,fb**2)
                cross=min(cross,(u+v)*.5*(1+5e-12))
            return cross
        def emissions(shrink=0.,mode="split"):
            delta=np.zeros(len(tr))
            for j,prev in old_src.items():
                _,fb,sx,_,_=src[j]
                s=sx*(1-np.longdouble(shrink))
                cap=np.longdouble(prev["cota"])
                cross=s*min(fb,cap)
                if mode=="old":
                    pass
                elif mode=="zero":
                    cross=0.
                elif j in regional and "producto" in regional[j][0]:
                    # The regional sum and the support-only Cauchy bound are independent upper bounds.
                    cross=cross_bound(regional[j],fb,sx,cap,shrink)
                joint=np.sqrt(fb**2+s**2+2*cross)*(1+5e-12)
                delta[j]=max(0.,fb+sx-joint)
            return delta
        for j,regs in regional.items():
            _,fb,sx,*_=src[j]
            z=frames[j]; parts=[]
            for q,fn in zip(regs,state["fn"]):
                val,witness=fn(z["D"],z["Q"],z["beta"])
                assert 0<=witness<=val
                local=float(min(sx,val*face.P))
                q.update(Sx=local,prueba=float(witness*face.P),
                         producto=float(np.longdouble(local)*min(fb,np.longdouble(q["FB"]))))
                parts.append(q["producto"])
        before=emissions(mode="old")
        after=emissions()
        optimistic=emissions(mode="zero")
        assert np.all(before<=after+1e-24) and np.all(after<=optimistic+1e-24)
        results=[]
        for w in (16,32,64,96):
            mask=np.arange(J+1)>=J+1-w
            b,k,a=[K@np.where(mask,delta,0.) for delta in (before,after,optimistic)]
            control=cost_delta(b)
            assert np.isclose(control,old["nucleo"][(16,32,64,96).index(w)]["cota"],rtol=3e-12,atol=1e-18)
            n=cost_delta(k)
            results.append(dict(ventana=w,base=control,cota=n,cota_disjunta_hipotetica=cost_delta(a),
                          filas_mejoradas=int(np.count_nonzero(mask&(after>before))),ahorro_extra=float(k[-1]-b[-1])))
        best=results[-1]
        # A uniform reduction of the archived global Sx cap is only a sensitivity probe, not a certificate.
        def trial(x):
            return cost_delta(K@emissions(shrink=x))
        threshold=0.
        if trial(0.)>radios[0]:
            if trial(1.)>radios[0]:
                threshold=None
            else:
                l,h=0.,1.
                for _ in range(50):
                    mid=(l+h)/2.
                    if trial(mid)>radios[0]:l=mid
                    else:h=mid
                threshold=h
        p=np.array(med["resultado"]["punto"]);p[0]=best["cota"]
        gap=radios-np.maximum(p,entry)
        out.update(verificacion=results,umbral_hipotetico_Sx=threshold,resultado=dict(
            punto=p.tolist(),margen=gap.tolist(),pasa=bool(np.all(gap>=0.))))
    s=(OVER/"cribar.py").read_text()
    s=prior.replace(s,'        g=z["gain"];u=z["u"]','        capture_split(z,w,guard)\n        g=z["gain"];u=z["u"]')
    s=prior.replace(s,'        src=np.array([q["fuentes"] for q in tr])',
       '        examine_split({**f,**locals()},support_data)\n        src=np.array([q["fuentes"] for q in tr])')
    ns=dict(vars(prior),__name__="overlap_split",capture_split=capture,examine_split=evaluate)
    exec(compile(s,str(OVER/"cribar.py"),"exec"),ns)
    ref=ns["work"](step,march,table)
    raw=(json.dumps(ref,separators=(",",":"),allow_nan=False)+"\n").encode()
    assert hashlib.sha256(raw).hexdigest()==SHA
    print("Particiones",out,flush=True)
    return dict(control_sha256=SHA,media_sha256=MSHA,filas=ref["filas"],prefijo=ref["prefijo"],
                regiones=state["cert"],emisiones=regional,**out)

if __name__=="__main__":
    prior.load().m.m.cont.main(work,HERE/"resultado.json")
