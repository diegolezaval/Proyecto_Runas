"""Causal replay from j=0 with independently guarded Sx and localized middle band."""
import builtins,sys,hashlib
from pathlib import Path
from types import ModuleType
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"caras_causal_31625_20261201"
FROZEN=HERE.parent/"recinto_3175_20261201"
FSHA="19ccc583de59db4cab568c101502c3c0b08b2c0978b391c36779fe058d8ce1d8"
BSHA="1f2d274f3052b58cf11c45d90621583c3c05f6169542b2d9161d946bbc900a85"
MOTOR=HERE.parent/"masas_dos_bandas_causal_20261129"/"motor.py"
ON=253; FACE=215; SX=190; FB=222; GUARD=1+5e-12
KEY="_runica_live3175_hooks"
sp=spec_from_file_location("causal_anterior",BASE/"marchar.py")
prior=module_from_spec(sp);sp.loader.exec_module(prior)
m,d=prior.m,prior.d
face=prior.face

def work(step,march,table):
    base=prior.prior.baseline.packet(BASE,BSHA)
    proof=prior.prior.baseline.packet(FROZEN,FSHA)
    ca=base["causal"]; assert ca["prefijo"]==31.625 and ca["rechazo"]["j"]==ON
    assert proof["escenarios"][2]["solo_Sx"]<1e-4
    r=d.g.r; shape=d.geometry()[0]; support=d.floor_operator()[2].max(axis=1)>0
    local=[]
    for l,h in ((90.,94.),(85.,99.)):
        w=np.exp(-.15*np.maximum.reduce([l-r,r-h,0*r]));root=np.sqrt(w)
        ratio=root[None,:]/shape
        edge=d.loc.face[:-1]*np.diff(w)**2/(w[:-1]+w[1:]);rate=float(.5*np.sqrt(max((np.r_[edge,0]+np.r_[0,edge])/(d.g.w*w)))*m.variant.P)
        local.append(dict(w=w,root=root,ratio=float(max(ratio[4]))*(1+2e-12),
            sx=np.max(ratio[:,support],axis=1)*(1+2e-12),
            masks=np.array([max(root[b]) for b in d.bands])*(1+2e-12),
            tasa=rate,kernel=d.causal.gains(rate,np.arange(320))[1]))
    mid=prior.load("formas_medias",HERE.parent/"energia_vecina_r60_20261130"/"marchar.py")
    ext=m.Extended()
    basecoef=mid.joint_forms(); bank0=[]
    for n,ks,ls in [(80,(1.,8.,256.,1024.,16384.),(0.,))]+[(n,(32768.,65536.,131072.,262144.,1048576.),(0.,.001,.01,.1)) for n in (80,160,320)]:
        for a in ks:
            for b in ls:
                cf,g=basecoef(3,n,b,a); assert g>0;bank0.append((a,b,cf))
    pf=HERE.parent/"cota_exterior_20261128"/"formas.py"
    s=prior.replace(pf.read_text(),"def coefficient(band,extend,lam,alpha=0):",
               "def coefficient(band,extend,lam,alpha=0,beta=0,local=None,gamma=1):")
    s=prior.replace(s,"k=weights[band,cut]+np.longdouble(alpha)*weights[3 if band==4 else 4,cut]",
               "k=np.longdouble(gamma)*weights[band,cut]+np.longdouble(alpha)*weights[2,cut]+np.longdouble(beta)*local[cut]")
    ns=dict(vars(mid.formas),__name__="formas_activas")
    exec(compile(s,str(pf),"exec"),ns)
    bank=[]
    for i,v in enumerate(local):
        for n in (80,320):
            for g,a,b in [(0.,0.,1.),(1.,0.,1.),(1.,0.,16.)]+[(1.,a,b) for a in (32768.,131072.,262144.) for b in (.25,1.,4.,16.)]:
                cf,margin=ns["coefficient"](3,n,0.,a,b,v["w"],g)
                assert margin>0
                bank.append((i,n,g,a,b,cf,margin))
    source={};sxhist=[];ehist=[];logs=[]; e9={}; half={}; shadow={}

    def register(z,trace,kernel,gm):
        j=z["j"]; assert j==len(sxhist)==len(ehist)
        jm=np.r_[np.cumprod(np.asarray(z["all_hist"])[:0:-1,2])[::-1],1.]
        source.update(j=j,trace=trace,weights=kernel[:j+1][::-1]*jm,gm=gm)
    def harvest(z):
        j=z["j"]; assert j==len(ehist)
        u=z.get("u"); X=z["X"]; mem=z["mem"]; cur=z["cur"]
        W=z["W"]; b=X**2; ex=z["extension_outer"]
        if z["pair"] is not None and j>=ex.first:
            assert ex.checked[j]>0
            loc=np.stack([v["w"] for v in z["models"]]);outer=loc.copy();outer[:,:ex.o]=0.
            W=np.vstack([W,outer,loc*ex.floor])
            b=np.r_[b,m.P*z["first"]**2/.189,m.P*np.asarray(mem["energias"])**2]
        out=[];vals=[]
        for i,p in enumerate(local):
            f=float(np.linalg.norm(p["root"]*z["best"])*m.variant.P)
            fb=min(cur["fuerza_resto"][4]*p["ratio"],z["chosen"][0]*p["ratio"],
                   np.linalg.norm(p["masks"]*mem["rem"]*X)*m.variant.P)
            previous_fb=fb; residual=None
            if j>=FB and z["pair"] is not None:
                c=p["w"]*z["gain"]**2; hit=(c>0)&(u>0.)
                if np.any(hit):
                    A,cc,cap=W[:,hit],c[hit],u[hit];obj=cc*cap;sc=float(max(obj));div=np.maximum(b,1e-300)
                    if sc>0:
                        sol=linprog(-obj/sc,A_ub=(A*cap)/div[:,None],b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
                        if sol.success:
                            lam=np.maximum(0.,-sol.ineqlin.marginals)*(sc/div)
                            v,residual=m.variant.ext.evaluate_dual(A,b,cc,cap,lam)
                            assert residual>=0 and v>=0
                            fb=min(fb,v)
            sx=min(cur["cota_Sx"][3]*p["sx"][3],cur["cota_Sx"][4]*p["sx"][4])
            terms=[f,float(fb),float(sx),float(mem["pos"]),float(mem["vel"])]
            total=float(sum(terms))
            pred=[v[i] for v in ehist]+[total]
            energy=float((p["kernel"][:j+1][::-1]*z["jm"])@pred)
            vals.append(total)
            out.append(dict(fuentes=terms,energia=energy,FB_antes=float(previous_fb),margen=residual))
        e9.update(j=j,data=out,emisiones=vals)
    def refine(self,refine0,args,kwargs,initial,mem,incoming):
        j=source["j"]; assert j==mem["j"]==e9["j"]
        trace=source["trace"];terms=trace["fuentes"].copy()
        cert=None
        if j>=SX:
            assert source["gm"]["j"]==j
            bound=np.maximum(incoming,[initial[k] for k in ("D","Q","beta")])*GUARD
            v,test=source["gm"]["fn"](*bound)
            assert v>=test; cert=float(v*GUARD)
            terms[2]=min(terms[2],cert)
        emission=float(sum(terms)); energy=float(source["weights"]@np.r_[sxhist,emission])
        assert energy<=trace["energia"]*(1+8e-13)
        half.clear();half.update(j=j,emision=emission,energia=energy,recinto_Sx=cert,fuentes=terms)
        if j<FACE:return initial
        original=float(initial["trabajo_conjunto"]["caras"])
        gamma=float(self.gamma)
        value=min(original,float(gamma*energy*face.P)*GUARD)
        bounds=np.asarray(incoming if j==FACE else shadow["accepted"])
        assert np.all(bounds<=np.asarray(incoming)+1e-15)
        assert "face_bound" not in self.__dict__ and len(args)==8 and not kwargs
        memory=self.__dict__.copy()
        self.D,self.Q,self.beta=bounds
        self.face_bound=lambda *_:value
        try:new=refine0(self,*args[:-1],float(bounds[2]))
        finally:
            if j<ON:
                self.__dict__.clear()
                self.__dict__.update(memory)
            else:
                self.D,self.Q,self.beta=incoming
                del self.face_bound
        assert all(new[k]<=initial[k]+1e-15 for k in ("D","Q","beta","punto"))
        assert new["trabajo_conjunto"]["caras"]==value
        reduced=[min(initial[k],new[k]) for k in ("D","Q","beta")]
        half.update(cara_original=original,cara_nueva=value,primera=[initial[k] for k in ("D","Q","beta")],
                    segunda=reduced,entrada_sombra=bounds.tolist())
        if j<ON:return initial
        mem["caras"][1]=value
        trace["cara_aplicada"]=value
        mem["tr025"]["cara_aplicada"]=value
        return new
    def point(z):
        j=z["j"]; assert j==e9["j"]==half["j"]
        if j<ON:return
        cur=z["cur"]; old=z["val"][3]; e2,e3=map(np.longdouble,cur["energia"][2:4])
        x=np.longdouble(cur["volumen"][3]);e4=np.longdouble(z["mem"]["oldE4"])
        env=(ext.cf*np.asarray(np.sqrt(e3**2+ext.params[:,1]*x**2+ext.params[:,2]*e4**2),float)[:,None]*mid.P).min(axis=0)
        for a,b,cf in bank0:
            env=np.minimum(env,cf*float(np.sqrt(e3**2+a*e2**2+b*x**2))*mid.P)
        for i,n,g,a,b,cf,margin in bank:
            en=np.longdouble(e9["data"][i]["energia"])
            env=np.minimum(env,cf*float(np.sqrt(g*e3**2+a*e2**2+b*en**2))*mid.P)
        new=float(env.max());z["val"][3]=min(old,new)
        half["media"]=dict(antes=float(old),alternativa=new,despues=float(z["val"][3]),formas=len(bank),E9=e9["data"])
    def save(j,ok):
        assert j==len(logs)==half["j"]==e9["j"]
        logs.append(dict(aceptada=bool(ok),**half))
        if ok:
            sxhist.append(half["emision"]);ehist.append(e9["emisiones"].copy())
            if j>=FACE:shadow["accepted"]=half["segunda"]
    plug=ModuleType(KEY)
    plug.harvest_live=harvest;plug.refine_live=refine;plug.point_live=point
    ncomp=[0]; orig=builtins.compile
    def compile_p(src,name,mode,*args,**kwargs):
        if str(name)==str(MOTOR) and isinstance(src,str) and "propose_far31" in src:
            ncomp[0]+=1
            src=prior.replace(src,"import sys,json",f"import sys,json\nfrom {KEY} import harvest_live,refine_live,point_live")
            src=prior.replace(src,'        propose_far31({**locals(),"extension_outer":extension})',
              '        harvest_live({**locals(),"extension_outer":extension})\n        propose_far31({**locals(),"extension_outer":extension})')
            src=prior.replace(src,'        try:return refine0(self,*a,**kw)',
               '        try:\n            first=refine0(self,*a,**kw)\n            return refine_live(self,refine0,a,kw,first,mem,[self.D,self.Q,self.beta])')
            src=prior.replace(src,'            states[j]=dict(t=',
                    '            point_live(locals())\n            states[j]=dict(t=')
        return orig(src,name,mode,*args,**kwargs)
    code=(BASE/"marchar.py").read_text()
    code=prior.replace(code,'    def use(gamma,mem,old_floor):','        capture_emission(z,pending[j],kernel,gd)\n    def use(gamma,mem,old_floor):')
    code=prior.replace(code,'        if ok:hist.append(row["emision"])',
                 '        save_alternative(j,ok)\n        if ok:hist.append(row["emision"])')
    scope=dict(vars(prior),__name__="marcha_3175",capture_emission=register,save_alternative=save)
    exec(compile(code,str(BASE/"marchar.py"),"exec"),scope)
    assert KEY not in sys.modules
    sys.modules[KEY]=plug;builtins.compile=compile_p
    try:result=scope["study"](step,march,table)
    finally:
        builtins.compile=orig;del sys.modules[KEY]
    c=result["causal"]; assert ncomp==[1]
    for k in ("filas","detalles"):
        assert c[k][:ON]==ca[k][:ON],k
    assert c["E8"]["serie"][:ON]==ca["E8"]["serie"][:ON]
    assert c["filas"][ON]["entrada"]==ca["filas"][ON]["entrada"]
    assert len(logs)==len(c["filas"]) and len(sxhist)==len(ehist)==round(c["prefijo"]/d.h)
    assert any("media" in x for x in logs)
    assert all(q["aceptada"]==row["aceptado"] for q,row in zip(logs,c["filas"]))
    result["recinto_causal"]=dict(control_sha256=BSHA,fijo_sha256=FSHA,activacion=ON,fuente_Sx_desde=SX,
                                 FB_media_desde=FB,cara_sombra_desde=FACE,filas_identicas=ON,serie=logs)
    print("Tramo causal",c["prefijo"],"j253",c["filas"][ON]["punto"],"rechazo",c["rechazo"]["j"],flush=True)
    return result

if __name__=="__main__":
    m.m.cont.main(work,HERE/"resultado.json")
