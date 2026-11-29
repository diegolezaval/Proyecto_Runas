"""Replay the accepted reference and integrate both independent fixed-history bounds."""
import sys,json
from itertools import islice
from types import SimpleNamespace
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"caras_energia_local_20261129"))
import cribar_caras as face
m=face.m
scan,ref,q,d,cont,ext,audit=m.scan,m.ref,m.q,m.d,m.cont,m.ext,m.audit
regional=face.regional
P,START,TARGET,UNITS,UNIT=m.P,m.START,m.TARGET,m.UNITS,m.UNIT
ON=202
def run(step,march,table,baseline,archive,mode):
    baseline_rows={round(z["t"]/d.h)-1:z for z in baseline["filas"]}
    fixed_rows=archive["filas"]
    limit=234 if mode=="radio_fijo" else 320
    Wloc,config_cuts,cap_end,local_bank=face.prepare(None)
    B=local_bank[0]
    assert B["tag"]==[.5,.5]
    _,kernel=d.causal.gains(B["lam"],np.arange(320))
    kernel*=face.P
    transfer_n=len(B["rho"])-1
    tail_bank=[]
    loc_history=[]
    cert_active={}
    info={}
    dormant=face.core.w.copy()
    Xmask=np.array([float(np.max(B["f"][b])) for b in d.bands])*face.P
    floor_V=d.floor_operator()[0]
    outer=d.bands[4]
    refsigma=1+2e-10
    cls=face.cls
    caps0=cls.caps
    Model=audit.Model
    refine0,face0=Model.refine,Model.face_bound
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
        for out in islice(src0(*a,**kw), limit):
            mem["input"]=out
            j=round(out[2]["t"]/d.h)-1
            if j>=ON:
                H=floor_V[outer]+d.blocks(out[3][:,outer])
                size=np.max(np.sum(abs(H),axis=2),axis=1)
                delta=1e-10*(1+size)
                H0=H-(.189+delta)[:,None,None]*np.eye(3)
                chol=np.linalg.cholesky(H0)
                err=np.max(np.sum(abs(chol@chol.transpose(0,2,1)-H0),axis=2),axis=1)
                cert_active[j]=float(np.min(delta-err-4e-12*(1+size)))
                assert cert_active[j]>0
            yield out

    def cells(model,radii,cr):
        mem["radii"]=np.array(radii)
        return cells0(model,radii,cr)

    def transform(self,cur,best):
        j=mem["j"]
        X=np.asarray(cur["volumen"])
        jump=mem["jump"]
        pair=mem["pair"]
        if pair is not None:
            gain,L=pair
            u=np.divide(L*L,gain*gain,out=np.zeros_like(gain),where=gain>0)
        all_hist=np.asarray([*accepted,(0.,0.,jump)])
        jm=np.r_[np.cumprod(all_hist[:0:-1,2])[::-1],1.]*P
        fb_old=[]; eff=[]
        for k,M in enumerate(models):
            fb=min(cur["fuerza_resto"][4]*M["ratio"],np.linalg.norm(M["masks"]*mem["rem"]*X)*P)
            if pair is not None:
                fb=min(fb,ext.dual(W,X*X,M["w"]*gain*gain,u,4)[0])
            F=np.linalg.norm(M["f"]*best)*P
            sx=cur["cota_Sx"][4]*M["ratioS"]
            e=F+fb+sx+mem["pos"]+mem["vel"]
            krow=M["ker"][:j+1][::-1]*jm
            eff.append((F,fb,sx,e,krow))
            fb_old.append(float(krow@np.r_[all_hist[:-1,k],e]))
        original=np.array([cur["fuerza_resto"][4],eff[0][1],eff[1][1]])
        chosen=original.copy()
        first=np.array(fb_old)
        oldE4=cur["energia"][4]
        pending=None
        if j>=ON and pair is not None:
            U=np.stack([M["w"].copy() for M in models])
            U[:,:outer.start]=0.
            extended=np.vstack([W,U])
            b=np.r_[X**2,refsigma*first**2/.189]
            assert cert_active[j]>0
            for k,target in enumerate([W[4],*map(lambda x:x["w"],models)]):
                upper,margin=regional.certified(extended,b,target*gain*gain,u,4,j in (ON,233))
                assert margin>=0
                chosen[k]=min(chosen[k],upper)
            if chosen[0]<original[0]:
                f4=np.linalg.norm(self.shapes*best,axis=1)[4]
                h=self.history[-1].copy()
                h[4]=(f4+chosen[0]+cur["cota_Sx"][4])*refsigma
                if h[4]<self.history[-1][4]:
                    ny=np.sum(self.E[:j+1,4]*np.array(self.numeric[::-1]))
                    hist4=np.r_[h[4],[x[4] for x in self.history[-2::-1]]]
                    eng=ny+np.sum(self.E[:j+1,4]*hist4)
                    pending=(h,float(chosen[0]),min(oldE4,float(eng*refsigma)))
        new_terms=[]; new_energies=[]
        for k,(F,fb,sx,e,krow) in enumerate(eff):
            v=F+chosen[k+1]+sx+mem["pos"]+mem["vel"]
            new_terms.append(v)
            new_energies.append(float(krow@np.r_[all_hist[:-1,k],v]))
        oldfb=cur["fuerza_resto"][1]
        fs=float(np.linalg.norm(B["f"]*best))*face.P
        fb=min(oldfb*B["ratio"],np.linalg.norm(Xmask*mem["rem"]*X)*face.P)
        if pair is not None:
            fb=min(fb,ext.dual(W,X**2,B["weight"]*gain*gain,u,1)[0])
        s0=cur["cota_Sx"][1]
        s1=np.minimum(s0,mem.get("tail",np.full(transfer_n,s0)))
        sh=float(np.sqrt(B["rho"][0]*s0**2+np.diff(B["rho"])@(s1**2)))*face.P
        local_now=fs+fb+sh+mem["pos"]+mem["vel"]
        weights=kernel[:j+1][::-1]*np.r_[np.cumprod(all_hist[:0:-1,2])[::-1],1.]
        local_en=float(weights@np.r_[loc_history,local_now])
        mem.update(local_en=local_en,local_now=local_now,new_terms=new_terms,energias=new_energies,
                   first=first.tolist(),before=original.tolist(),after=chosen.tolist(),oldE4=oldE4,pending=pending)

    def advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
        j=len(self.rows)
        mem.update(j=j,which=None,pair=None)
        if shift_cap is None:
            mem.pop("tail",None)
        adv0(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=shift_cap,feedback_cap=feedback_cap)
        mem.update(rem=remainder,pos=np.sqrt(self.op**2+op_extra)*row["pos"],
                   vel=row["vel"],jump=jump,best=best)
        assert j==len(self.rows)-1==len(accepted)==len(loc_history)
        # The nested solver will try shift/feedback caps before final
        # refinement. Do not touch any of those preliminary comparisons.
        mem["state"]=self
        mem["transformed"]=False

    def capture(self,j,radii,current,cr):
        val=caps0(self,j,radii,current,cr)
        if val is None:return val
        if not tail_bank:
            assert np.max(abs(face.core.w-dormant))>.001
            for k in config_cuts:
                sl=slice(k,cap_end)
                proxy=SimpleNamespace(o=d.o,floor_operator=d.floor_operator,
                    geometry=d.geometry,bands=(sl,sl))
                tail_bank.append(face.proj.setup(proxy,face.core))
        mem["tail"]=np.array([face.proj.cap(g,cr) for g in tail_bank])
        return val

    def candidate_face(self,x,e):
        base=face0(self,x,e)
        if not mem.get("refining",False) or mem["j"]<ON:
            return base
        assert self.active_face
        new=min(base,self.gamma*mem["local_en"]*face.P)
        mem["caras"]=[float(base),float(new),float(self.gamma)]
        return new

    def refine(self,*a,**kw):
        assert not mem["transformed"]
        cand=mem["state"]
        transform(cand,cand.rows[-1],mem["best"])
        mem["transformed"]=True
        mem["caras"]=None
        mem["refining"]=True
        try:return refine0(self,*a,**kw)
        finally:mem["refining"]=False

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
        if True:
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
        v=v.copy()
        b1,m1=block,bm
        v[1]=min(v[1],b1)
        return v,min(mar,m1)

    def solve(*arg,**kw):
        policy=kw["radii_policy"]
        p0=kw["point_refiner"]
        o0=kw["budget_observer"]
        cm=kw["core_model"]
        if mode=="radio_fijo":
            start0=policy.start
            def start(j,ladder,idx,log):
                orig=start0(j,ladder,idx,log)
                if not ON<=j<len(fixed_rows):return orig
                wanted=np.array(fixed_rows[j]["radios"])
                k=np.searchsorted(ladder,wanted)
                np.testing.assert_array_equal(ladder[k],wanted)
                return k
            def test(j,ladder,idx,entry,pt,cr,**ka):
                # No retry or bypass: cont.solve keeps its own exact ok.
                return True,idx
            test0=policy.test
            policy.start,policy.test=start,lambda j,*a,**kw:test(j,*a,**kw) if j>=ON else test0(j,*a,**kw)
            kw["limit"]=len(fixed_rows)
        def point(j,rad,entry,cur,state,pt):
            assert mem["j"]==j and len(accepted)==j and mem["transformed"]
            val=p0(j,rad,entry,cur,state,pt)
            # All original point converters first consume their own unmodified
            # candidate. Commit the tighter source to this accepted-history
            # candidate only after those equivalence checks.
            if mem["pending"] is not None:
                hist,fb4,e4=mem["pending"]
                state.history[-1]=hist
                cur["fuerza_resto"][4]=fb4
                cur["energia"][4]=e4
            E=np.asarray(cur["energia"],np.longdouble)
            X=np.asarray(cur["volumen"])
            fterms=mem["energias"]
            mem["this"]=(*mem["new_terms"],mem["jump"])
            if j>=cutoff6:
                orig=q.q.boxes.env(bank,4,X,E)
                for k in range(2):
                    if k and j<TARGET:break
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
            j=len(state.rows)-1
            info[j]=dict(caras=mem.get("caras"),local=float(mem["local_en"]),fuente_local=float(mem["local_now"]),
                         provisional=mem["first"],resto_antes=mem["before"],resto_despues=mem["after"],
                         E4_provisional=mem["oldE4"],margen=cert_active.get(j),
                         D=cr["D"],Q=cr["Q"],beta=cr["beta"])
            if ok:
                accepted.append(mem["this"])
                loc_history.append(mem["local_now"])
        kw.update(point_refiner=point,budget_observer=observer)
        try:return solve0(*arg,**kw)
        finally:
            if mode=="radio_fijo":
                policy.start,policy.test=start0,test0
    f=q.PRIOR/"resultado.json"
    exists=f.exists()
    if not exists:f.write_bytes(q.packet("resultado"))
    d.Comparison.advance,ext.joint,ext.cells,d.sources,cont.solve=advance,joint,cells,source,solve
    cls.caps= capture
    Model.refine,Model.face_bound=refine,candidate_face
    try:embedded=q.blocks.study(step,march,table)
    finally:
        d.Comparison.advance,ext.joint,ext.cells,d.sources,cont.solve=adv0,joint0,cells0,src0,solve0
        cls.caps=caps0
        Model.refine,Model.face_bound=refine0,face0
        if not exists:f.unlink()
    result=embedded["marcha"]["ensayo"]["resultado"]
    assert len(accepted)==round(result["prefijo"]/d.h)
    actual={round(z["t"]/d.h)-1:z for z in result["filas"]}
    assert all(actual[j]==row for j,row in baseline_rows.items() if j<START)
    return result,states,info,dict(margenes=[M["margin"] for M in models],tasa_7=float(rate7),
                                   tasa_caras=B["lam"],convoluciones_confirmadas=len(accepted))


def study(step,march,table):
    control=scan.packet(HERE.parent/"e1_e7_causal_20261129")["causal"]
    fixed=scan.packet(HERE.parent/"caras_energia_local_20261129")
    frozen=scan.packet(HERE.parent/"diagnostico_2925_20261129")
    chk=control["ultima"].copy()
    assert control["prefijo"]==29.125
    assert len(control["filas"])==234 and not chk["aceptado"]
    assert all(chk[k]==frozen["control"][k]==fixed["control"][k] for k in ("entrada","radios","punto"))
    frozen_pts=chk["punto"].copy()
    frozen_pts[0]=fixed["perfiles"][0]["envolventes"]["32"]["nucleo"]
    frozen_pts[4]=fixed["exterior_reservado"]["cota"]
    assert np.all(np.maximum(frozen_pts,chk["entrada"])<=np.array(chk["radios"]))
    baseline=json.loads(ref.packet("marcha"))["actual"]["marcha"]["ensayo"]["resultado"]
    prior, raw, _, _=m.run(step,march,table,baseline,"causal","bloques")
    assert prior["prefijo"]==control["prefijo"]
    assert json.loads(json.dumps(list(raw.values()),allow_nan=False))==control["filas"]
    print("control",prior["prefijo"],chk["t"],flush=True)
    out=dict(ini=ON,control=dict(prefijo=control["prefijo"],ultima=chk,
                                 filas_reproducidas=234,filas_reproducidas_pre_activacion=ON),
             cierre_archivado=dict(punto=frozen_pts,entrada=chk["entrada"],radios=chk["radios"]))
    for mode in ("radio_fijo","causal"):
        res,rows,info,guide=run(step,march,table,baseline,control,mode)
        assert json.loads(json.dumps([rows[j] for j in range(ON)],allow_nan=False))==control["filas"][:ON]
        seq=list(rows.values())
        assert len(info)==len(rows)
        assert len(res["filas"])<=len(rows)
        assert all((v["aceptado"] or a==len(seq)-1) for a,v in enumerate(seq))
        for j in range(1,len(seq)):np.testing.assert_array_equal(seq[j]["entrada"],seq[j-1]["punto"])
        for j in range(ON,len(seq)):
            a=info[j]
            if a["caras"] is not None:
                assert 0<=a["caras"][1]<=a["caras"][0]
            assert np.all(np.asarray(a["resto_despues"])<=np.asarray(a["resto_antes"]))
        if mode=="radio_fijo":
            assert all(rows[j]["radios"]==control["filas"][j]["radios"] for j in range(len(rows)))
        print(mode,res["prefijo"],seq[-1]["t"],seq[-1]["punto"],flush=True)
        out[mode]=dict(prefijo=res["prefijo"],ultima=seq[-1],guia=guide,
                       filas=seq,detalles=[info[j] for j in range(len(seq))])
        (HERE/"resultado_en_curso.json").write_text(json.dumps(out,allow_nan=False)+"\n")
        if mode=="radio_fijo" and res["prefijo"]<29.25:break
    return out

if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
