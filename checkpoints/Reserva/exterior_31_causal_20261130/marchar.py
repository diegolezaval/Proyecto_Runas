"""Install the previous frozen certificate without changing the causal selector."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import hashlib
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
CTRL=HERE.parent/"caras_025_causal_20261130"
spec=spec_from_file_location("caras_publicadas",CTRL/"marchar.py")
native=module_from_spec(spec);spec.loader.exec_module(native)
m,d=native.m,native.d
ON=247
PROFILE=(206.,250.,.15)
ALPHA=16.
PREV="40c9a1c9bab0580229256f076cc39ec94ad0865fa1356302749d4b5d37cb94dc"
GATE="83290f9b6c0996a541a8764055b9ee7c9ca56d512053ee12c267dd538b32709a"
FAR="34c9b5287ac6b759620643cb73f6d9a03ffc60a6a69f9848f0697f2fcdd794c1"

def study(step,march,table):
    previous=native.packet(CTRL,PREV)
    old=previous["causal"]
    gate=native.packet(HERE.parent/"fv_collar_31_20261130",GATE)
    frozen=native.packet(HERE.parent/"formas_exterior_31_20261130",FAR)
    assert old["rechazo"]["j"]==ON and old["rechazo"]["fila"]==gate["fila_fija"]==frozen["fila_fija"]
    assert old["prefijo"]==ON*d.h and gate["E6_sola"]["todas_las_bandas"]
    q=m.variant.q
    r=d.g.r; rx=r[d.bands[4]]; W0=d.geometry()[0]
    left,right,decay=PROFILE
    w=np.exp(-decay*np.maximum.reduce([left-r,r-right,0*r]))
    root=np.sqrt(w)
    P=m.variant.P; guard=m.P
    edge=d.loc.face[:-1]*np.diff(w)**2/(w[:-1]+w[1:])
    rate=float(.5*np.sqrt(max((np.r_[edge,0]+np.r_[0,edge])/(d.g.w*w)))*P)
    expected=next(a for a in frozen["presupuestos"] if a["perfil"]==list(PROFILE))
    assert rate==expected["tasa"]
    ker=d.causal.gains(rate,np.arange(320))[1]
    s=d.floor_operator()[2].max(axis=1)>0
    fac=float(max(root/W0[4]))*P
    sx_fac=float(max((root/W0[4])[s]))*P
    masks=np.array([max(root[b]) for b in d.bands])
    cf,margin=q.conversion(W0[4]**2+ALPHA*w,1.,ALPHA)
    stop,p,*_=gate["parametros_E6"]
    w6=next(a[2] for a in q.geometry()[2] if a[:2]==(stop,p))
    cf6,margin6=q.conversion(w6,1.,1.)
    assert margin6==gate["E6_sola"]["margen_FV"]
    hist=[]; rows=[]
    def propose(z):
        j=z["j"]; mem=z["mem"]; X=z["X"]
        assert j==len(hist)
        fb=min(z["chosen"][0]*fac,float(np.linalg.norm(masks*mem["rem"]*X))*P)
        dual=None
        if z["pair"] is not None:
            W=z["W"]; b=X**2; ext=z["extension_outer"]
            if j>=ext.first:
                loc=np.stack([v["w"] for v in z["models"]])
                outer=loc.copy();outer[:,:ext.o]=0.
                W=np.vstack([W,outer,loc*ext.floor])
                b=np.r_[b,guard*z["first"]**2/.189,guard*np.asarray(mem["energias"])**2]
                assert ext.checked[j]>0.
            c=w*z["gain"]**2;u=z["u"];hit=(c>0)&(u>0)
            if np.any(hit):
                A=W[:,hit];c=c[hit];u=u[hit]
                div=np.maximum(b,1e-300); obj=c*u; scale=obj.max()
                fit=linprog(-obj/scale,A_ub=(A*u)/div[:,None],b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
                if fit.success:
                    lam=np.maximum(0.,-fit.ineqlin.marginals)*(scale/div)
                    f,dual=m.variant.ext.evaluate_dual(A,b,c,u,lam)
                    assert dual>=0
                    fb=min(fb,f)
        terms=[float(np.linalg.norm(root*z["best"]))*P,fb,z["cur"]["cota_Sx"][4]*sx_fac,mem["pos"],mem["vel"]]
        em=float(sum(terms))
        mem["far31"]=dict(fuentes=terms,emision=em,energia=float((ker[:j+1][::-1]*z["jm"])@np.r_[hist,em]),
                          salto=mem["jump"],margen_dual=dual)
    def combine(z,prior):
        j=z["j"]
        if j<ON:return prior
        mem=z["mem"]; ext=mem["detail2"]
        assert ext is not None and ext["piso"]>0.
        meta=mem["far31"]
        norm=float(np.sqrt(z["E"][4]**2+ALPHA*np.longdouble(meta["energia"])**2))*P
        v0=cf*norm
        v6=cf6*(mem["energias"][0]*P)
        together=np.minimum.reduce([prior,v0,v6])
        k=int(together.argmax())
        meta.update(antes=float(prior.max()),conjunto=float(together[k]),r=float(rx[k]),piso=ext["piso"],
                    e6=mem["energias"][0],e4=float(z["E"][4]),cota_collar=float(v6[0]))
        return together
    def record(j,ok,meta):
        assert j==len(rows)==len(hist)
        rows.append(dict(j=j,aceptada=bool(ok),**meta))
        if ok:hist.append(meta["emision"])
    def patch_motor(src):
        # The prior driver's local 'conjoin' already records the original E8.
        # Wrap its returned array before the motor takes a maximum.
        anchors=(
            ('        mem["e8"]=spectral','        propose_far31({**locals(),"extension_outer":extension})\n'),
            ('orig=conjoin(locals())', 'orig=combine_far31(locals(),conjoin(locals()))'),
            ('            record_e8(j,ok,mem["e8"])','            record_far31(j,ok,mem["far31"])\n'),
        )
        for i,(a,b) in enumerate(anchors):
            assert src.count(a)==(2 if i==1 else 1)
            src=src.replace(a,b if i==1 else b+a)
        return src
    src=(CTRL/"marchar.py").read_text()
    # The two preceding drivers build the motor through nested, checked source transformations.
    # Carry these callbacks through those same scopes; no canonical file is mutated.
    a="    inject+='''"
    assert src.count(a)==1
    pivot='    for anchor,insert in ('
    assert src.count(pivot)==1
    src=src.replace(pivot,'    changed=patch_far31(changed)\n'+pivot)
    pivot=',save_transport=save_transport)'
    assert src.count(pivot)==2
    chain=',patch_far31=patch_far31,propose_far31=propose_far31,combine_far31=combine_far31,record_far31=record_far31'
    src=src.replace(pivot,',save_transport=save_transport'+chain+')')
    assert src.count("save_transport=save)")==1
    src=src.replace("save_transport=save)","save_transport=save"+chain+")")
    scope=dict(vars(native),__name__="caras_y_exterior31",patch_far31=patch_motor,
               propose_far31=propose,combine_far31=combine,record_far31=record)
    exec(compile(src,str(CTRL/"marchar.py"),"exec"),scope)
    result=scope["study"](step,march,table)
    c=result["causal"]
    assert c["filas"][:ON]==old["filas"][:ON] and c["detalles"][:ON]==old["detalles"][:ON]
    assert c["E8"]["serie"][:ON]==old["E8"]["serie"][:ON]
    assert result["transporte025"]["filas"][:ON]==previous["transporte025"]["filas"][:ON]
    pre=np.asarray([x["fuentes"] for x in rows[:ON]])
    published=np.asarray([x["terms"][1] for x in frozen["filas"][:ON]])
    np.testing.assert_allclose(pre,published,rtol=7e-12,atol=2e-23)
    assert c["filas"][ON]["entrada"]==old["filas"][ON]["entrada"]
    assert len(rows)==len(c["filas"]) and len(hist)*d.h==c["prefijo"]
    for i,(meta,f) in enumerate(zip(rows,c["filas"])):
        assert meta["aceptada"]==f["aceptado"] and meta["salto"]==f["salto"]
        if i>=ON:
            assert meta["conjunto"]<=meta["antes"] and f["punto"][4]<=meta["conjunto"]
    final=c["filas"][ON]
    print("paso 31",final,"formas",rows[ON],"prefijo",c["prefijo"],flush=True)
    result["exterior31"]=dict(activacion=ON,filas_sin_cambios=ON,perfil=PROFILE,alpha=ALPHA,tasa=rate,
        margen_FV_meseta=margin,margen_FV_E6=margin6,confirmadas=len(hist),serie=rows,
        contraste_31=dict(aceptada=final["aceptado"],mismos_radios=final["radios"]==old["filas"][ON]["radios"]),
        congelado=gate["E6_sola"]["conjunto"])
    return result

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
