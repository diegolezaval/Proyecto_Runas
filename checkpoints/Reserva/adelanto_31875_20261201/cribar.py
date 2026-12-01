"""Adelanto en trayectoria fija; captura el mínimo real del trabajo y la carga."""
import copy,gzip,json
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"transporte_31875_20261201"
PSHA="b80692664e8f12869b14551f7262e74267b8b3fc0526bb8b7fdff16f89d6b7c3"
ON=190
CMP=163
def load(path):
    s=spec_from_file_location("transporte_publicado",path); o=module_from_spec(s);s.loader.exec_module(o);return o
prev=load(PRIOR/"cribar.py")
base,rec,d=prev.base,prev.rec,prev.d
KEYS=("D","Q","beta")
PAD=1+2e-11

def work(step,march,table):
    raw=gzip.decompress((PRIOR/"resultado.json.gz").read_bytes())
    assert rec.sha(raw)==PSHA
    old=json.loads(raw)
    memo={}; past=[]; prelim=[]; history=[]
    def state(v):return np.array([v[k] for k in KEYS])
    def ledger(model,z,D0,args):
        w=z["trabajo_conjunto"]
        I,Z,T,C=(float(w[k]) for k in ("interior","transicion","caras","conjunto"))
        F=args[-2];row=args[-3];x=args[1];o=d.o
        sep=F+z["no_lineal"]+T
        joint=float(PAD*(np.longdouble(F)+C))
        win=min(sep,joint)
        terms=np.array([win,o.kc*z["dq"],d.p.op*row["pos"],row["vel"],o.eps*(model.uw@x)])
        reconstructed=D0+d.h*sum(terms)
        np.testing.assert_allclose(reconstructed,z["D"],atol=2e-20,rtol=2e-12)
        assert np.isclose(z["trabajo_carga"],terms[1],rtol=3e-12,atol=1e-24)
        if joint<=sep:
            n=np.hypot(I,Z+T)
            a=PAD*C/n if n else 0.
            partition=[PAD*F,a*I*I/n if n else 0.,a*Z*(Z+T)/n if n else 0.,a*T*(Z+T)/n if n else 0.]
        else:
            n=z["no_lineal"];partition=[F,I*I/n if n else 0.,Z*Z/n if n else 0.,T]
        np.testing.assert_allclose(sum(partition),win,atol=1e-22,rtol=3e-12)
        return dict(D=float(z["D"]),D0=float(D0),fuentes=terms.tolist(),trabajo=partition,
                    rama="conjunto" if joint<=sep else "separado",I=I,Z=Z,cara=T,
                    dq=float(z["dq"]),punto=float(z["punto"]),residuo=float(z["D"]-reconstructed))
    def early(self,refine0,args,j,incoming,initial,active,bounds,value,energy):
        if j<CMP:return
        assert memo["j"]==j
        alt=float(self.gamma*memo["E96"]*prev.face.P)*base.GUARD
        e0=float(self.gamma*energy*prev.face.P)*base.GUARD
        assert alt<=e0+1e-24
        if j<ON:
            assert value<alt
            memo["early"]=dict(j=j,antes=value,propuesta=alt,aplicada=value,sin_efecto=True)
            return
        enter=np.asarray(incoming) if j==ON else np.asarray(history[-1]["aceptado_D_Q_beta"])
        assert np.all(enter<=np.asarray(bounds)+1e-15)
        a=copy.copy(self);a.D,a.Q,a.beta=enter
        cap=min(value,alt);a.face_bound=lambda *_:cap
        trial=refine0(a,*args[:-1],float(enter[2]))
        assert cap==trial["trabajo_conjunto"]["caras"]
        candidate=np.minimum(state(trial),np.minimum(state(initial),state(active)))
        assert trial["punto"]<=active["punto"]+1e-15 and np.all(state(trial)<=state(active)+1e-15)
        original=ledger(self,active,bounds[0],args)
        proposed=ledger(a,trial,enter[0],args)
        memo["early"]=dict(j=j,antes=value,propuesta=alt,aplicada=cap,sin_efecto=False,
                           E96=memo["E96"],E_previo=energy,entrada=enter.tolist(),aceptado_D_Q_beta=candidate.tolist(),
                           control=original,nuevo=proposed)
    def emit(j,mem):
        memo.clear()
        memo.update(j=j,E96=mem["E96"])
    def save(j,ok):
        if j<CMP:return
        v=memo["early"].copy()
        assert v["j"]==j
        if j<ON:
            assert ok
            prelim.append(v)
        else:history.append(dict(aceptada=bool(ok),**v))
    t=(PRIOR/"cribar.py").read_text()
    rep=base.prior.replace
    t=rep(t,'    def prop(self,refine0,args,j,incoming,initial,active,bounds,value,energy):',
            '        capture_emission(j,memo)\n    def prop(self,refine0,args,j,incoming,initial,active,bounds,value,energy):')
    t=rep(t,'        memo["control"]=dict(', '        advance_early(self,refine0,args,j,incoming,initial,active,bounds,value,energy)\n        memo["control"]=dict(')
    t=rep(t,'        if ok:\n            past.append(memo.copy())','        capture_result(j,ok)\n        if ok:\n            past.append(memo.copy())')
    pivot='    ns=dict(vars(base),__name__="transporte_verificado",capturar=capture,emitir=emission,propagar=prop,apartar=save)'
    inject=r'''    src=rep(src,'        if j<FACE:return initial',
        '        if j<FACE:\n            antes=float(initial["trabajo_conjunto"]["caras"])\n            early_call(self,refine0,args,j,incoming,initial,initial,incoming,antes,energy)\n            return initial')
'''
    t=rep(t,pivot,inject+pivot[:-1]+',early_call=advance_early)')
    ns=dict(vars(prev),__name__="adelanto_31875",capture_emission=emit,advance_early=early,capture_result=save)
    exec(compile(t,str(PRIOR/"cribar.py"),"exec"),ns)
    result=ns["work"](step,march,table)
    assert rec.sha(rec.serialize(result))==PSHA
    assert len(prelim)==ON-CMP and len(history)==prev.J+1-ON
    assert all(q["aceptada"] for q in history[:-1]) and not history[-1]["aceptada"]
    start=next(x["j"] for x in history if x["j"]<base.FACE and x["aplicada"]<x["antes"])
    assert start==196
    control=history[-1]["control"]; final=history[-1]["nuevo"]; test=result["escenario"][-1]
    v=list(test["punto"]);v[0]=final["punto"]
    outer=json.loads(gzip.decompress(prev.OUTER.read_bytes()))
    margins=np.asarray(outer["punto"]["radios"])-np.maximum(v,outer["punto"]["entrada"])
    totals=[]
    for mode in ("control","nuevo"):
        selected=[r[mode] for r in history]
        totals.append(dict(modo=mode,trabajo_desglosado=(d.h*np.sum([r["trabajo"] for r in selected],axis=0)).tolist(),
                           fuentes_integradas=(d.h*np.sum([r["fuentes"] for r in selected],axis=0)).tolist(),
                           ramas={k:sum(x["rama"]==k for x in selected) for k in ("conjunto","separado")}))
    first_passive=sum(d.h*(q["antes"]-q["aplicada"]) for q in history if q["j"]<base.FACE)
    return dict(sha_control=prev.SHA,sha_transporte=PSHA,prefijo=result["prefijo_causal"],s=result["s"],
                 n=result["n"],historia_fija=dict(punto=v,holgura=margins.tolist(),pasa=bool(np.all(margins>=0.))),
                 previo_nucleo=test["punto"][0],primer_cambio=start,min_exceso_previo=min(q["propuesta"]-q["antes"] for q in prelim),
                 ahorro_caras_pre215=first_passive,confirmacion_163_189=prelim,serie=history,totales=totals,
                 instalado=False,piloto=False)

if __name__=="__main__":
    prev.m.m.cont.main(work,HERE/"resultado.json")
