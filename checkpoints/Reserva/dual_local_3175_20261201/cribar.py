"""Weight-specific positive dual for the E9 feedback bound, on a frozen history."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import hashlib,json
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"energia_local_3175_20261201"
SHA="abaa83f383d2d19f6b53c2c930c5bf021d09b930bf81d0ef0809d3479e73c57f"
J=253
IDS=(0,2)
WIN=128
sp=spec_from_file_location("local_anterior",PRIOR/"cribar.py")
previous=module_from_spec(sp);sp.loader.exec_module(previous)

def work(step,march,table):
    audit=previous.packet(PRIOR,SHA)
    model=previous.old.m
    cert={}
    extra={}
    def dual(z,local_models,old_sources):
        j=z["j"]
        if j<J+1-WIN or z["pair"] is None:return
        W=z["W"]
        X=z["X"]; u=z["u"]; gain=z["gain"]; ex=z["extension_outer"]
        b=X**2
        if j>=ex.first:
            assert ex.checked[j]>0
            loc=np.stack([v["w"] for v in z["models"]])
            outer=loc.copy();outer[:,:ex.o]=0.
            W=np.vstack([W,outer,loc*ex.floor])
            b=np.r_[b,model.P*z["first"]**2/.189,model.P*np.asarray(z["mem"]["energias"])**2]
        vals={}
        for k in IDS:
            c=local_models[k]["w"]*gain**2
            hit=(c>0)&(u>0.)
            if not np.any(hit):continue
            A,cc,cap=W[:,hit],c[hit],u[hit]
            scale=float(max(cc*cap));div=np.maximum(b,1e-300)
            if scale==0.:continue
            fit=linprog(-(cc*cap)/scale,A_ub=(A*cap)/div[:,None],b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
            if not fit.success:continue
            lam=np.maximum(0.,-fit.ineqlin.marginals)*(scale/div)
            val,guard=model.variant.ext.evaluate_dual(A,b,cc,cap,lam)
            assert val>=0 and guard>=0 and np.isfinite(val)
            prev=float(old_sources[k][1])
            vals[str(k)]=dict(anterior=prev,certificada=float(val),nueva=min(prev,float(val)),margen=float(guard),
                              restricciones=len(b),multiplicadores=lam.tolist())
        cert[j]=vals
    def inspect(f):
        src=f["src"];jm=f["jm"];models=f["models"];e2=f["e2"];e3=f["e3"]
        middle=f["middle"]; base=f["base"]; old_bad=f["old_bad"];coef=f["coef"];rr=f["rr"]
        radios=f["f"]["radios"];entry=f["f"]["entry"]
        fb=src[:,:,1]
        cut=np.zeros_like(fb)
        for j,row in cert.items():
            for k,q in row.items():
                i=int(k)
                assert q["anterior"]==fb[j,i]
                cut[j,i]=fb[j,i]-q["nueva"]
        assert np.all(cut>=0.)
        parts=np.array([(v["ker"][::-1]*jm)@src[:,i,:] for i,v in enumerate(models)])
        rows=np.array([v["ker"][::-1]*jm for v in models])
        energy=f["energy"]
        np.testing.assert_allclose(parts.sum(axis=1),energy,rtol=2e-13,atol=0)
        coef_data={}
        for q in f["trials"]:
            i=q["perfil"]
            if i not in IDS:continue
            a,b,g=q["E2"],q["E9"],q["E3"]
            cf,margin=coef(3,q["collar"],0.,a,b,models[i]["w"],g)
            assert margin==q["margen_LDL"]
            coef_data.setdefault(i,[]).append((cf,b,g*e3**2+a*e2**2))
        def envelope(en):
            vec=base.copy()
            for i,banks in coef_data.items():
                for cf,b,constant in banks:
                    vec=np.minimum(vec,cf*float(np.sqrt(constant+np.longdouble(b)*np.longdouble(en[i])**2))*middle.P)
            j=int(np.argmax(vec))
            return dict(cota=float(vec[j]),r=float(rr[j]),fuera=int(np.count_nonzero(vec>radios[3])),
                        mejora=int(np.count_nonzero(vec<base)))
        assert envelope(energy)["cota"]==audit["envolvente"]["cota"]
        required={}
        for i in IDS:
            # Find the uniform haircut of this profile's FB alone required for its pointwise envelope to pass.
            shifted=energy.copy()
            def test(x):
                shifted[i]=energy[i]-parts[i,1]*x
                return envelope(shifted)["cota"]
            if test(1.)>radios[3]:
                required[str(i)]=None
            else:
                a,b=0.,1.
                for _ in range(48):
                    c=(a+b)/2
                    if test(c)>radios[3]:a=c
                    else:b=c
                required[str(i)]=dict(fraccion_FB=float(b),maximo_E9=float(energy[i]-b*parts[i,1]))
        comparisons=[]
        for w in (32,64,96,128):
            keep=(np.arange(J+1)>=J+1-w)
            delta=np.sum(rows[:,keep]*cut[keep,:].T,axis=1)
            assert np.all(delta<=parts[:,1])
            optimistic=np.zeros(len(models))
            optimistic[list(IDS)]=np.sum(rows[list(IDS)][:,keep]*fb[keep,:].T[list(IDS)],axis=1)
            comparisons.append(dict(ventana=w,emisiones=np.count_nonzero(cut[keep],axis=0).tolist(),
              recorte_E9=delta.tolist(),fraccion_FB=(delta/parts[:,1]).tolist(),certificada=envelope(energy-delta),
              si_FB_cero=envelope(energy-optimistic)))
        best=comparisons[-1]["certificada"]
        pt=np.array(audit["resultado"]["punto"]);pt[3]=best["cota"]
        gap=radios-np.maximum(pt,entry)
        extra.update(comparaciones=comparisons,umbral=required,resultado=dict(punto=pt.tolist(),margen=gap.tolist(),pasa=bool(np.all(gap>=0.))))
    s=(PRIOR/"cribar.py").read_text()
    replace=previous.old.replace
    s=replace(s,'        sample[j]=dict(salto=float(mem["jump"]),fuentes=out)',
      '        sample[j]=dict(salto=float(mem["jump"]),fuentes=out)\n        weight_specific(z,models,out)')
    s=replace(s,'        i=int(env.argmax())',
      '        inspect_weight(locals())\n        i=int(env.argmax())')
    ns=dict(vars(previous),__name__="dual_E9",weight_specific=dual,inspect_weight=inspect)
    exec(compile(s,str(PRIOR/"cribar.py"),"exec"),ns)
    old=ns["work"](step,march,table)
    raw=(json.dumps(old,separators=(",",":"),allow_nan=False)+"\n").encode()
    assert hashlib.sha256(raw).hexdigest()==SHA
    print("Dual E9",extra,flush=True)
    return dict(control_sha256=SHA,perfiles=list(IDS),prefijo=old["prefijo"],filas=old["filas"],por_emision=cert,**extra)

if __name__=="__main__":
    previous.old.m.m.cont.main(work,HERE/"resultado.json")
