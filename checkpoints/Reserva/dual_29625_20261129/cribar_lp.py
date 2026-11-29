"""First exterior-only rejection: certified LP proposals and frozen transport."""
from pathlib import Path
from importlib.util import module_from_spec,spec_from_file_location
import sys,json
import numpy as np
HERE=Path(__file__).resolve().parent
JOINT=HERE.parent/"cotas_conjuntas_causal_20261129"
spec=spec_from_file_location("marcha_conjunta_archivada",JOINT/"marchar_conjunta.py")
native=module_from_spec(spec)
spec.loader.exec_module(native)
d,q,ref,scan,regional=native.d,native.q,native.ref,native.scan,native.regional
SRC=str(JOINT/"marchar_conjunta.py")
END=236
WINDOWS=(1,4,8,16)
FIRST=END+1-max(WINDOWS)
P=native.P


def observer(captured,frames):
    def update(frame,event,out):
        if event!="return" or frame.f_code.co_filename!=SRC:return
        z=frame.f_locals
        if frame.f_code.co_name=="transform":
            j=z["j"]
            if j<FIRST:return
            assert z["pair"] is not None
            original=z["original"]
            actual=z["chosen"]
            W,models=z["W"],z["models"]
            c=z["gain"]**2
            objs=[W[4],*[M["w"] for M in models]]
            Wb,b,u=z["extended"],z["b"],z["u"]
            pad=z["refsigma"]
            e4_hat=z["pending"][0][4] if z["pending"] is not None else z["self"].history[-1][4]
            best=z["best"]
            f4=np.linalg.norm(z["self"].shapes*best,axis=1)[4]
            sx=z["cur"]["cota_Sx"][4]
            mem=z["mem"]
            ehat=np.r_[e4_hat,mem["new_terms"]]
            def tested(budget):
                proposal=[regional.certified(Wb,budget,w*c,u,4,True) for w in objs]
                candidate=np.minimum(actual,[t[0] for t in proposal])
                if candidate[0]<actual[0]:
                    V4=min(e4_hat,(f4+candidate[0]+sx)*pad)
                else:
                    V4=e4_hat
                ee=[V4]
                for k,(F,_,s,__,K) in enumerate(z["eff"]):
                    ee.append(F+candidate[k+1]+s+mem["pos"]+mem["vel"])
                return dict(emisiones=np.asarray(ee,float).tolist(),resto=candidate.tolist(),
                            margen=float(min(t[1] for t in proposal)),
                            recorte=np.maximum(ehat-ee,0.).tolist())
            alternative=np.r_[b[:5],pad*np.array(mem["energias"])**2/.189]
            assert np.all(alternative<=b*(1+1e-14))
            captured[j]=dict(t=(j+1)*d.h,antes=original.tolist(),coordenadas=actual.tolist(),
                             salto=float(z["jump"]),E6E7_primera=z["first"].tolist(),
                             E6E7_segunda=mem["energias"],h_actual=ehat.tolist(),
                             LP=tested(b),repite_masa=tested(alternative))
            if j==END:
                # Main E4 follows native Comparison.E and the specialized
                # energies follow their own convolution rates.
                frames["k"]=np.stack([z["self"].E[:END+1,4][::-1]*pad,
                        *[item[4] for item in z["eff"]]],axis=1)
                # eff already includes the signed jumps; add them for E4.
                frames["k"][:,0]*=z["jm"]/P
        if frame.f_code.co_name=="point" and out is not None and z["j"]==END:
            frames["outer"]={k:z[k] for k in ("E","X","models","bank","fterms")}
            frames["pt"]=float(out[4])
    return update


def envelope(s,energies):
    e=s["E"].copy()
    e[4]=energies[0]
    vals=[q.q.boxes.env(s["bank"],4,s["X"],e)]
    for k,M in enumerate(s["models"]):
        n=np.sqrt(e[4]**2+M["b"]*e[3]**2+M["a"]*np.longdouble(energies[k+1])**2)
        vals.append(M["cf"]*(float(n)*P))
    v=np.stack(vals)
    low=v.min(axis=0)
    i=int(np.argmax(low))
    return dict(cota=float(low[i]),r=float(d.g.r[q.sl][i]),celdas_fuera=int(np.sum(low>d.tube)),
                forma=["original","E6","E7"][int(np.argmin(v[:,i]))],
                cotas=v[:,i].tolist())


def archive_state():
    prior=scan.packet(JOINT)["causal"]
    old=scan.packet(HERE.parent/"e1_e7_causal_20261129")["causal"]
    baseline=json.loads(ref.packet("marcha"))["actual"]["marcha"]["ensayo"]["resultado"]
    assert prior["prefijo"]==29.5 and len(prior["filas"])==END+1
    return prior,old,baseline


def study(step,march,table):
    prior,old,baseline=archive_state()
    records={};frames={}
    original=sys.getprofile()
    sys.setprofile(observer(records,frames))
    try:
        run,states,ledger,_=native.run(step,march,table,baseline,old,"causal")
    finally:
        sys.setprofile(original)
    base_rows=json.loads(json.dumps(list(states.values()),allow_nan=False))
    assert base_rows==prior["filas"] and run["prefijo"]==prior["prefijo"]
    assert json.loads(json.dumps(list(ledger.values()),allow_nan=False))==prior["detalles"]
    assert set(records)==set(range(FIRST,END+1))
    s=frames["outer"]
    E=np.r_[float(s["E"][4]),s["fterms"]]
    old_e=E.copy()
    old_env=envelope(s,E)
    assert old_env["cota"]==frames["pt"]==base_rows[-1]["punto"][4],(old_env,frames["pt"])
    print("control",run["prefijo"],old_env,flush=True)
    def search(D,fun):
        if fun(E-D)["cota"]>d.tube:return None
        a,b=0.,1.
        for _ in range(52):
            k=(a+b)/2
            if fun(E-k*D)["cota"]>d.tube:a=k
            else:b=k
        return b
    allowed={}
    for k in range(3):
        amount=np.zeros(3);amount[k]=E[k]
        tran=search(amount,lambda z:envelope(s,z))
        allowed[("E4","E6","E7")[k]]=None if tran is None else float(tran*E[k])
    summary={}
    for width in WINDOWS:
        j0=END+1-width
        res={}
        for key in ("LP","repite_masa"):
            eff=np.asarray([records[j][key]["recorte"] for j in range(j0,END+1)])
            cut=(frames["k"][j0:]*eff).sum(axis=0)
            candidate=envelope(s,E-cut)
            res[key]=dict(ahorro=cut.tolist(),energia=(E-cut).tolist(),envolvente=candidate,
                        fraccion_necesaria=search(cut,lambda z:envelope(s,z)))
        summary[str(width)]=res
    assert np.array_equal(E,old_e)
    out=dict(control=dict(prefijo=run["prefijo"],ultima=base_rows[-1],envolvente=old_env),
          minimos_individuales=allowed,cribado=summary,
          diagnostico=[records[j] for j in range(FIRST,END+1)])
    print("cribado",json.dumps(summary),flush=True)
    eligible=next((w for w in WINDOWS if summary[str(w)]["LP"]["envolvente"]["cota"]<=d.tube),None)
    if eligible is None:return out
    first=END+1-eligible
    orig=regional.certified
    def propose(*args):
        caller=sys._getframe(1)
        if caller.f_code.co_name=="transform" and caller.f_code.co_filename==SRC and caller.f_locals["j"]>=first:
            args=(*args[:-1],True)
        return orig(*args)
    regional.certified=propose
    try:result,candidate,log,guide=native.run(step,march,table,baseline,old,"causal")
    finally:regional.certified=orig
    cand=json.loads(json.dumps(list(candidate.values()),allow_nan=False))
    assert cand[:first]==base_rows[:first]
    for previous,row in zip(cand,cand[1:]):
        assert previous["aceptado"]
        np.testing.assert_array_equal(previous["punto"],row["entrada"])
    out["causal"]=dict(prefijo=result["prefijo"],primera_j=first,activacion=(first+1)*d.h,
                       ultima=cand[-1],filas=cand,detalles=list(log.values()),guia=guide)
    print("causal",result["prefijo"],cand[-1]["t"],cand[-1]["punto"],flush=True)
    return out


if __name__=="__main__":
    native.cont.main(study,HERE/"resultado.json")
