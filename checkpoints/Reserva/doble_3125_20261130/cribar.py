"""Frozen joint screen, preserving the archived causal selector and trajectories."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent/"fb_causal_31125_20261130"
GATE=HERE.parent/"dual_31125_20261130"
BASE_SHA="14130ad73c759d08268dadfc007d28bfe17a458ae4f5a34c673ab5373d7619ce"
G_SHA="3f021e0b4a518f2764bf05157bbeea36040e1217cc5bd2b9d50c46ad6dbad769"
def load(name,path):
    s=spec_from_file_location(name,path);o=module_from_spec(s);s.loader.exec_module(o);return o
base=load("marcha_fb_publicada",PARENT/"marchar.py")
m,d=base.m,base.d
a=m.variant.audit
o,h,P=a.o,a.DT,a.pad
face=m.variant.face
middle=load("forma_intermedia_publicada",HERE.parent/"energia_vecina_r60_20261130"/"marchar.py")
J=249

def packet(path,sha):
    x=gzip.decompress(b"".join(f.read_bytes() for f in sorted(path.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(x).hexdigest()==sha
    return x

def study(step,march,table):
    data=packet(PARENT,BASE_SHA); arc=json.loads(data); c=arc["causal"]
    gate=json.loads(packet(GATE,G_SHA))
    assert c["prefijo"]==31.125 and c["rechazo"]["j"]==J and c["rechazo"]["bandas"]==[0,3]
    start=arc["FB_causal"]["activacion"]
    t=arc["transporte025"]; tr=t["filas"]; jcore={}
    cls=a.Model
    t0,r0=cls.trial,cls.refine
    capture={}; coefficients=[]
    def trial(self,*args,**kwargs):
        z=t0(self,*args,**kwargs)
        if self.active_work:capture["lineal"]=z["punto"]
        return z
    def refine(self,old,x,e,K,qcoeff,row,F,beta_in):
        j=round(row["t"]/h)-1
        z=r0(self,old,x,e,K,qcoeff,row,F,beta_in)
        w=z["trabajo_conjunto"]
        I,Z,f=(w[k] for k in ("interior","transicion","caras"))
        s=z["no_lineal"]
        work=min(F+s+f,float(P*(np.longdouble(F)+w["conjunto"])))
        common=o.kc*z["dq"]+d.p.op*row["pos"]+row["vel"]+o.eps*(self.uw@x)
        a.same(z["D"],self.D+h*(work+common))
        cap=self.uw@x
        b0=2*o.om/np.sqrt(o.gap);g0=abs(o.gamma);b1=self.phase_dual;g1=g0+1e-12
        a.same(z["beta"],min(cap,beta_in+h*(b0*z["D"]+g0*z["Q"]+row["pos"]),
                             (beta_in+h*(b1*z["D"]+g1*z["Q"]+row["pos"]))*(1+1e-12)))
        vals=self.coef*z["D"]+np.hypot(self.kap*z["Q"],self.phase*z["beta"])
        quad=float(max(vals)*P);lin=capture["lineal"]
        a.same(z["punto"],min(lin,quad))
        jcore[j]=dict(entrada=[self.D,self.Q,beta_in],D=z["D"],Q=z["Q"],beta=z["beta"],beta_cap=cap,
            fase=[b0,g0,b1,g1],F=F,I=I,Z=Z,caras=f,NL=s,trabajo=work,pos=row["pos"],
            lineal=lin,cuadratura=quad,r=float(d.g.r[vals.argmax()]))
        if j==J:coefficients[:]=[self.coef.copy(),self.kap.copy(),self.phase.copy()]
        return z
    cls.refine,cls.trial=refine,trial
    try:rep=base.study(step,march,table)
    finally:cls.refine,cls.trial=r0,t0
    assert (json.dumps(rep,separators=(",",":"),allow_nan=False)+"\n").encode()==data
    assert list(jcore)==list(range(J+1))
    rows=list(jcore.values())
    f=c["rechazo"]["fila"]
    target=np.asarray(f["radios"]); original=np.asarray(f["punto"])
    r=rows[-1]
    assert min(r["lineal"],r["cuadratura"])==f["punto"][0]
    F,I,Z,faces,sep,old_work=(np.asarray([q[k] for q in rows]) for k in ("F","I","Z","caras","NL","trabajo"))
    cf,ck,cb=coefficients
    def cost(z):
        w=np.minimum(F+sep+z,np.asarray(P*(F+np.asarray(P*np.hypot(I.astype(np.longdouble),Z+z.astype(np.longdouble)),float)),float))
        delta=np.cumsum(h*(old_work-w))
        beta=0.
        for q,v in zip(rows,delta):
            b0,g0,b1,g1=q["fase"]
            prev=q["entrada"][2]-beta
            D=q["D"]-v
            beta=q["beta"]-min(q["beta_cap"],prev+h*(b0*D+g0*q["Q"]+q["pos"]),
                              (prev+h*(b1*D+g1*q["Q"]+q["pos"]))*(1+1e-12))
        q=rows[-1]
        v=P*max(cf*(q["D"]-delta[-1])+np.hypot(ck*q["Q"],cb*(q["beta"]-beta)))
        return float(min(q["lineal"],v))
    a.same(cost(faces),f["punto"][0])
    K=np.zeros((J+1,J+1))
    g=d.causal.gains(t["tasa"],np.arange(J+1))[1]*face.P
    jump=np.asarray([q["salto"] for q in tr])
    energy=np.array([q["energia"] for q in tr])
    for j in range(J+1):
        K[j,:j+1]=g[:j+1][::-1]*np.r_[np.cumprod(jump[j:0:-1])[::-1],1.]
        a.same(K[j,:j+1]@np.asarray([v["emision"] for v in tr[:j+1]]),energy[j])
    caps=np.array([q.get("cara_original",faces[j]) for j,q in enumerate(tr)])
    cut=np.zeros(J+1)
    for q in gate["certificados"]:
        j=q["j"]
        if j>=start:break
        a.same(q["emisiones_anteriores"],tr[j]["fuentes"][1:3])
        cert=q["FB"]
        assert cert["margen"]>=0
        cut[j]=max(0.,tr[j]["fuentes"][1]-cert["cota"])
    assert np.any(cut>0)
    onset=arc["activacion"]["caras"]
    gamma=c["rechazo"]["detalle"]["caras"][2]
    def head_at(j):
        delta=K@np.where(np.arange(J+1)>=j,cut,0.)
        val=faces.copy()
        val[onset:]=np.minimum(caps[onset:],(energy[onset:]-delta[onset:])*gamma*face.P)
        return val,delta
    nuclear=[]
    for j in (241,237,233,229,225,221,217):
        y,delta=head_at(j)
        v=cost(y)
        nuclear.append(dict(activacion=j,cota=v,n_emisiones=int(np.count_nonzero(cut[j:])),
                            energia_descontada=float(delta[-1]),pasa=bool(v<=target[0])))
    a.same(nuclear[0]["cota"],original[0])
    raw=arc["seguimiento"][str(J)]
    E2,E3,X,E4=map(np.longdouble,[raw[k] for k in ["E2","E3","X3","E4_provisional"]])
    ext=m.Extended(); radial=d.g.r[d.bands[3]]
    env_old=(ext.cf*np.asarray(np.sqrt(E3**2+ext.params[:,1]*X**2+ext.params[:,2]*E4**2),float)[:,None]*middle.P).min(axis=0)
    assert float(max(env_old))==raw["envolvente_vieja"]
    coeff=middle.joint_forms()
    n=80; c0,margin0=coeff(3,n,0.,1.)
    old_form=c0*float(np.sqrt(E3**2+E2**2))*middle.P
    env=np.minimum(env_old,old_form)
    assert max(env)==original[3] and radial[env.argmax()]==raw["r"]
    forms=[]
    for n in (80,160,320):
        for alpha in (1.,2.,4.,8.,16.,32.,64.,256.,1024.,4096.,16384.,65536.):
            if n==80 and alpha==1.:continue
            ff,guard=coeff(3,n,0.,alpha)
            value=ff*float(np.sqrt(E3**2+np.longdouble(alpha)*E2**2))*middle.P
            combined=np.minimum(env,value)
            i=int(combined.argmax())
            forms.append(dict(collar=n,alpha=alpha,cota=float(combined[i]),r=float(radial[i]),
                              margen_FV=guard,pasa=bool(combined[i]<=target[3])))
    joint=[]
    for nn in nuclear:
        for mm in forms:
            v=original.copy();v[0]=nn["cota"];v[3]=mm["cota"]
            gaps=target-np.maximum(v,f["entrada"])
            joint.append(dict(activacion=nn["activacion"],collar=mm["collar"],alpha=mm["alpha"],
                              punto=v.tolist(),margenes=gaps.tolist(),pasa=bool(min(gaps)>=0.)))
    ok=[z for z in joint if z["pasa"]]
    take=min(ok,key=lambda z:(-z["activacion"],z["collar"],z["alpha"])) if ok else None
    # Also record a minimally enlarged candidate requiring 0.25% point margin
    # in both adjusted bands; the other three retain the archived margins.
    safe=[z for z in ok if all(z["margenes"][i]>=.0025*target[i] for i in (0,3))]
    robust=min(safe,key=lambda z:(-z["activacion"],z["collar"],z["alpha"])) if safe else None
    print("núcleo",nuclear,"primera conjunta",take,"alternativa margen",robust,flush=True)
    return dict(insumos=[BASE_SHA,G_SHA],prefijo=c["prefijo"],filas_verificadas=len(rows),fila=f,
                nucleo_ultima=r,media_original=dict(cota=float(env.max()),r=raw["r"],margen_FV=margin0),
                nucleo=nuclear,formas_medias=forms,pruebas_conjuntas=joint,primera=take,margen_025=robust,
                recortes_FB=cut.tolist())

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
