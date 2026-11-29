"""Direct E1 dual and an additional exterior envelope, gated by a fixed replay."""
import sys, json
from itertools import islice
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np

HERE=Path(__file__).resolve().parent
p=HERE.parent/"resto_e1_bloques_20261129"
spec=spec_from_file_location("e1_archivado",p/"separar_e1.py")
scan=module_from_spec(spec)
spec.loader.exec_module(scan)
ref,q,d,cont,ext,audit=scan.ref,scan.q,scan.d,scan.cont,scan.ext,scan.audit
P=q.pad
START=200
TARGET=231
UNITS=scan.units if hasattr(scan,"units") else np.array([np.sqrt(2),np.sqrt(2),1.])
UNIT=float(np.linalg.norm(UNITS))


def run(step,march,table,baseline,mode,choice=None):
    baseline_rows={round(z["t"]/d.h)-1:z for z in baseline["filas"]}
    weights,_,models=q.geometry()
    W=weights**2
    six_book=json.loads(ref.packet("resultado"))
    chosen=min(six_book["candidatos"],key=lambda r:r["cota"])
    _,_,w6,_,rate6=next(a for a in models if a[:2]==(chosen["tope"],chosen["decaimiento"]))
    a6,b6=chosen["coef_6"],chosen["coef_vecina"]
    cutoff6=round(six_book["rechazo"]/d.h)-1
    r=d.g.r
    w7=np.exp(-.25*np.maximum.reduce([r[q.sl.start]-r,r-208.,0*r]))
    edge=d.loc.face[:-1]*np.diff(w7)**2/(w7[:-1]+w7[1:])
    rate7=.5*np.sqrt(max((np.r_[edge,0]+np.r_[0,edge])/(d.g.w*w7)))*P
    _,S,ev,_=d.floor_operator()
    assert not np.any(S[d.bands[2].start:])
    models=[]
    for w,rate,a,b in ((w6,rate6,a6,b6),(w7,rate7,4.,0.)):
        f=np.sqrt(w)
        masks=np.asarray([max(f[b]) for b in d.bands])
        ratio=float(max(f/weights[4]))*P
        ratioS=float(max((f/weights[4])[ev.max(axis=1)>0]))*P
        cf,margin=q.conversion(W[4]+b*W[3]+a*w,1.,a)
        _,ker=d.causal.gains(rate,np.arange(320))
        models.append(dict(w=w,f=f,masks=masks,ratio=ratio,ratioS=ratioS,cf=cf,ker=ker,a=a,b=b,margin=margin))
    bank=q.q.boxes.banks()
    areas=np.repeat(np.arange(5),np.diff(d.indices))
    interior=areas<2
    inner_cut=d.bands[2].start
    states={}
    accepted=[]
    data={}
    caps={}
    mem={}
    coef=[]
    adv0,joint0,cells0,src0,solve0=d.Comparison.advance,ext.joint,ext.cells,d.sources,cont.solve

    def source(*a,**kw):
        for out in islice(src0(*a,**kw), TARGET+1 if mode=="fijo" else 320):
            mem["input"]=out
            yield out

    def cells(model,radii,cr):
        mem["radii"]=np.array(radii)
        return cells0(model,radii,cr)

    def advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
        mem.update(j=len(self.rows),which=None,pair=None)
        adv0(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=shift_cap,feedback_cap=feedback_cap)
        mem.update(rem=remainder,pos=np.sqrt(self.op**2+op_extra)*row["pos"],
                   vel=row["vel"],jump=jump,best=best)
        assert mem["j"]==len(self.rows)-1

    def joint(w,pair,x):
        v,mar=joint0(w,pair,x)
        mem["pair"]=pair
        j=mem["j"]
        if j<START:return v,mar
        g,l=pair
        rad=mem["radii"][areas]
        mass=d.o.sw*UNIT*rad*scan.P
        def candidate(g,l):
            u=np.minimum(mass**2,np.divide(l*l,g*g,out=mass**2,where=g>0))*scan.P
            return ext.dual(w*w,x*x,w[1]**2*g*g,u,1)
        direct,dm=candidate(g,l)
        block,bm=direct,dm
        if mode=="control" or choice=="bloques":
            key=(j,tuple(mem["radii"]))
            if key not in caps:
                source=mem["input"]
                c,h=source[-2],source[-1]
                mat=d.blocks(source[3][:,:inner_cut])
                k=np.zeros(d.g.n)
                k[:inner_cut]=np.abs(np.linalg.eigvalsh(mat)).max(axis=1)*scan.P
                full=scan.B.gain(ext,c,h,UNIT*rad,UNITS)*scan.P+k
                sep=(k+scan.B.gain(ext,c,h,np.zeros_like(rad),UNITS)*scan.P+scan.block_non(ext,c,h,rad,UNITS))*scan.P
                caps[key]=np.minimum(sep,full)
            G=np.where(interior,np.minimum(caps[key],g),g)
            L=np.where(interior,np.minimum(G*mass,l),l)
            b1,m1=candidate(G,L)
            if b1<block:block,bm=b1,m1
        mem["which"]=(direct,block,dm,bm)
        if mode=="control":return v,mar
        v=v.copy()
        b1,m1=(direct,dm) if choice=="directo" else (block,bm)
        v[1]=min(v[1],b1)
        return v,min(mar,m1)

    def solve(*arg,**kw):
        policy=kw["radii_policy"]
        p0=kw["point_refiner"]
        o0=kw["budget_observer"]
        cm=kw["core_model"]
        if mode=="fijo":
            start0,test0=policy.start,policy.test
            def start(j,ladder,idx,log):
                orig=start0(j,ladder,idx,log)
                if not START<=j<=TARGET:
                    return orig
                wanted=np.array(baseline_rows[j]["radios"])
                k=np.searchsorted(ladder,wanted)
                np.testing.assert_array_equal(ladder[k],wanted)
                return k
            def test(j,ladder,idx,entry,pt,cr,**ka):
                a,b=test0(j,ladder,idx,entry,pt,cr,**ka)
                return (True,idx) if START<=j<=TARGET else (a,b)
            policy.start,policy.test=start,test
            kw["limit"]=TARGET+1
        def point(j,rad,entry,cur,state,pt):
            assert mem["j"]==j and len(accepted)==j
            val=p0(j,rad,entry,cur,state,pt)
            E=np.asarray(cur["energia"],np.longdouble)
            X=np.asarray(cur["volumen"])
            out=[]
            fterms=[]
            for M in models:
                fb=min(cur["fuerza_resto"][4]*M["ratio"],np.linalg.norm(M["masks"]*mem["rem"]*X)*P)
                if mem["pair"] is not None:
                    g,l=mem["pair"]
                    u=np.divide(l*l,g*g,out=np.zeros_like(g),where=g>0)
                    b,_=ext.dual(W,X*X,M["w"]*g*g,u,4)
                    fb=min(fb,b)
                F=np.linalg.norm(M["f"]*mem["best"])*P
                sx=cur["cota_Sx"][4]*M["ratioS"]
                out.append(F+fb+sx+mem["pos"]+mem["vel"])
                all_=np.array([*[seq[len(out)-1] for seq in accepted],out[-1]])
                hops=np.r_[np.cumprod(np.array([seq[2] for seq in accepted]+[mem["jump"]])[:0:-1])[::-1],1.]*P
                Ftotal=float((M["ker"][:j+1][::-1]*hops)@all_)
                fterms.append(Ftotal)
            mem["this"]=(*out,mem["jump"])
            if j>=cutoff6:
                orig=q.q.boxes.env(bank,4,X,E)
                for k in range(2):
                    if k and (mode=="control" or j<TARGET):break
                    M=models[k]
                    norm=float(np.sqrt(E[4]**2+M["b"]*E[3]**2+M["a"]*np.longdouble(fterms[k])**2))*P
                    orig=np.minimum(orig,M["cf"]*norm)
                val[4]=min(val[4],max(orig))
            states[j]=dict(t=(j+1)*d.h,E6=fterms[0],E7=fterms[1],punto=val.tolist(),
                           entrada=np.asarray(entry).tolist(),radios=np.asarray(rad).tolist(),
                           E=cur["energia"],X=cur["volumen"],resto_E1=cur["fuerza_resto"][1],
                           cotas_iteracion=mem["which"],salto=mem["jump"])
            return val
        def observer(state,best,rem,jump,op,row,cr,ok):
            o0(state,best,rem,jump,op,row,cr,ok)
            if len(state.rows)-1==TARGET:
                coef[:]=[cm.coef.copy(),cm.kap.copy(),cm.phase.copy()]
            states[len(state.rows)-1]["aceptado"]=bool(ok)
            if ok:accepted.append(mem["this"])
        kw.update(point_refiner=point,budget_observer=observer)
        return solve0(*arg,**kw)
    f=q.PRIOR/"resultado.json"
    exists=f.exists()
    if not exists:f.write_bytes(q.packet("resultado"))
    d.Comparison.advance,ext.joint,ext.cells,d.sources,cont.solve=advance,joint,cells,source,solve
    try:embedded=q.blocks.study(step,march,table)
    finally:
        d.Comparison.advance,ext.joint,ext.cells,d.sources,cont.solve=adv0,joint0,cells0,src0,solve0
        if not exists:f.unlink()
    result=embedded["marcha"]["ensayo"]["resultado"]
    assert len(accepted)==round(result["prefijo"]/d.h)
    actual={round(z["t"]/d.h)-1:z for z in result["filas"]}
    assert all(actual[j]==row for j,row in baseline_rows.items() if j<START)
    assert TARGET in states
    return result,states,coef,dict(margenes=[M["margin"] for M in models],tasa_7=float(rate7))


def frozen(ctrl,coef,archive):
    log=archive["nucleo"]["core"]
    n=len(log)
    orig=np.array([z["caras"] for z in log])
    g=np.array([z["gamma"] for z in log])
    E=np.array([z["E1"] for z in log])
    I,Z=np.asarray([z["trabajo"] for z in log]).T
    f=np.array([z["F"] for z in log]);R=np.array([z["no_lineal"] for z in log])
    old=np.array([a["E1"][1] for a in archive["emisiones"]])
    hops=np.array([a["salto"] for a in archive["emisiones"]])
    shapes,rate=d.geometry()
    _,_,ev,ml=d.floor_operator()
    ker=d.Comparison("firmado",shapes,rate,ev,ml).E[:,1]
    ca,cq,cb=coef
    tail=log[-1]
    def work(F):
        p=audit.pad
        return np.minimum(f+R+F,p*(f+p*np.hypot(I,Z+F)))
    base=work(orig)
    def score(delta):
        red=np.zeros(n)
        for j in range(START,n):
            jump=np.r_[np.cumprod(hops[j:START:-1])[::-1],1.]
            red[j]=(ker[:j-START+1][::-1]*jump)@delta[START:j+1]
        change=np.cumsum(d.h*(base-work(np.minimum(orig,g*np.maximum(E-red,0.)))))
        phase=0.
        for row,v in zip(log,change):
            c,_,s=row["coef_fase"]
            phase=0. if row["rama_beta"]=="volumen" else s*(phase+d.h*c*v)
        return float(audit.pad*np.max(ca*(tail["D"]-change[-1])+np.hypot(cq*tail["Q"],cb*(tail["beta"]-phase)))),float(red[-1])
    audit.same(score(np.zeros(n))[0],tail["punto"])
    np.testing.assert_array_equal(old,[ctrl[j]["resto_E1"] for j in range(n)])
    out={}
    for k,name in enumerate(("directo","bloques")):
        proposed=np.array([min(old[j],ctrl[j]["cotas_iteracion"][k]) if j>=START else old[j] for j in range(n)])
        p,e=score(old-proposed)
        out[name]=dict(nucleo=p,ahorro_E1=e,emision_29=proposed[-1])
    return out


def study(step,march,table):
    archive=json.loads(ref.packet("marcha"))
    baseline=archive["actual"]["marcha"]["ensayo"]["resultado"]
    original=scan.packet(ref.HERE)
    gram=scan.packet(scan.prior.HERE)
    audited=scan.packet(scan.HERE)
    assert audited["nueva"]["bloques"]["32"]["cota"]<=d.tube
    ctrl,rows,coef,guide=run(step,march,table,baseline,"control")
    assert ctrl==baseline
    np.testing.assert_allclose(rows[TARGET]["E7"],min(gram["exterior"]["candidatos"],key=lambda r:r["cota"])["energia"],rtol=6e-12)
    check=frozen(rows,coef,original)
    print("mérito congelado",check,flush=True)
    out=dict(control={"prefijo":ctrl["prefijo"],"s29":rows[TARGET]},cribado=check,
             activacion_E1=(START+1)*d.h,activacion_E7=(TARGET+1)*d.h,guia=guide)
    option=next((name for name in check if check[name]["nucleo"]<=d.tube),None)
    if option is None:return out
    out["opcion"]=option
    fix,history,_,guide=run(step,march,table,baseline,"fijo",option)
    target_radios={round(z["t"]/d.h)-1:z["radios"] for z in baseline["filas"]}
    assert all(history[j]["radios"]==rad for j,rad in target_radios.items() if j<=TARGET)
    out["fijo"]=dict(prefijo=min((TARGET+1)*d.h,fix["prefijo"]),ultima=history[TARGET],
                     entrada_control=rows[TARGET]["entrada"])
    print("fijo",out["fijo"]["prefijo"],history[TARGET]["punto"],flush=True)
    if not history[TARGET]["aceptado"]:return out
    causal,history,_,_=run(step,march,table,baseline,"causal",option)
    out["causal"]=dict(prefijo=causal["prefijo"],s29=history[TARGET],
          ultima=history[len(history)-1],filas=list(history.values()))
    print("causal",causal["prefijo"],out["causal"]["ultima"]["punto"],flush=True)
    return out


if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
