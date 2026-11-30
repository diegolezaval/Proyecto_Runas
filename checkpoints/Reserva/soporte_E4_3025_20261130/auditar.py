"""Read-only replay of the causal march and fixed-history nuclear budget."""
from pathlib import Path
import gzip,hashlib
import sys, json, importlib.util
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/"masas_dos_bandas_causal_20261129"
spec=importlib.util.spec_from_file_location("masa_publicada",SOURCE/"marchar_masas.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
CURRENT=HERE.parent/"caras_j163_causal_20261130"
END=241
FACE_ON=163
a=m.variant.audit
d,o,h=a.d,a.o,a.DT
P=a.pad


def study(step,march,table):
    lp=m.lp
    _,_,baseline=lp.archive_state()
    control=lp.scan.packet(m.BOOK)["causal"]
    packet=gzip.decompress(b"".join(f.read_bytes() for f in sorted(CURRENT.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(packet).hexdigest()=="909491328d19c09123aa6de161a05349aa4d15d98e56cdf9be7301dc8c4fae39"
    archived=json.loads(packet)
    Model=a.Model
    r0,t0,cert=Model.refine,Model.trial,m.regional.certified
    local,rows,trials={}, {}, {}
    last={}
    candidates=[]
    outside={}
    last_outer={}
    ext=m.Extended()
    windows=(1,8,16,32,64,96,END+1)
    first_outer=END+1-96
    radial=d.g.r
    expected="71603c806f091e9c1f01ca5c5705768f455705857cbe3bfbcebfe36aa30b8812"
    reference=HERE.parent/"doble_rechazo_3025_20261130"
    loaded=gzip.decompress(b"".join(p.read_bytes() for p in sorted(reference.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(loaded).hexdigest()==expected
    audited=json.loads(loaded)
    _,sign,ev,_=d.floor_operator()
    active_shift=ev.max(axis=1)>0
    atlas={}
    pad=m.variant.P
    W0=d.geometry()[0]
    for left,right,rate_s in ((160,240,.25),(185,238,.25),(198,239,.25),(206,241,.25),
                              (206,241,.15),(215,238,.25),(213,242,.35),(202,237,.35)):
        weight=np.exp(-rate_s*np.maximum.reduce([left-radial,radial-right,0*radial]))
        e=d.loc.face[:-1]*np.diff(weight)**2/(weight[:-1]+weight[1:])
        rate=float(.5*np.sqrt(max((np.r_[e,0]+np.r_[0,e])/(d.g.w*weight)))*pad)
        root=np.sqrt(weight)
        ker=d.causal.gains(rate,np.arange(END+1))[1]
        atlas[(left,right,rate_s)]=dict(w=weight,root=root,rate=rate,kernel=ker,
            fac=float(max(root/W0[4]))*pad,shift=float(max((root/W0[4])[active_shift]))*pad,
            masks=np.array([max(root[b]) for b in d.bands]))
    breaks=np.array([0,10,40,60,100,160,200,215,240,float(radial[-1])+1])
    region=np.searchsorted(breaks,radial,side="right")-1
    def solve_lp(W,b,c,u,witness=False):
        hit=(c>0)&(u>0)
        if not hit.any():return 0.,0.,[0.]*(len(breaks)-1) if witness else None
        W=W[:,hit];c=c[hit];u=u[hit]
        div=np.maximum(b,1e-300)
        C=c*u
        scale=C.max()
        fit=linprog(-C/scale,A_ub=(W*u)/div[:,None],b_ub=np.ones(len(b)),
                    bounds=(0.,1.),method="highs")
        if not fit.success:return np.inf,0.,None
        lam=np.maximum(0.,-fit.ineqlin.marginals)*(scale/div)
        val,gap=m.variant.ext.evaluate_dual(W,b,c,u,lam)
        assert gap>=0
        primal=None
        if witness:
            f=np.clip(fit.x,0,1)
            shrink=max(1.,float(max((W*u)@f/div)))
            f*=1/(shrink*(1+2e-10))
            assert np.all((W*u)@f<=div*(1+1e-13))
            terms=C*f
            primal=np.bincount(region[hit],weights=terms,minlength=len(breaks)-1).tolist()
            assert np.sqrt(sum(primal))<=val*(1+1e-12)
        return val,gap,primal

    def capture_outer(z):
        # Reconstruct the committed exterior work, not the provisional E4
        # consumed by the middle-band form.
        j=z["j"]
        state=z["self"]
        cur=z["cur"]
        mem=z["mem"]
        chosen=z["chosen"]
        pending=z["pending"]
        F=float(np.linalg.norm(state.shapes*z["best"],axis=1)[4])
        S=cur["cota_Sx"][4]
        numeric=np.array([mem["pos"],mem["vel"]])
        native=np.array([F,chosen[0] if pending is not None else cur["fuerza_resto"][4],S])
        h4=pending[0][4] if pending is not None else state.history[-1][4]
        scale=h4/native.sum() if native.sum() else 1.
        n4=numeric*(state.numeric[-1]/numeric.sum()) if numeric.sum() else numeric
        parts=np.array([np.r_[scale*native,n4],
                        *[np.r_[v[0],chosen[k+1],v[2],numeric] for k,v in enumerate(z["eff"])]])
        cur0=np.array([h4,*mem["new_terms"]])
        a.same(parts.sum(axis=1),cur0+np.r_[state.numeric[-1],0.,0.])
        spectral=[]
        witness=None
        B=z["W"];threshold=z["X"]**2
        if z["pair"] is not None:
            gains=z["gain"]**2
            u=z["u"]
            if j>=ext.first:
                v=np.stack([M["w"] for M in z["models"]])
                n=v.copy();n[:,:ext.o]=0.
                B=np.vstack([B,n,v*ext.floor])
                threshold=np.r_[threshold,m.P*z["first"]**2/.189,m.P*np.asarray(mem["energias"])**2]
                assert ext.checked[j]>0.
            if j>=first_outer:
                val,ming,primal=solve_lp(B,threshold,B[4]*gains,u,witness=True)
                witness=dict(dual=val,holgura=ming,regiones=primal)
        for M in atlas.values():
            force=float(np.linalg.norm(M["root"]*z["best"]))*pad
            fb=min(chosen[0]*M["fac"],float(np.linalg.norm(M["masks"]*mem["rem"]*z["X"]))*pad)
            if z["pair"] is not None:
                dual,gap,_=solve_lp(B,threshold,M["w"]*gains,u)
                if dual<fb:fb=dual
            spectral.append([force,fb,S*M["shift"],*numeric])
        outside[j]=dict(emision=parts.tolist(),E4_provisional=z["oldE4"],
                        testigo=witness,espectral=spectral,salto=float(mem["jump"]))
        if j==END:
            effective=z["refsigma"] if pending is not None else 1.
            k4=state.E[:j+1,4][::-1]*z["jm"]/m.variant.P*effective
            last_outer["kernels"]=np.column_stack([k4,*[v[4] for v in z["eff"]]])

    def capture_local(j, fs, fb, sh, mem, weights):
        local[j]=(np.array([fs,fb,sh,mem["pos"],mem["vel"]]), np.array(weights), mem["local_en"])
    def capture_candidate(j, rad, entry, val, scope):
        if j==END:
            last_outer.update({k:scope[k] for k in ("E","X","models","bank","fterms")})
            candidates.append(dict(radios=np.asarray(rad).tolist(),entrada=np.asarray(entry).tolist(),
                                   puntos=np.asarray(val).tolist(),local=local[END][2],
                                   D=rows[END]["D"],Q=rows[END]["Q"],beta=rows[END]["beta"]))
    # Install only read-only recorders in a private in-memory copy. Leave
    # the archived motor on disk intact and require exact rows and details.
    observed=dict(vars(m.variant), capture_local=capture_local,capture_candidate=capture_candidate,capture_outer=capture_outer,FACE_ON=FACE_ON)
    raw=m.MOTOR.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="675a912cc6c5052c0f30b1fb52f03f1cab8f42ee2b69593478ccecbacd81365f"
    src=raw.decode()
    gate='if not mem.get("refining",False) or mem["j"]<ON:'
    assert src.count(gate)==1
    src=src.replace(gate,gate.replace("<ON:","<FACE_ON:"))
    anchors=[
        ('    def advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):',
         '        capture_local(j, fs, fb, sh, mem, weights)\n        capture_outer(locals())\n\n'),
        ('            return val\n        def observer(state,best,rem,jump,op,row,cr,ok):',
         '            capture_candidate(j, rad, entry, val, locals())\n')]
    for anchor,insert in anchors:
        assert src.count(anchor)==1
        src=src.replace(anchor,insert+anchor)
    exec(compile(src,str(m.MOTOR),"exec"),observed)
    def certified(*args):
        f=sys._getframe(1)
        if f.f_code.co_filename in (lp.SRC,str(m.MOTOR)) and f.f_code.co_name=="transform" and f.f_locals["j"]>=221:
            args=(*args[:-1],True)
        return cert(*args)
    def trial(self,*args,**kwargs):
        r=t0(self,*args,**kwargs)
        if self.active_work:trials["current"]=r.copy()
        return r
    def refine(self,old,x,e,J,qcoeff,row,F,beta_in):
        j=round(row["t"]/h)-1
        r=r0(self,old,x,e,J,qcoeff,row,F,beta_in)
        wk=r["trabajo_conjunto"]
        I,Z,f=(wk[k] for k in ("interior","transicion","caras"))
        sep=r["no_lineal"]
        direct=min(F+sep+f,float(P*(np.longdouble(F)+wk["conjunto"])))
        n=np.hypot(I,Z+f)
        if direct<F+sep+f:
            factor=(wk["conjunto"]/n)*P if n else 0.
            parts=[P*F,factor*I*I/n if n else 0.,factor*Z*(Z+f)/n if n else 0.,factor*f*(Z+f)/n if n else 0.]
        else:
            a.same(sep,np.hypot(I,Z))
            parts=[F,I*I/sep if sep else 0.,Z*Z/sep if sep else 0.,f]
        vol=self.uw@x
        qcap=self.uw@(e+2*o.om*x)
        integral=self.Q+h*r["dq"]
        dq=[*np.asarray(self.parts["proyeccion"]),sum(self.parts["fase"]),
            sum(self.parts["conmutador"]),self.parts["fuente"],self.parts["defecto_pos"],self.parts["defecto_vel"]]
        a.same(sum(dq),r["dq"])
        Ddot=[*parts,o.kc*r["dq"],d.p.op*row["pos"],row["vel"],o.eps*vol]
        a.same(r["D"],self.D+h*sum(Ddot))
        a.same(r["Q"],min(integral,qcap))
        co=[(0.,0.,1.),(2*o.om/np.sqrt(o.gap),abs(o.gamma),1.),(self.phase_dual,abs(o.gamma)+1e-12,1+1e-12)]
        bs=[vol,*[(beta_in+h*(b*r["D"]+g*r["Q"]+row["pos"]))*p for b,g,p in co[1:]]]
        choice=int(np.argmin(bs))
        a.same(r["beta"],bs[choice])
        quad=P*(self.coef*r["D"]+np.hypot(self.kap*r["Q"],self.phase*r["beta"]))
        lin=trials["current"]["punto"]
        a.same(r["punto"],min(quad.max(),lin))
        rows[j]=dict(t=row["t"],entrada=[self.D,self.Q,beta_in],D=r["D"],Q=r["Q"],beta=r["beta"],
                     Ddot=Ddot,dq=dq,Q_integral=bool(integral<=qcap),Q_volumen=qcap,beta_rama=choice,
                     beta_coef=co[choice],beta_volumen=vol,pos=row["pos"],F=F,I=I,Z=Z,caras=f,
                     caras_previas=float(self.gamma*e[1]),gamma=self.gamma,separado=sep,directo=direct,
                     punto=r["punto"],cuadratura=bool(quad.max()<=lin),rmax=d.g.r[quad.argmax()])
        last.update(coef=np.array([self.coef,self.kap,self.phase]),volb=self.uw.copy(),
                    phaseb=self.pw.copy(),commb=self.cw.copy(),qcoeff=np.asarray(qcoeff).copy())
        return r
    m.regional.certified=certified
    Model.refine,Model.trial=refine,trial
    try:
        res,states,info,_=observed["run"](step,march,table,baseline,control,"causal",extension=ext)
    finally:
        m.regional.certified=cert
        Model.refine,Model.trial=r0,t0
    for series,key in [(states,"filas"),(info,"detalles")]:
        assert json.loads(json.dumps(list(series.values()),allow_nan=False))==archived[key]
    assert len(states)==len(rows)==len(local)==END+1 and res["prefijo"]==30.125
    end=rows[END]
    assert end["cuadratura"] and end["punto"]==states[END]["punto"][0]
    rejected=np.flatnonzero(np.maximum(states[END]["punto"],states[END]["entrada"])>states[END]["radios"]).tolist()
    assert rejected==[0,4]
    frec=np.array([local[j][0] for j in rows])
    L=[]
    accD=np.zeros(8);accQ=np.zeros(11);accB=np.zeros(11)
    for j,r in rows.items():
        a.same([accD.sum(),accQ.sum(),accB.sum()],r["entrada"])
        a.same(frec[j].sum(),info[j]["fuente_local"])
        pieces=local[j][1][:,None]*frec[:j+1]
        a.same(pieces.sum(),local[j][2])
        if j>=FACE_ON:
            a.same(r["caras"],min(info[j]["caras"][0],r["gamma"]*pieces.sum()*m.variant.face.P))
        accD=accD+h*np.array(r["Ddot"])
        if r["Q_integral"]:accQ[:10]+=h*np.array(r["dq"])
        else:accQ=np.r_[np.zeros(10),r["Q"]]
        if r["beta_rama"]==0:accB=np.r_[np.zeros(10),r["beta"]]
        else:
            b,g,p=r["beta_coef"]
            accB=p*(accB+h*np.r_[b*accD,g*r["Q"],r["pos"],0.])
        a.same([accD.sum(),accQ.sum(),accB.sum()],[r["D"],r["Q"],r["beta"]])
        L.append(dict(energia_local=pieces.sum(axis=0).tolist(),emision=frec[j].tolist(),
                      D=accD.tolist(),Q=accQ.tolist(),beta=accB.tolist()))
    F,I,Z,f,sep,orig=(np.array([r[k] for r in rows.values()]) for k in ("F","I","Z","caras","separado","directo"))
    cf,ck,cb=last["coef"]
    def compare(y):
        work=np.minimum(F+sep+y,P*(F+P*np.hypot(I,Z+y)))
        saved=np.cumsum(h*(orig-work))
        beta=0.
        for r,dt in zip(rows.values(),saved):
            b,_,p=r["beta_coef"]
            beta=0. if r["beta_rama"]==0 else p*(beta+h*b*dt)
        return float(P*max(cf*(end["D"]-saved[-1])+np.hypot(ck*end["Q"],cb*(end["beta"]-beta))))
    a.same(compare(f),end["punto"])
    def needed(fn):
        low,high=0.,1.
        if fn(high)>d.tube:return None
        for _ in range(50):
            mid=(low+high)/2
            if fn(mid)>d.tube:low=mid
            else:high=mid
        return high
    screen={}
    for n in (1,8,16,32,64,96,END+1):
        cut=len(f)-n
        delta=f.copy();delta[:cut]=0.
        rf=lambda ratio:compare(f-ratio*delta)
        local_e=np.array([local[j][2] for j in range(len(f))])
        oldface=np.array([info[j]["caras"][0] if j>=FACE_ON else f[j] for j in range(len(f))])
        panel=dict(caras_eliminadas=rf(1.),fraccion_caras=needed(rf))
        for label,k in (("Sx",2),("resto",1)):
            saved=np.array([local[j][1][cut:]@frec[cut:j+1,k] if j>=cut else 0. for j in range(len(f))])
            def source(ratio):
                y=f.copy()
                y[FACE_ON:]=np.minimum(oldface,(local_e-ratio*saved)*end["gamma"]*m.variant.face.P)[FACE_ON:]
                return compare(y)
            a.same(source(0.),end["punto"])
            panel[label]=dict(eliminada=source(1.),fraccion=needed(source))
        screen[n]=panel
    assert candidates and all(c["entrada"]==states[END]["entrada"] for c in candidates)
    earlier={}
    for first in (0,64,100,128,140,150,156,160,FACE_ON):
        y=f.copy()
        for j in range(first,FACE_ON):
            y[j]=min(y[j],rows[j]["gamma"]*local[j][2]*m.variant.face.P)
        earlier[first]=dict(primer_s=(first+1)*h,cota=compare(y),
                            filas_con_recorte=int(np.sum(y<f)),suma_recorte=float(np.sum(f-y)))
    assert earlier[FACE_ON]["cota"]==compare(f)
    for j in earlier:
        assert earlier[j]["cota"]<=earlier[FACE_ON]["cota"]*(1+1e-13)
    assert list(outside)==list(range(END+1))
    Ks=last_outer["kernels"]
    emissions=np.asarray([o["emision"] for o in outside.values()])
    actual=np.r_[states[END]["E"][4],states[END]["E6"],states[END]["E7"]]
    totals=np.sum(Ks[:,:,None]*emissions,axis=0)
    a.same(totals.sum(axis=1),actual)
    def outer(E):
        return lp.envelope(last_outer,E)
    exact=outer(actual)
    a.same(exact["cota"],states[END]["punto"][4])
    assert exact["cota"]>d.tube
    def test_reduction(delta):
        fn=lambda t:outer(np.maximum(0.,actual-t*delta))["cota"]
        return dict(fraccion=needed(fn),cota_total=fn(1.))
    r4=np.asarray([v["testigo"]["regiones"] if v["testigo"] and v["testigo"]["regiones"] is not None
                   else [0.]*(len(breaks)-1) for v in outside.values()])
    # Allocate each archived FB emission proportionally to its maximizing
    # relaxation witness, then apply the E4 transport kernel.
    shares=np.divide(r4,r4.sum(axis=1)[:,None],out=np.zeros_like(r4),where=r4.sum(axis=1)[:,None]>0)
    contrib=shares*(Ks[:,0]*emissions[:,0,1])[:,None]
    by_region={min(n,END+1):contrib[-n:].sum(axis=0).tolist() for n in (1,8,16,32,64,96)}
    residuals={}; scores=[]
    env0=lp.q.q.boxes.env(last_outer["bank"],4,last_outer["X"],last_outer["E"])
    forms=[env0]
    for k,M in enumerate(last_outer["models"]):
        vec=float(np.sqrt(actual[0]**2+M["b"]*last_outer["E"][3]**2+M["a"]*np.longdouble(actual[k+1])**2))*pad
        forms.append(M["cf"]*vec)
    incumbent=np.stack(forms).min(axis=0)
    a.same(incumbent.max(),exact["cota"])
    jumps=np.asarray([v["salto"] for v in outside.values()])
    J=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]*pad
    histories=np.asarray([v["espectral"] for v in outside.values()])
    weights=d.geometry()[0]**2
    for k,(tag,M) in enumerate(atlas.items()):
        k8=M["kernel"][::-1]*J
        terms=k8@histories[:,k,:]
        e8=terms.sum()
        for alpha in (.25,.5,1.,2.,4.,8.,16.,32.):
            cf,margin=lp.q.conversion(weights[4]+alpha*M["w"],1.,alpha)
            v=cf*(float(np.sqrt(np.longdouble(actual[0])**2+alpha*np.longdouble(e8)**2))*pad)
            low=np.minimum(incumbent,v)
            ix=int(np.argmax(low))
            scores.append(dict(perfil=tag,alpha=alpha,tasa=M["rate"],E8=float(e8),fuentes=terms.tolist(),
                               margen_FV=margin,cota=float(low[ix]),r=float(radial[d.bands[4]][ix]),
                               celdas_fuera=int(np.sum(low>d.tube)),cota_sola=float(v.max())))
    scores.sort(key=lambda x:x["cota"])
    external=dict(activa=exact,orden=["E4","E6","E7"],fuentes=totals.tolist(),
                  E4_provisional=outside[END]["E4_provisional"],E4=actual[0],
                  cortes_regionales=breaks.tolist(),reparto_testigo=by_region,
                  candidatos_E8=scores,serie=list(outside.values()))
    assert audited["exterior"]["activa"]==exact
    for j in (0,64,100,128,140,150,156,160,FACE_ON):
        assert audited["activacion_anticipada"][str(j)]==earlier[j]
    print("exterior",exact,"soportes E4",by_region,"mejores",scores[:8],flush=True)
    print("activacion anticipada",earlier,flush=True)
    print("candidatos fila final",candidates,flush=True)
    print("verificadas",len(rows),"punto",end["punto"],"r",end["rmax"],"ventanas",screen,flush=True)
    return dict(prefijo=res["prefijo"],filas_verificadas=len(rows),rechazo=states[END],
                orden_D=a.names,orden_local=a.en_names,ultima=end,detalle_final=L[-1],
                selector=candidates,activacion_anticipada=earlier,
                ventanas=screen,exterior=external,serie=list(rows.values()),historia=L)

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
