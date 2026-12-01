"""Certificados conjuntos FB–Sx con transporte anterior al primer rechazo."""
import copy, gzip, hashlib, json
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"recinto_causal_3175_20261201"
OUTER=HERE.parent/"auditoria_31875_20261201"/"resultado.json.gz"
SHA="130ea57505ff99244ac924cb02433694e8b91158bdfbe8d1141515b391dfe04c"
OSHA="193517cd0d4e0633c2d5d4e476c71c65634d3ad0b44344a4849f2e53daf790a1"
J=254
WINS=(16,32,64,96)
P=1+5e-12

def load(name,path):
    s=spec_from_file_location(name,path); n=module_from_spec(s);s.loader.exec_module(n);return n
base=load("recinto_vigente",BASE/"marchar.py")
rec=load("reconstruir_vigente",BASE/"recuperar.py")
d,m,face=base.d,base.m,base.face

def work(step,march,table):
    raw=gzip.decompress(OUTER.read_bytes())
    assert rec.sha(raw)==OSHA
    outer=json.loads(raw)
    assert outer["j"]==J and outer["control_sha256"]==SHA
    assert outer["exterior"]["mejor_individual"]["pesos"]==[0,1,0,0,64]
    xout=outer["exterior"]["mejor_individual"]["cota"]
    assert xout<d.tube and xout==outer["exterior"]["cota"]
    _,_,_,bank=face.prepare(None)
    r=d.g.r; l,h=r[bank[0]["plateau"]]
    w=np.exp(-.25*np.maximum(l-r,0.)-.305*np.maximum(r-h,0.))
    mask=np.any(d.floor_operator()[1]!=0.,axis=(1,2))
    assert np.count_nonzero(mask)==529 and r[mask][-1]<=h
    gm_mask=d.floor_operator()[2].max(axis=1)>0
    assert np.all(~gm_mask|mask)
    data={}
    logs=[]
    past=[]
    traj={}
    shadow={}
    memo={}
    def capture(z):
        j=z["j"]
        if j<J+1-max(WINS) or z["pair"] is None:return
        gain,u=z["gain"],z["u"]
        c=w*gain**2
        hit=(c>0)&(u>0)&mask
        if not np.any(hit):
            data[j]=dict(cota=0.,margen=0.,celdas=0);return
        W=z["W"];b=z["X"]**2; ext=z["extension_outer"]
        if j>=ext.first:
            assert ext.checked[j]>0
            loc=np.stack([v["w"] for v in z["models"]]); outer=loc.copy();outer[:,:ext.o]=0.
            W=np.vstack([W,outer,loc*ext.floor]);b=np.r_[b,m.P*z["first"]**2/.189,m.P*np.asarray(z["mem"]["energias"])**2]
        A,c,u=W[:,hit],c[hit],u[hit]
        div=np.maximum(b,1e-300);cost=c*u;scale=float(cost.max())
        assert scale>0
        opt=linprog(-cost/scale,A_ub=(A*u)/div[:,None],b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
        # If conditioning prevents finding a candidate dual, the established
        # full FB norm remains valid; the recurrence never needs the LP to pass.
        if not opt.success:
            data.pop(j,None);return
        lam=np.maximum(0.,-opt.ineqlin.marginals)*(scale/div)
        v,margin=m.variant.ext.evaluate_dual(A,b,c,u,lam)
        assert np.isfinite(v) and v>=0 and margin>=0
        data[j]=dict(cota=float(v),margen=float(margin),celdas=int(np.count_nonzero(hit)),
                     multiplicadores=lam.tolist())
    def emission(j,terms,value,weights):
        assert j==len(past)
        f,fb,sx,p,v=map(np.longdouble,terms)
        cert=data.get(j)
        restr=fb if cert is None else min(fb,np.longdouble(cert["cota"]))
        joint=np.sqrt(fb**2+sx**2+2*sx*restr)*np.longdouble(P)
        alt=min(value,float(f+joint+p+v))
        assert alt<=value
        memo.update(j=j,publicada=value,alternativa=alt,FB=float(fb),Sx=float(sx),FB_en_soporte=float(restr))
        for win in WINS:
            use=J+1-win
            a=np.asarray([q["alternativa"] if k>=use else q["publicada"] for k,q in enumerate(past)]+[alt if j>=use else value])
            E=float(weights@a)
            orig=float(weights@np.r_[[q["publicada"] for q in past],value])
            assert E<=orig+1e-24
            memo[f"E{win}"]=E
            memo["E_control"]=orig
    def prop(self,refine0,args,j,incoming,initial,active,bounds,value,energy):
        assert memo["j"]==j and memo["E_control"]==energy
        prev=np.asarray(incoming,float)
        keys=("D","Q","beta")
        reference=np.asarray([active[k] for k in keys],float)
        assert j>=base.FACE
        assert np.all(np.asarray(bounds)<=prev+1e-15)
        memo["comparacion"]=[]
        for w in WINS:
            enter=prev if j==base.FACE else shadow[w]
            assert np.all(enter<=np.asarray(bounds)+1e-15)
            a=copy.copy(self)
            a.D,a.Q,a.beta=enter
            limit=min(value,float(a.gamma*memo[f"E{w}"]*face.P)*base.GUARD)
            a.face_bound=lambda *_:limit
            result=refine0(a,*args[:-1],float(enter[2]))
            candidate=np.asarray([result[k] for k in keys],float)
            reduced=np.minimum(candidate,np.minimum(reference,[initial[k] for k in keys]))
            assert np.all(candidate<=reference+1e-15)
            assert result["trabajo_conjunto"]["caras"]==limit
            assert result["punto"]<=active["punto"]+1e-15
            memo["comparacion"].append(dict(ventana=w,entrada=enter.tolist(),cara=limit,
                       D_Q_beta=reduced.tolist(),cota=float(result["punto"])))
        memo["control"]=dict(entrada=np.asarray(bounds).tolist(),cara=value,D_Q_beta=reference.tolist(),cota=float(active["punto"]))
    def save(j,ok):
        assert len(past)==j==memo["j"]
        if ok:
            past.append(memo.copy())
            for c in memo.get("comparacion",[]):
                shadow[c["ventana"]]=np.asarray(c["D_Q_beta"])
        if j>=base.FACE:
            logs.append(dict(aceptada=bool(ok),**memo))
    src=(BASE/"marchar.py").read_text()
    rep=base.prior.replace
    src=rep(src,'        out=[];vals=[]','        capturar(z)\n        out=[];vals=[]')
    src=rep(src,'        assert energy<=trace["energia"]','        emitir(j,terms,emission,source["weights"])\n        assert energy<=trace["energia"]')
    src=rep(src,'        if j<ON:return initial\n        mem["caras"][1]=value',
            '        propagar(self,refine0,args,j,incoming,initial,new,bounds,value,energy)\n        if j<ON:return initial\n        mem["caras"][1]=value')
    src=rep(src,'        if ok:\n            sxhist.append','        apartar(j,ok)\n        if ok:\n            sxhist.append')
    ns=dict(vars(base),__name__="transporte_verificado",capturar=capture,emitir=emission,propagar=prop,apartar=save)
    exec(compile(src,str(BASE/"marchar.py"),"exec"),ns)
    native=ns["work"](step,march,table)
    assert rec.sha(rec.serialize(native))==SHA
    ca=native["causal"]
    assert ca["prefijo"]==31.75 and ca["rechazo"]["j"]==J and ca["rechazo"]["bandas"]==[0,4]
    f=ca["rechazo"]["fila"]
    assert f["punto"][0]==logs[-1]["control"]["cota"] and f["punto"][4]==outer["exterior"]["control"]
    assert outer["punto"]==dict(cotas=f["punto"],radios=f["radios"],entrada=f["entrada"])
    assert len(past)==J and len(logs)==J-base.FACE+1
    results=[]
    for test in logs[-1]["comparacion"]:
        a=np.asarray(f["punto"]).copy();a[0]=test["cota"];a[4]=xout
        margin=np.asarray(f["radios"])-np.maximum(a,f["entrada"])
        results.append(dict(ventana=test["ventana"],punto=a.tolist(),holgura=margin.tolist(),pasa=bool(np.all(margin>=0)),
                            E_recorte=logs[-1]["E_control"]-logs[-1][f'E{test["ventana"]}']))
    return dict(control_sha256=SHA,exterior_sha256=OSHA,prefijo_causal=ca["prefijo"],n=len(ca["filas"]),j=J,
                escenario=results,s=31.875,soporte=[float(r[mask][0]),float(r[mask][-1]),int(mask.sum())],
                soportes_FB=data,serie=logs,cambio_instalado=False,piloto_autorizado=False)

if __name__=="__main__":
    m.m.cont.main(work,HERE/"resultado.json")
