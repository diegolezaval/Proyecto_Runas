"""Observación reproducible de s=31,875 sin cambiar ninguna decisión causal."""
import builtins, copy, hashlib, json, sys
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from types import ModuleType
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"recinto_causal_3175_20261201"
SHA="130ea57505ff99244ac924cb02433694e8b91158bdfbe8d1141515b391dfe04c"
J=254
KEY="_runica_31875_observe"
def load(name,path):
    s=spec_from_file_location(name,path); o=module_from_spec(s); s.loader.exec_module(o); return o

rec=load("recuperar_3175",BASE/"recuperar.py")
base=load("recinto_3175",BASE/"marchar.py")
m,d=base.m,base.d

def observe(step,march,table):
    native=json.loads((BASE/"RECUPERACION.json").read_text())
    assert native["reproduccion"]["sha256"]==SHA
    raw=rec.read_parts(BASE,"delta.json.gz.parte*")
    assert rec.sha(raw)==native["delta_sha256"]
    expected=rec.rebuild(rec.input_base(),json.loads(raw))
    assert rec.sha(rec.serialize(expected))==SHA
    assert expected["causal"]["rechazo"]["j"]==J
    core={};far={}; point={}
    r=d.g.r; rx=r[d.bands[4]];q=m.variant.q;P=m.variant.P

    def nuclear(self,refine0,args,bounds,value,new):
        assert not core
        sweep=[]
        for factor in (1.,.75,.5,.25,0.):
            model=copy.copy(self)
            model.D,model.Q,model.beta=bounds
            model.face_bound=lambda *_: float(value*factor)
            v=refine0(model,*args[:-1],float(bounds[2]))
            a,b,c=model.coef*v["D"],model.kap*v["Q"],model.phase*v["beta"]
            env=P*(a+np.hypot(b,c));i=int(env.argmax())
            sweep.append(dict(fraccion_cara=factor,cara=v["trabajo_conjunto"]["caras"],
                cota=v["punto"],cuadratura=float(env[i]),r=float(r[i]),
                componentes=[float(a[i]),float(b[i]),float(c[i])],
                D=v["D"],Q=v["Q"],beta=v["beta"],dq=v["dq"],
                trabajo={k:float(v["trabajo_conjunto"][k]) for k in ("interior","transicion","caras","conjunto")}))
        assert sweep[0]["cota"]==new["punto"]
        assert all(a["cota"]>=b["cota"] for a,b in zip(sweep,sweep[1:]))
        core.update(entrada=bounds.tolist(),barrido=sweep)

    def exterior(z):
        if z["j"]!=J:return
        assert not far
        old=z["orig"];mem=z["mem"];E=z["E"]
        energies=np.asarray([E[4],*mem["energias"],mem["e8"]["energia"],mem["far31"]["energia"]],np.longdouble)
        def profile(a,b,p):return np.exp(-p*np.maximum.reduce([a-r,r-b,0*r]))
        weights=np.stack([d.geometry()[0][4]**2,z["models"][0]["w"],z["models"][1]["w"],
                          profile(206.,241.,.15),profile(206.,250.,.15)])
        best=old.copy();candidates=[]
        powers=(.25,1.,4.,16.,64.)
        forms=[]
        for i in range(5):
            for k in range(i+1,5):
                for a in powers:
                    c=np.zeros(5);c[i]=1.;c[k]=a;forms.append(c)
        for a in (.25,1.,4.,16.):
            for b in (.25,1.,4.,16.):
                for c in (.25,1.,4.,16.):
                    forms.append(np.array([1.,0.,a,b,c]))
        for c in forms:
            # alpha=1 triggers the converter's independent sparse LU control.
            coef,margin=q.conversion(c @ weights,1.,1.)
            norm=float(np.sqrt(np.asarray(c,np.longdouble) @ (energies**2)))*P
            env=coef*norm
            trial=np.minimum(old,env);i=int(trial.argmax())
            candidates.append(dict(pesos=c.tolist(),cota=float(trial[i]),r=float(rx[i]),margen_LDL=margin,
                celdas_mejoradas=int(np.count_nonzero(env<old))))
            best=np.minimum(best,env)
        i=int(old.argmax());k=int(best.argmax())
        fails=rx[best>d.tube]
        far.update(energias=list(map(float,energies)),orden=["E4","E6","E7","E8","E31"],
            control=float(old[i]),r_control=float(rx[i]),celdas_control_fuera=int(np.count_nonzero(old>d.tube)),
            cota=float(best[k]),r=float(rx[k]),celdas_fuera=len(fails),
            rango_fuera=[float(fails[0]),float(fails[-1])] if len(fails) else None,
            mejor_individual=min(candidates,key=lambda x:x["cota"]),banco=candidates)

    def final_point(z):
        if z["j"]==J:point.update(cotas=z["val"].tolist(),radios=np.asarray(z["rad"]).tolist(),
                                   entrada=np.asarray(z["entry"]).tolist())

    hook=ModuleType(KEY)
    hook.exterior_probe=exterior;hook.final_probe=final_point
    assert KEY not in sys.modules
    sys.modules[KEY]=hook
    src=(BASE/"marchar.py").read_text()
    src=base.prior.replace(src,'        reduced=[min(initial[k],new[k])',
                            '        if j==254: nuclear_probe(self,refine0,args,bounds,value,new)\n        reduced=[min(initial[k],new[k])')
    orig=builtins.compile; hits=[0]
    def compile_p(src,name,mode,*args,**kwargs):
        if str(name)==str(base.MOTOR) and isinstance(src,str) and "point_live(locals())" in src:
            hits[0]+=1
            assert src.count("val[4]=min(val[4],max(orig))")==2
            src=src.replace("val[4]=min(val[4],max(orig))",
                            "exterior_probe(locals())\n                val[4]=min(val[4],max(orig))")
            src=base.prior.replace(src,"import sys,json",f"import sys,json\nfrom {KEY} import exterior_probe,final_probe")
            src=base.prior.replace(src,"            point_live(locals())",
                                       "            point_live(locals())\n            final_probe(locals())")
        return orig(src,name,mode,*args,**kwargs)
    scope=dict(vars(base),__name__="auditoria_31875",nuclear_probe=nuclear)
    exec(compile(src,str(BASE/"marchar.py"),"exec"),scope)
    builtins.compile=compile_p
    try: replay=scope["work"](step,march,table)
    finally:
        builtins.compile=orig; del sys.modules[KEY]
    assert hits==[1] and rec.sha(rec.serialize(replay))==SHA
    c=replay["causal"];f=c["rechazo"]["fila"]
    assert point==dict(cotas=f["punto"],radios=f["radios"],entrada=f["entrada"])
    assert core["barrido"][0]["cota"]==point["cotas"][0]
    assert far["control"]==point["cotas"][4] and c["rechazo"]["bandas"]==[0,4]
    assert c["prefijo"]==31.75
    return dict(j=J,s=(J+1)*d.h,prefijo=c["prefijo"],control_sha256=SHA,
                filas=len(c["filas"]),punto=point,nucleo=core,exterior=far,
                entrega_autorizada=False,cambio_instalado=False)

if __name__=="__main__":
    base.m.m.cont.main(observe,HERE/"resultado.json")
