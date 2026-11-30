"""Causal installation of the independently screened 0.25/0.25 face weight."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from types import SimpleNamespace
import gzip,hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent/"energia_vecina_r60_20261130"
SCREEN=HERE.parent/"transporte_caras_30875_20261130"
spec=spec_from_file_location("E2E3_publicado",PARENT/"marchar.py")
native=module_from_spec(spec);spec.loader.exec_module(native)
m=native.driver.m
face=m.variant.face
d=m.d
ON=215
PROJ=151
OLD="c9ec7168cfb548b10abb8695dac45b8c70592f255ad480c600f574c35d7cae87"
GATE="3c8b35a01c04f8696df41a3a3c00fb97be722de950c11983534148956c9b7e3b"

def packet(folder,sha):
    p=gzip.decompress(b"".join(f.read_bytes() for f in sorted(folder.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(p).hexdigest()==sha
    return json.loads(p)

def study(step,march,table):
    old=packet(PARENT,OLD)["causal"]
    screen=packet(SCREEN,GATE)
    gate=screen["evaluados"][1]
    assert gate["perfil"]==[.25,.25] and gate["ventanas"]["32"]["pasaria"]
    assert ON==len(screen["filas"])-32
    cls=face.cls; cap0=cls.caps
    current={};cert=[];old_w=[];history=[];log=[];pre_diff={}
    _,_,_,bk=face.prepare(None)
    B=bk[0];shapes,rates=d.geometry()
    r=d.g.r;left,right=r[B["plateau"]]
    assert [left,right]==screen["meseta"]
    w=np.exp(-.25*np.maximum(left-r,0.)-.25*np.maximum(r-right,0.))
    root=np.sqrt(w)
    assert np.all(w[B["plateau"][0]:B["plateau"][1]+1]==1.)
    support=np.flatnonzero(np.any(d.floor_operator()[1]!=0,axis=(1,2)))
    assert support[-1]<d.bands[1].stop
    rate=face.rate(w)*face.P
    assert rate==gate["tasa"]
    kernel=d.causal.gains(rate,np.arange(320))[1]*face.P
    masks=np.array([max(root[s]) for s in d.bands])*face.P
    ratio=float(max(root/shapes[1]))*face.P
    shift=float(max((root/shapes[1])[support]))*face.P
    nominal=face.core.w.copy()
    def capture(self,j,radii,row,cr):
        out=cap0(self,j,radii,row,cr)
        if out is not None and j>=PROJ:
            current.update(j=j,cr={k:cr[k] for k in ("D","Q","beta")})
            if not cert:
                assert max(abs(face.core.w-nominal))>.001 and np.all(face.core.w[support]>0)
                old_w.append(face.core.w.copy())
                start=int(support[0]);mid=int(np.searchsorted(r,10.));stop=int(support[-1])+1
                arr=shapes.copy();arr[1]=root
                proxy=SimpleNamespace(o=d.o,geometry=lambda:(arr,rates),floor_operator=d.floor_operator,
                                      bands=(slice(start,mid),slice(mid,stop)))
                cert.extend(face.proj.setup(proxy,face.core))
            np.testing.assert_array_equal(face.core.w,old_w[0])
        return out
    def propose(z):
        j=z["j"];mem=z["mem"];cur=z["cur"];X=z["X"];pair=z["pair"]
        assert len(history)==j
        F=float(np.linalg.norm(root*z["best"]))*face.P
        fb=min(cur["fuerza_resto"][1]*ratio,float(np.linalg.norm(masks*mem["rem"]*X)))
        guard=None
        if pair is not None:
            cap,guard=m.variant.ext.dual(z["W"],X**2,w*z["gain"]**2,z["u"],1)
            assert guard>=0.
            fb=min(fb,cap)
        sx=cur["cota_Sx"][1]*shift
        if current.get("j")==j:sx=min(sx,face.proj.cap(cert,current["cr"])*face.P)
        terms=[F,fb,float(sx),mem["pos"],mem["vel"]]
        e=float(sum(terms))
        jumps=np.asarray(z["all_hist"])[:,2]
        mult=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]
        val=float((kernel[:j+1][::-1]*mult)@np.r_[history,e])
        if j<ON:
            old_terms=np.array(screen["filas"][j]["emisiones"][1])
            np.testing.assert_allclose(np.array(terms)[[0,3,4]],old_terms[[0,3,4]],rtol=5e-12,atol=1e-24)
            pre_diff[j]=float(np.sum(abs(np.array(terms)-old_terms)))
            assert mem["jump"]==screen["filas"][j]["salto"]
        mem["tr025"]=dict(energia=val,emision=e,fuentes=terms,salto=mem["jump"],margen_dual=guard)
    def use(self,mem,base):
        if mem["j"]<ON:return base
        cand=self.gamma*mem["tr025"]["energia"]*face.P
        val=min(base,cand)
        mem["tr025"].update(cara_original=float(base),cara_nueva=float(cand),cara_aplicada=float(val))
        return val
    def save(j,ok,z):
        assert j==len(log)==len(history)
        if j>=ON:assert z["cara_aplicada"]<=z["cara_original"]
        log.append(dict(j=j,aceptado=bool(ok),**z))
        if ok:history.append(z["emision"])
    src=(PARENT/"marchar.py").read_text()
    k='    assert src.count(k)==1 and src.count("conjoin=conjoin,record_e8=record)")==1'
    assert src.count(k)==1
    addition=r"""    inject+='''
    for anchor,insert in (
        ('        mem["e8"]=spectral','        propose_transport(locals())\\n'),
        ('        mem["caras"]=[float(base),float(new),float(self.gamma)]','        new=use_transport(self,mem,new)\\n'),
        ('            record_e8(j,ok,mem["e8"])','            save_transport(j,ok,mem["tr025"])\\n'),
    ):
        assert changed.count(anchor)==1
        changed=changed.replace(anchor,insert+anchor)
'''
"""
    src=src.replace(k,addition+k)
    k='"conjoin=conjoin,record_e8=record,convert_mid=convert_mid)"'
    assert src.count(k)==1
    src=src.replace(k,k[:-2]+',propose_transport=propose_transport,use_transport=use_transport,save_transport=save_transport)"')
    k='__name__="e8_E2",convert_mid=add)'
    assert src.count(k)==1
    src=src.replace(k,k[:-1]+',propose_transport=propose_transport,use_transport=use_transport,save_transport=save_transport)')
    start=src.index('    assert all(causal[k][:J]')
    stop=src.index('    print("margen"',start)
    assert start<stop
    src=src[:start]+src[stop:]
    scope=dict(vars(native),__name__="E2E3_tr025",propose_transport=propose,use_transport=use,save_transport=save)
    exec(compile(src,str(PARENT/"marchar.py"),"exec"),scope)
    cls.caps=capture
    try:result=scope["study"](step,march,table)
    finally:cls.caps=cap0
    causal=result["causal"]
    assert all(causal[k][:ON]==old[k][:ON] for k in ("filas","detalles"))
    assert causal["E8"]["serie"][:ON]==old["E8"]["serie"][:ON]
    assert len(log)==len(causal["filas"]) and len(history)*m.d.h==causal["prefijo"]
    assert all("cara_aplicada" not in q for q in log[:ON])
    assert any(q["cara_aplicada"]<q["cara_original"] for q in log[ON:])
    for j,(q,row,detail) in enumerate(zip(log,causal["filas"],causal["detalles"])):
        assert q["aceptado"]==row["aceptado"]
        if j>=ON:assert detail["caras"][1]==q["cara_aplicada"]
    # Bound the cumulative difference between separately certified LP
    # proposals and projection caps before activation, in energy units.
    final=min(len(log)-1,246)
    assert list(pre_diff)==list(range(ON)) and ON<=final
    multipliers=np.r_[np.cumprod(np.array([q["salto"] for q in log[:final+1]])[:0:-1])[::-1],1.]
    pre_bound=float((kernel[:final+1][::-1]*multipliers)[:ON]@np.array(list(pre_diff.values())))
    assert pre_bound<1e-7
    transition=causal["filas"][ON]
    assert transition["entrada"]==old["filas"][ON]["entrada"]
    result["activacion"]=dict(caras=ON,conversion_media=result["activacion"])
    result["incambiadas"]=ON
    result["control_anterior"]=old["prefijo"]
    result["transporte025"]=dict(perfil=gate["perfil"],meseta=screen["meseta"],tasa=rate,proyeccion=PROJ,
                prueba_fija=gate["ventanas"]["32"],diferencia_prefijo_energia=pre_bound,confirmadas=len(history),certificados=cert,filas=log)
    print("nuevo prefijo",causal["prefijo"],"rechazo",causal["rechazo"],flush=True)
    return result

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
