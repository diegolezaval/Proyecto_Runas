"""Read-only audit of the frozen s=30.625 rejection and its emitter ledger."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent/"e8_caras_causal_20261130"
spec=spec_from_file_location("e8_publicado",PARENT/"marchar.py")
driver=module_from_spec(spec);spec.loader.exec_module(driver)
J=244
SHA="101bd717831d1fb67a22cdf3193e00820137513744a64f3ae7740fa1fdbccf48"

def study(step,march,table):
    capture={}; saved={}; before={}
    def trace(z):
        j=z["j"]; mem=z["mem"]; C=z["self"]; cur=z["cur"]
        F=np.linalg.norm(C.shapes*z["best"],axis=1)
        S=cur["cota_Sx"]; fb=cur["fuerza_resto"]
        p3=z["pending3"];p4=z["pending"]
        h3=C.history[-1][3] if p3 is None else p3[0]
        h4=C.history[-1][4] if p4 is None else p4[0][4]
        b3=fb[3] if p3 is None else p3[1]
        b4=fb[4] if p4 is None else p4[1]
        a=np.array([[F[3],b3,S[3]],[F[4],b4,S[4]],[F[4],fb[4],S[4]]])
        b=np.sum(a,axis=1)
        hs=np.array([h3,h4,C.history[-1][4]])
        scales=np.divide(hs,b,out=np.ones_like(hs),where=b!=0.)
        np.testing.assert_allclose(scales,1.,rtol=3e-10,atol=0.)
        a*=scales[:,None]
        num=np.repeat([[mem["pos"],mem["vel"]]],3,axis=0)
        capture[j]=(np.column_stack([a,num]),mem["jump"],scales)
        if j==J:
            kernel=C.E[:j+1,[3,4,4]][::-1]*(z["jm"]/driver.m.variant.P)[:,None]
            a=np.asarray([capture[t][0] for t in range(j+1)])
            a[:-1,2]=a[:-1,1]
            raw3=cur["energia"][3]
            targets=[raw3 if p3 is None else p3[2],cur["energia"][4] if p4 is None else p4[2],z["oldE4"]]
            scales=np.array([z["refsigma"] if p3 is not None else 1.,
                            z["refsigma"] if p4 is not None else 1.,1.])
            acc=a*kernel[:,:,None]*scales[None,:,None]
            np.testing.assert_allclose(acc.sum((0,2)),targets,rtol=8e-12,atol=2e-23)
            saved.update(acc=acc,kernel=kernel,emissions=a,scales=scales,targets=targets,raw3=raw3)
    def before_point(z):
        if z["j"]==J:before["native"]=float(z["val"][3])
    def after_point(z):
        if z["j"]==J:
            ext=z["extension"];cur=z["cur"]
            capture["end"]=(ext,cur["energia"][3],cur["volumen"][3],z["mem"]["oldE4"],z["val"].copy())
    src=(PARENT/"marchar.py").read_text()
    needle='    state=dict(vars(m.variant)'
    injection="""
    for old,new in (
        ('        mem["e8"]=spectral', '        trace_audit(locals())\\n        mem["e8"]=spectral'),
        ('            val=p0(j,rad,entry,cur,state,pt)', '            val=p0(j,rad,entry,cur,state,pt)\\n            before_audit({**locals(),"extension":extension})'),
        ('            return val\\n        def observer', '            after_audit({**locals(),"extension":extension})\\n            return val\\n        def observer'),
    ):
        assert changed.count(old)==1
        changed=changed.replace(old,new)
"""
    assert src.count(needle)==1 and src.count("conjoin=conjoin,record_e8=record)")==1
    src=src.replace(needle,injection+needle).replace("conjoin=conjoin,record_e8=record)",
                 "conjoin=conjoin,record_e8=record,trace_audit=trace_audit,before_audit=before_audit,after_audit=after_audit)")
    state=dict(vars(driver),__name__="e8_audit",trace_audit=trace,before_audit=before_point,after_audit=after_point)
    exec(compile(src,str(PARENT/"marchar.py"),"exec"),state)
    replay=state["study"](step,march,table)
    data=gzip.decompress(b"".join(p.read_bytes() for p in sorted(PARENT.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(data).hexdigest()==SHA
    assert (json.dumps(replay,separators=(",",":"),allow_nan=False)+"\n").encode()==data
    assert replay["rechazo"]["bandas"]==[3] and replay["rechazo"]["j"]==J
    end=replay["filas"][J];assert end["radios"][3]==1e-4
    x,e,f=0,0,0
    ext,e,x,f,val=capture["end"]
    radial=driver.m.d.g.r[driver.m.d.bands[3]]
    A=ext.params; cf=ext.cf
    def grid(E,X,F):
        v=np.sqrt(np.longdouble(E)**2+A[:,1]*np.longdouble(X)**2+A[:,2]*np.longdouble(F)**2)
        return cf*np.asarray(v,float)[:,None]*(1+2e-12)
    def cap(E,X,F):return float(grid(E,X,F).min(axis=0).max())
    g=grid(e,x,f);vmin=g.min(axis=0)
    i=int(vmin.argmax());k=int(g[:,i].argmin())
    assert vmin[i]==ext.middle(J,e,x,f)==val[3]<before["native"]
    target=end["radios"][3]
    def cut(inputs,delta):
        delta=np.asarray(delta)
        if cap(*np.maximum(0,inputs-delta))>target:return None
        lo,hi=0.,1.
        for _ in range(58):
            mid=(lo+hi)/2
            if cap(*np.maximum(0,inputs-mid*delta))<=target:hi=mid
            else:lo=mid
        return hi
    inputs=np.array([e,x,f])
    budgets=[]
    for m,inp in enumerate(inputs):
        proj=np.eye(3)[m]*inp
        z=cut(inputs,proj)
        costs=[inputs.copy(),inputs.copy()]
        costs[0][m]*=1-1e-4;costs[1][m]*=1+1e-4
        budgets.append(dict(recorte_fraccion=z,recorte_abs=None if z is None else float(inp*z),
                            cota_anulando=float(cap(*(inputs-proj))),
                            derivada=(cap(*costs[1])-cap(*costs[0]))/(2e-4*inp)))
    total=saved["acc"].sum(axis=0)
    windows={}
    for n in (1,4,8,16,32,64,96,245):
        periods=saved["acc"][-n:].sum(axis=0)
        delta=np.array([periods[0,1],0.,periods[2,1]])
        windows[n]=dict(terminos=periods.tolist(),max_recorte_realim=list(delta),
                        cota_sin_ambas_realim=cap(*np.maximum(0,inputs-delta)),
                        fraccion_conjunta=cut(inputs,delta),
                        fraccion_E3=cut(inputs,np.array([delta[0],0.,0.])),
                        fraccion_E4_provisional=cut(inputs,np.array([0.,0.,delta[2]])))
    info=dict(fila=end,prefijo=replay["prefijo"],punto_heredado=before["native"],
              cota_intermedia=float(vmin[i]),exceso_rel=float(vmin[i]/target-1),
              r=float(radial[i]),celda=int(driver.m.d.bands[3].start+i),
              familia=k,parametros=np.asarray(A[k],float).tolist(),
              formas_en_celda=g[:,i].tolist(),
              mayorantes_formas=g.max(axis=1).tolist(),
              estados=dict(E3=e,X3=x,E4_provisional=f,E4_comprometido=end["E"][4],E3_provisional=saved["raw3"]),
              cota_si_sustituye_E4_comprometido=cap(e,x,end["E"][4]),
              redistribucion_conjunta=cut(inputs,inputs),
              sensibilidad=budgets,ventanas=windows,fuentes_totales=total.tolist(),
              filas_verificadas=len(replay["filas"]),control_sha256=SHA,
              cronologia=dict(emisiones=saved["emissions"].tolist(),kernel=saved["kernel"].tolist(),
                              multiplicador_final=saved["scales"].tolist(),
                              saltos=[capture[j][1] for j in range(J+1)]))
    print({k:v for k,v in info.items() if k not in ("fila","cronologia","ventanas")},flush=True)
    print("ventanas",windows,flush=True)
    return info

if __name__=="__main__":
    driver.m.m.cont.main(study,HERE/"resultado.json")
