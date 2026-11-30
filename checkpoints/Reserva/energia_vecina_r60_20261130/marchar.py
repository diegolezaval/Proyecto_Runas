"""Causal test of a middle-band FV form combining already available E3 and E2."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json,sys
import numpy as np

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"e8_caras_causal_20261130"
AUDIT=HERE.parent/"banda_media_30625_20261130"
BASIS=HERE.parent/"cota_exterior_20261128"
spec=spec_from_file_location("e8_publicado",PREV/"marchar.py")
driver=module_from_spec(spec);spec.loader.exec_module(driver)
sys.path.insert(0,str(BASIS))
import formas
sys.path.pop(0)
J=244
P=1+2e-12

def packet(folder,sha):
    data=gzip.decompress(b"".join(p.read_bytes() for p in sorted(folder.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(data).hexdigest()==sha
    return json.loads(data)

def joint_forms():
    path=BASIS/"formas.py"
    a=path.read_text()
    needle="weights[3 if band==4 else 4,cut]"
    assert a.count(needle)==1
    q=dict(vars(formas),__name__="forma_E2")
    exec(compile(a.replace(needle,"weights[2,cut]"),str(path),"exec"),q)
    return q["coefficient"]

def study(step,march,table):
    audit=packet(AUDIT,"5447148f1ae3ed1ad480203f7cba353108eb4404cae1475a97deef759d6d4e02")
    old=packet(PREV,"101bd717831d1fb67a22cdf3193e00820137513744a64f3ae7740fa1fdbccf48")
    d=driver.m.d
    assert d is formas.d
    cf,margin=joint_forms()(3,80,0.,1.)
    assert margin>0
    for n in (80,160,320,640,1000):
        cf0,m0=formas.coefficient(3,n,0.)
        collar=float((cf0*np.float64(audit["estados"]["E3"])*P).max())
        assert collar>audit["fila"]["radios"][3] and m0>0
        if n==80:assert collar==audit["cota_intermedia"]
    ext=driver.m.Extended()
    sl=d.bands[3]
    radial=d.g.r[sl]
    def envelope(e3,x3,e4,e2):
        e3,x3,e4,e2=map(np.longdouble,(e3,x3,e4,e2))
        old_grid=ext.cf*np.asarray(np.sqrt(e3**2+ext.params[:,1]*x3**2+ext.params[:,2]*e4**2),float)[:,None]*P
        new_grid=cf*float(np.sqrt(e3**2+e2**2))*P
        mixed=np.minimum(old_grid.min(axis=0),new_grid)
        i=int(mixed.argmax())
        return float(mixed[i]),float(old_grid.min(axis=0).max()),float(new_grid.max()),float(radial[i])
    a=audit["fila"]; e=a["E"]
    e4=audit["estados"]["E4_provisional"]
    gate=envelope(e[3],a["X"][3],e4,e[2])
    assert gate[0]<a["radios"][3] and gate[1]==a["punto"][3]
    log={}
    def add(z):
        j=z["j"]
        if j<J:return
        # Only the scalar point conversion changes. No new energy emission,
        # shift, floor, physical term, or modification of the accepted history.
        assert z["state"].floor==formas.ext.floor
        cur=z["cur"];x=cur["volumen"];e=cur["energia"];v=z["val"]
        f=envelope(e[3],x[3],z["mem"]["oldE4"],e[2])
        before=float(v[3])
        v[3]=min(before,f[0])
        log[j]=dict(E2=e[2],E3=e[3],X3=x[3],E4_provisional=z["mem"]["oldE4"],antes=before,
                    combinado=f[0],envolvente_vieja=f[1],nueva_pura=f[2],r=f[3],punto=float(v[3]))
    src=(PREV/"marchar.py").read_text()
    k='    state=dict(vars(m.variant)'
    inject="""
    needle='            states[j]=dict(t='
    assert changed.count(needle)==1
    changed=changed.replace(needle,'            convert_mid(locals())\\n'+needle)
"""
    assert src.count(k)==1 and src.count("conjoin=conjoin,record_e8=record)")==1
    src=src.replace(k,inject+k).replace("conjoin=conjoin,record_e8=record)","conjoin=conjoin,record_e8=record,convert_mid=convert_mid)")
    state=dict(vars(driver),__name__="e8_E2",convert_mid=add)
    exec(compile(src,str(PREV/"marchar.py"),"exec"),state)
    causal=state["study"](step,march,table)
    assert all(causal[k][:J]==old[k][:J] for k in ("filas","detalles"))
    assert causal["E8"]["serie"][:J]==old["E8"]["serie"][:J]
    passed=causal["filas"][J]
    assert passed["aceptado"] and passed["entrada"]==a["entrada"] and passed["radios"]==a["radios"]
    assert passed["punto"][:3]+passed["punto"][4:]==a["punto"][:3]+a["punto"][4:]
    assert passed["E"]==a["E"] and passed["X"]==a["X"]
    assert log[J]["antes"]==a["punto"][3] and log[J]["combinado"]==gate[0] and log[J]["punto"]==passed["punto"][3]
    print("margen",margin,"contraste congelado",gate,"nuevo prefijo",causal["prefijo"],flush=True)
    return dict(control_anterior=old["prefijo"],activacion=J,incambiadas=J,
                forma=dict(celdas_collar=80,coef_E3=1.,coef_E2=1.,margen_FV=margin),
                prueba_congelada=gate,seguimiento=log,causal=causal)

if __name__=="__main__":
    driver.m.m.cont.main(study,HERE/"resultado.json")
