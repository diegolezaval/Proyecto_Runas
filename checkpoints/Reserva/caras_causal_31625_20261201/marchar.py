"""Causal replay of the previously screened right-tail, middle, and exterior variants."""
from pathlib import Path
from importlib.util import module_from_spec,spec_from_file_location
from types import ModuleType
import numpy as np
import sys, math

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"doble_causal_315_20261130"
FROZEN=HERE.parent/"caras_asimetricas_31625_20261201"
GRAM=HERE.parent/"sx_gram_31625_20261201"
P="ad4c1010ce136005059d020d82033e98afacb375b312caf2aabfbcc3c997d3d8"
G="ee1b7d80905bea05ce43809e904d3480e7a25b4d5d1db7dc3c2fe89871f16f30"
ON=215
MIDDLE=252
GRAM_ON=157
EARLY=185
MOD="_runica_asy31625_hooks"

def load(name,path):
    s=spec_from_file_location(name,path);o=module_from_spec(s);s.loader.exec_module(o);return o
prior=load("causal_315_publicado",PRIOR/"marchar.py")
gram=load("gram_anterior",GRAM/"cribar.py")
m,d=prior.m,prior.d
face=m.variant.face

def replace(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

def study(step,march,table):
    old=prior.baseline.packet(PRIOR,P)
    frozen=prior.baseline.packet(FROZEN,G)
    assert frozen["selector"]==old["causal"]["rechazo"]["fila"]
    pick=next(q for q in frozen["perfiles"] if q["perfil"]==[.25,.305])
    contrast=next(q for q in pick["pruebas"] if q["ventana"]==64)
    assert contrast["pasa"] and ON==old["activacion"]["caras"]
    _,_,_,bk=face.prepare(None)
    r=d.g.r; l,h=r[bk[0]["plateau"]]
    support=np.flatnonzero(np.any(d.floor_operator()[1]!=0,axis=(1,2)))
    w=np.exp(-.25*np.maximum(l-r,0.)-.305*np.maximum(r-h,0.))
    root=np.sqrt(w)
    w0=np.exp(-.25*np.maximum(l-r,0.)-.25*np.maximum(r-h,0.))
    assert np.all(w<=w0) and r[support[-1]]<=h
    np.testing.assert_array_equal(root[support],np.sqrt(w0[support]))
    rate=face.rate(w)*face.P
    assert rate==pick["tasa"]==old["transporte025"]["tasa"]
    kernel=d.causal.gains(rate,np.arange(320))[1]*face.P
    shapes=d.geometry()[0]
    ratio=float(max(root/shapes[1]))*face.P
    masks=np.array([max(root[x]) for x in d.bands])*face.P
    q=m.variant.q
    w7=np.exp(-.25*np.maximum.reduce([r[q.sl.start]-r,r-208.,0*r]))
    c7,margin7=q.conversion(w7,1.,1.)
    assert margin7>0
    gd={}; pending={}; log=[]; hist=[]
    def cap(j,cr):
        if j<GRAM_ON:return
        if "fn" not in gd:
            gd["w"]=face.core.w.copy()
            gd["fn"],gd["meta"]=gram.assemble(d,face,root)
        np.testing.assert_array_equal(face.core.w,gd["w"])
        val,witness=gd["fn"](*(cr[k] for k in ("D","Q","beta")))
        assert val>=witness
        gd.update(j=j,val=val*face.P)
    def propose(loc,certify_FB):
        z=loc["z"]; j=z["j"]; terms=loc["terms"]; mem=z["mem"]
        assert len(hist)==len(log)==j
        F=min(float(terms[0]),float(np.linalg.norm(root*z["best"]))*face.P)
        X=z["X"]
        fb=min(float(terms[1]),float(np.linalg.norm(masks*mem["rem"]*X)),float(z["cur"]["fuerza_resto"][1]*ratio))
        bound=None; early=None
        if z["pair"] is not None:
            if j>=EARLY:
                # Symmetric published-style dual is transferable by w <= w0.
                fb,early=certify_FB(z,w0,fb)
            fb,bound=certify_FB(z,w,fb)
        Sx=float(terms[2])
        if j>=GRAM_ON:
            assert gd["j"]==j
            Sx=min(Sx,gd["val"])
        sources=[F,float(fb),float(Sx),*terms[3:]]
        em=float(sum(sources))
        jumps=np.asarray(z["all_hist"])[:,2]
        mult=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]
        E=float((kernel[:j+1][::-1]*mult)@np.r_[hist,em])
        assert np.isfinite(E) and E>=0
        pending[j]=dict(j=j,fuentes=sources,emision=em,energia=E,salto=mem["jump"],
                       margen_FB=(bound or {}).get("margen"),margen_FB_simetrico=(early or {}).get("margen"))
    def use(gamma,mem,old_floor):
        j=mem["j"]; trace=pending[j]
        assert j>=ON
        value=float(gamma*trace["energia"]*face.P)
        trace.update(cara_control=float(old_floor),cara_asimetrica=value,cara_aplicada=min(value,old_floor))
        return value
    def save(j,ok):
        assert j==len(log)==len(hist)
        row=pending.pop(j)
        assert (j>=ON)==("cara_aplicada" in row)
        log.append(dict(aceptada=bool(ok),**row))
        if ok:hist.append(row["emision"])
    def exterior(z,together):
        if z["j"]<MIDDLE:return together
        mem=z["mem"]
        val=c7*(mem["energias"][1]*m.variant.P)
        assert np.all(np.isfinite(val)) and mem["detail2"]["piso"]>0
        mem["far31"]["E7_pura"]=dict(cota_max=float(val.max()),energia=float(mem["energias"][1]),margen=margin7)
        return np.minimum(together,val)
    hook=ModuleType(MOD)
    hook.run_cap=cap;hook.run_propose=propose;hook.run_use=use;hook.run_save=save;hook.run_E7=exterior
    rd=Path.read_text
    seen={}
    def read(path,*a,**kwargs):
        t=rd(path,*a,**kwargs)
        if path.name!="marchar.py":return t
        par=path.parent.name
        if par=="caras_025_causal_20261130":
            seen[par]=seen.get(par,0)+1
            t=replace(t,'from pathlib import Path',f'from pathlib import Path\nfrom {MOD} import run_cap,run_propose,run_use,run_save')
            t=replace(t,'            np.testing.assert_array_equal(face.core.w,old_w[0])',
                '            np.testing.assert_array_equal(face.core.w,old_w[0])\n            run_cap(j,cr)')
            t=replace(t,'    def use(self,mem,base):','        run_propose(locals(),certify_FB)\n    def use(self,mem,base):')
            t=replace(t,'        val=min(base,cand)','        val=min(base,cand,run_use(self.gamma,mem,min(base,cand)))')
            t=replace(t,'    def save(j,ok,z):','    def save(j,ok,z):\n        run_save(j,ok)')
        elif par=="exterior_31_causal_20261130":
            seen[par]=seen.get(par,0)+1
            t=replace(t,'from pathlib import Path',f'from pathlib import Path\nfrom {MOD} import run_E7')
            t=replace(t,'        k=int(together.argmax())','        together=run_E7(z,together)\n        k=int(together.argmax())')
        return t
    text=rd(PRIOR/"marchar.py")
    text=replace(text,'    def enhance_middle(faces):',
      '''    src=replace(src,'def envelope(e3,x3,e4,e2,stage=0):',
                 'def envelope(e3,x3,e4,e2,stage=0):')
    src=replace_mid(src)
    def enhance_middle(faces):''')
    def replace_mid(t):
        pivot='    def envelope(e3,x3,e4,e2,stage=0):'
        t=replace(t,pivot,'    cf16384,margin16384=joint_forms()(3,80,0.,16384.)\n    assert margin16384>0\n'+pivot)
        pivot='        i=int(mixed.argmax())'
        t=replace(t,pivot,'        if stage>=252:mixed=np.minimum(mixed,cf16384*float(np.sqrt(e3**2+16384*np.longdouble(e2)**2))*P)\n'+pivot)
        pivot='    src=(PREV/"marchar.py").read_text()'
        return replace(t,pivot,'        if j>=252:log[j].update(alpha_E2=16384.,margen_FV_E2=margin16384)\n'+pivot)

    ns=dict(vars(prior),__name__="causal_31625",replace_mid=replace_mid)
    exec(compile(text,str(PRIOR/"marchar.py"),"exec"),ns)
    assert MOD not in sys.modules
    sys.modules[MOD]=hook;Path.read_text=read
    try:result=ns["study"](step,march,table)
    finally:
        Path.read_text=rd
        del sys.modules[MOD]
    assert seen=={"exterior_31_causal_20261130":1,"caras_025_causal_20261130":1}
    c=result["causal"]; oldc=old["causal"]
    for k in ("filas","detalles"):
        assert c[k][:ON]==oldc[k][:ON],k
    assert c["E8"]["serie"][:ON]==oldc["E8"]["serie"][:ON]
    assert len(log)==len(c["filas"]) and len(hist)*d.h==c["prefijo"]
    assert all(x["aceptada"]==y["aceptado"] for x,y in zip(log,c["filas"]))
    for j,row in enumerate(log):
        assert row["salto"]==c["filas"][j]["salto"]
        if j>=ON:
            assert row["cara_aplicada"]==c["detalles"][j]["caras"][1]
            assert row["cara_aplicada"]<=row["cara_control"]
        if j<ON:
            # No archived decision is used to form the new trajectory.
            a=frozen["emisiones"][str(j)][0]["fuentes"]
            if j<GRAM_ON:
                np.testing.assert_allclose(row["fuentes"],a,rtol=2e-11,atol=5e-22)
    assert any(x["cara_aplicada"]<x["cara_control"] for x in log[ON:])
    if len(log)>MIDDLE:
        j=MIDDLE
        assert result["seguimiento"][j]["alpha_E2"]==16384.
        assert result["exterior31"]["serie"][j]["E7_pura"]["margen"]==margin7
        assert result["seguimiento"][j]["punto"]==c["filas"][j]["punto"][3]
    result["ajuste_asimetrico"]=dict(perfil=[.25,.305],tasa=rate,activacion=ON,activacion_Gram=GRAM_ON,
        activacion_FB=EARLY,activacion_espacial=MIDDLE,filas_iguales=ON,guardas_Gram=gd["meta"],
        congelado=contrast,filas=log)
    print("CAUSAL",c["prefijo"],"fila",c["filas"][min(MIDDLE,len(log)-1)],"rechazo",c["rechazo"],flush=True)
    return result

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
