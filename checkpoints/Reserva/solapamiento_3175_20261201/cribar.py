"""Observe FB/Sx overlap and combine verified middle forms on the same 254 frozen rows."""
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import gzip,hashlib,json
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"doble_3175_20261201"
PREV_SHA="c48470ffdb2c8f34ed39274585ea05ee81689d52ed17bbcd04df1a34b24f1c06"
J=253

def load():
    sp=spec_from_file_location("diagnostico_3175",PREV/"cribar.py")
    obj=module_from_spec(sp);sp.loader.exec_module(obj);return obj

def replace(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

def work(step,march,table):
    module=load(); previous=(PREV/"cribar.py").read_text()
    support_data={};extra={}
    def capture(z,w,guard):
        j=z["j"]
        m,d=module.m,module.d
        s=np.any(d.floor_operator()[1]!=0.,axis=(1,2)) if "mask" not in extra else extra["mask"]
        extra["mask"]=s
        g=z["gain"];u=z["u"]
        assert s.shape==u.shape==g.shape==w.shape
        c=w*g*g
        hit=(c>0)&(u>0)&s
        if not np.any(hit):
            support_data[j]=dict(cota=0.,margen=0.,n=0);return
        bounds=z["X"]**2
        W=z["W"];ext=z["extension_outer"]
        if j>=ext.first:
            assert ext.checked[j]>0.
            loc=np.stack([v["w"] for v in z["models"]])
            outer=loc.copy();outer[:,:ext.o]=0.
            W=np.vstack([W,outer,loc*ext.floor])
            bounds=np.r_[bounds,guard*z["first"]**2/.189,guard*np.asarray(z["mem"]["energias"])**2]
        W,c,u=W[:,hit],c[hit],u[hit]
        assert np.all(W>=0.)
        div=np.maximum(bounds,1e-300);obj=c*u;scale=obj.max()
        fit=linprog(-obj/scale,A_ub=(W*u)/div[:,None],b_ub=np.ones(len(bounds)),bounds=(0.,1.),method="highs")
        if not fit.success:
            support_data.pop(j,None);return
        lam=np.maximum(0.,-fit.ineqlin.marginals)*(scale/div)
        val,margin=m.variant.ext.evaluate_dual(W,bounds,c,u,lam)
        assert val>=0 and np.isfinite(val) and margin>=0
        support_data[j]=dict(cota=float(val),margen=float(margin),n=int(np.count_nonzero(hit)),
                             restricciones=len(bounds),multiplicadores=lam.tolist())
    def evaluate(f):
        t=f["t"];tr=f["tr"];faces=f["faces"];cost=f["cost"];E=f["E"];K=f["K"]
        r=f["r"];env=f["env"].copy(); calc=f["calc"];trial=f["tests"]
        gamma=f["gamma"];start=f["start"];radios=f["radios"];entry=f["entry"];point=f["point"];face=f["face"]
        src=np.array([q["fuentes"] for q in tr])
        caps=np.array([q.get("cara_control",faces[j]) for j,q in enumerate(tr)])
        by=[]; srcdelta=np.zeros(J+1); optimistic=np.zeros(J+1)
        for j,q in support_data.items():
            F,fb,sx,pos,vel=map(np.longdouble,src[j])
            fg=min(fb,np.longdouble(q["cota"]))
            # Both sources are weighted by the same scalar field; Sx vanishes off the certified support.
            joint=np.sqrt(fb**2+sx**2+2*sx*fg)*(1+5e-12)
            q.update(anterior_FB=float(fb),anterior_Sx=float(sx),acotada_FB=float(fg),
                     solapamiento_relativo=float(fg/fb) if fb else 0.,cota_conjunta=float(joint))
            srcdelta[j]=float(max(0.,fb+sx-joint))
        for j in range(J+1):
            fb,sx=map(np.longdouble,src[j,1:3])
            optimistic[j]=float(max(0.,fb+sx-np.hypot(fb,sx)))
        def assess(delta):
            v=faces.copy()
            assert np.all(E-delta>=0.)
            v[start:]=np.minimum(caps[start:],(E-delta)[start:]*gamma*face.P)
            return cost(v)
        for wid in (16,32,64,96):
            win=np.arange(J+1)>=J+1-wid
            a=K@np.where(win,srcdelta,0.);b=K@np.where(win,optimistic,0.)
            assert np.all(a<=b+1e-24)
            by.append(dict(ventana=wid,n=int(np.count_nonzero(srcdelta[win])),
                cota=assess(a),cota_si_disjuntas=assess(b),
                energia_desc=float(a[-1]),energia_desc_si_disjuntas=float(b[-1])))
        # The minimum of valid pointwise certificates is still valid, even if none passes alone.
        selected=np.full(len(r),-1,dtype=int)
        for i,p in enumerate(trial):
            form,margin=calc(p["collar"],p["alpha"],p["lam"])
            assert margin==p["margen_LDL"]
            sel=form<env; env[sel]=form[sel]; selected[sel]=i
        ix=int(env.argmax())
        before=f["env"]
        keep=np.flatnonzero(env>radios[3]); groups=np.split(keep,1+np.flatnonzero(np.diff(keep)>1))
        zones=[[float(r[g[0]]),float(r[g[-1]]),len(g)] for g in groups if g.size]
        n=min(by,key=lambda x:x["cota"]);p=point.copy()
        p[[0,3]]=n["cota"],env[ix]
        gaps=radios-np.maximum(p,entry)
        extra.update(nucleo=by,nuevas_formas=int(len(trial)),
            banda_media=dict(cota=float(env[ix]),r=float(r[ix]),forma=trial[selected[ix]] if selected[ix]>=0 else None,
                n_activas=int(len(set(selected)-{-1})),celdas_que_mejoran=int(np.count_nonzero(env<before)),
                celdas_fuera=int(len(keep)),bloques_fuera=zones),
            resultado=dict(punto=p.tolist(),margen=gaps.tolist(),pasa=bool(np.all(gaps>=0.))))
    s=replace(previous,'        ext=z["extension_outer"]\n        if j<ext.first:return',
      '        capture_support(z,w,guard)\n        ext=z["extension_outer"]\n        if j<ext.first:return')
    s=replace(s,'        n=min(nuclear,key=lambda z:z["cota"])',
      '        evaluate_extra({**globals(),**locals(),"face":face})\n        n=min(nuclear,key=lambda z:z["cota"])')
    ns=dict(vars(module),__name__="solapamiento_fb_sx",__file__=str(HERE/"cribar.py"),
            capture_support=capture,evaluate_extra=evaluate)
    exec(compile(s,str(PREV/"cribar.py"),"exec"),ns)
    old=ns["work"](step,march,table)
    raw=(json.dumps(old,separators=(",",":"),allow_nan=False)+"\n").encode()
    assert hashlib.sha256(raw).hexdigest()==PREV_SHA
    mask=extra.pop("mask")
    rr=module.d.g.r
    assert np.all(rr[mask]<=13.2125000001) and len(support_data)>0
    result=dict(control_sha256=PREV_SHA,prefijo=old["prefijo"],filas=old["filas"],selector=old["selector"],
                soporte=[float(rr[mask].min()),float(rr[mask].max()),int(np.count_nonzero(mask))],
                por_emision=support_data,**extra)
    print("Solapamiento y envolvente",extra,flush=True)
    return result

if __name__=="__main__":
    load().m.m.cont.main(work,HERE/"resultado.json")
