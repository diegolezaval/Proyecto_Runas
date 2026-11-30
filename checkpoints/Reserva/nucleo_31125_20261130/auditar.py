"""Observational replay and fixed-history sensitivity of the first new core rejection."""
from pathlib import Path
from importlib.util import module_from_spec,spec_from_file_location
import gzip,hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"exterior_31_causal_20261130"
SHA="3224c8b1e73ddf2a1ca8f7a1728535c429165a166080c17c907d10204c00e120"
spec=spec_from_file_location("exterior31_publicado",BASE/"marchar.py")
driver=module_from_spec(spec);spec.loader.exec_module(driver)
m=driver.m
a=m.variant.audit
d,o,h=a.d,a.o,a.DT
P=a.pad
J=248

def study(step,march,table):
    data=gzip.decompress(b"".join(p.read_bytes() for p in sorted(BASE.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(data).hexdigest()==SHA
    pack=json.loads(data)
    c=pack["causal"]; transport=pack["transporte025"]; TF=transport["filas"]
    assert c["prefijo"]==31 and c["rechazo"]["j"]==J and c["rechazo"]["bandas"]==[0]
    rows={};last={};trial_result={}
    cls=a.Model
    t0,r0=cls.trial,cls.refine
    def trial(self,*args,**kwargs):
        z=t0(self,*args,**kwargs)
        if self.active_work:trial_result["actual"]=dict(z)
        return z
    def refine(self,old,x,e,K,qcoeff,row,F,beta_in):
        j=round(row["t"]/h)-1
        z=r0(self,old,x,e,K,qcoeff,row,F,beta_in)
        w=z["trabajo_conjunto"]
        I,Z,f=(w[k] for k in ("interior","transicion","caras"))
        sep=z["no_lineal"]
        work=min(F+sep+f,float(P*(np.longdouble(F)+w["conjunto"])))
        common=o.kc*z["dq"]+d.p.op*row["pos"]+row["vel"]+o.eps*(self.uw@x)
        a.same(z["D"],self.D+h*(work+common))
        cap=self.uw@x
        b0=2*o.om/np.sqrt(o.gap);g0=abs(o.gamma)
        b1=self.phase_dual;g1=g0+1e-12
        a.same(z["beta"],min(cap,beta_in+h*(b0*z["D"]+g0*z["Q"]+row["pos"]),
                             (beta_in+h*(b1*z["D"]+g1*z["Q"]+row["pos"]))*(1+1e-12)))
        quad=float(max(self.coef*z["D"]+np.hypot(self.kap*z["Q"],self.phase*z["beta"]))*P)
        line=float(trial_result["actual"]["punto"])
        a.same(z["punto"],min(quad,line))
        k=int(np.argmax(self.coef*z["D"]+np.hypot(self.kap*z["Q"],self.phase*z["beta"])))
        rows[j]=dict(entrada=[self.D,self.Q,beta_in],D=z["D"],Q=z["Q"],beta=z["beta"],beta_cap=cap,
            fase=[b0,g0,b1,g1],F=F,I=I,Z=Z,caras=f,NL=sep,trabajo=work,comun=common,pos=row["pos"],
            punto=z["punto"],lineal=line,cuadratura=quad,r=float(d.g.r[k]))
        last["coef"]=np.stack((self.coef,self.kap,self.phase))
    # Return the original model's result unchanged; the observer above only records.
        return z
    cls.trial,cls.refine=trial,refine
    try:result=driver.study(step,march,table)
    finally:cls.trial,cls.refine=t0,r0
    assert (json.dumps(result,separators=(",",":"),allow_nan=False)+"\n").encode()==data
    assert list(rows)==list(range(J+1))
    R=list(rows.values())
    F,I,Z,faces,sep,orig=(np.array([r[k] for r in R]) for k in ("F","I","Z","caras","NL","trabajo"))
    target=c["rechazo"]["fila"]["radios"][0]
    current=c["rechazo"]["fila"]
    assert R[-1]["punto"]==current["punto"][0] and R[-1]["cuadratura"]<=R[-1]["lineal"]
    cf,ck,cb=last["coef"]
    def screen(D,Q,b):
        return float(max(cf*D+np.hypot(ck*Q,cb*b))*P)
    # Recompute only the face-dependent work and beta with archived force, Q,
    # point coefficients and competing certificates held fixed.
    def evaluate(f):
        small=np.asarray(f,np.longdouble)
        work=np.minimum(F+sep+f,np.asarray(P*(F+np.asarray(P*np.hypot(I.astype(np.longdouble),Z+small),float)),float))
        delta=np.cumsum(h*(orig-work))
        beta=0.
        for r,v in zip(R,delta):
            b0,g0,b1,g1=r["fase"]
            prev=r["entrada"][2]-beta
            D=r["D"]-v
            beta=r["beta"]-min(r["beta_cap"],prev+h*(b0*D+g0*r["Q"]+r["pos"]),
                            (prev+h*(b1*D+g1*r["Q"]+r["pos"]))*(1+1e-12))
        end=R[-1]
        return min(end["lineal"],screen(end["D"]-delta[-1],end["Q"],end["beta"]-beta))
    a.same(evaluate(faces),current["punto"][0])
    face=driver.native.face; Pface=face.P
    K=np.zeros((J+1,J+1))
    kernel=d.causal.gains(transport["tasa"],np.arange(J+1))[1]*Pface
    jumps=np.array([v["salto"] for v in TF])
    terms=np.array([v["fuentes"] for v in TF])
    E=np.array([v["energia"] for v in TF])
    for j in range(J+1):
        K[j,:j+1]=kernel[:j+1][::-1]*np.r_[np.cumprod(jumps[j:0:-1])[::-1],1.]
        np.testing.assert_allclose(K[j,:j+1]@np.array([v["emision"] for v in TF[:j+1]]),E[j],rtol=7e-13,atol=1e-25)
        detail=c["detalles"][j]
        if detail["caras"] is not None:a.same(faces[j],detail["caras"][1])
        if j>=transport["proyeccion"] and j>=pack["activacion"]["caras"]:
            a.same(faces[j],TF[j]["cara_aplicada"])
    base_gamma=c["rechazo"]["detalle"]["caras"][2]
    assert all(r["caras"] is None or r["caras"][2]==base_gamma for r in c["detalles"])
    cap=np.array([r["caras"][1] if r["caras"] is not None else faces[k] for k,r in enumerate(c["detalles"])])
    on=pack["activacion"]["caras"]
    eligible=np.array([r["caras"] is not None for r in c["detalles"]])
    cand=np.flatnonzero(eligible[:on]&(np.minimum(cap,E*base_gamma*Pface)[:on]<faces[:on]))
    np.testing.assert_array_equal(cand,np.arange(206,215))
    def face_after(delta,start=on):
        y=faces.copy()
        y[start:]=np.minimum(cap[start:],(E[start:]-delta[start:])*base_gamma*Pface)
        return y
    zero=0.*E
    a.same(evaluate(face_after(zero)),evaluate(faces))
    def needed(func):
        all_=func(1.)
        if all_>target:return dict(cota_suprimiendo=float(all_),fraccion_minima=None)
        lo,hi=0.,1.
        for _ in range(53):
            v=(lo+hi)/2
            if func(v)>target:lo=v
            else:hi=v
        return dict(cota_suprimiendo=float(all_),fraccion_minima=hi)
    windows={}
    for n in (1,2,3,4,8,16,32,64,96):
        cut=J+1-n
        sources=K[:,cut:]@terms[cut:]
        tests={"resto":sources[:,1],"Sx":sources[:,2],"resto_y_Sx":sources[:,1]+sources[:,2],"todas":sources.sum(axis=1)}
        windows[n]={k:needed(lambda u:evaluate(face_after(u*v))) for k,v in tests.items()}
        windows[n]["caras_directas"]=needed(lambda u:evaluate(np.r_[faces[:cut],(1-u)*faces[cut:]]))
        windows[n]["energia_final_por_fuente"]=sources[-1].tolist()
    earlier=evaluate(face_after(zero,int(cand[0])))
    bounds=np.maximum(current["entrada"],current["punto"])
    margins=(np.asarray(current["radios"])-bounds).tolist()
    assert margins[0]<0 and min(margins[1:])>0
    summary=dict(celda=R[-1]["r"],cuadratura=R[-1]["cuadratura"],lineal=R[-1]["lineal"],margenes=margins,
        adelanto=dict(filas=cand.tolist(),cota=earlier),energia_caras_final=float(E[J]),
        reparto_energia=((K[-1]@terms)/E[J]).tolist(),D=R[-1]["D"],Q=R[-1]["Q"],beta=R[-1]["beta"])
    print("auditoria",summary,"ventanas", {i:windows[i] for i in (2,8,32)},flush=True)
    return dict(marcha_SHA256=SHA,prefijo=c["prefijo"],filas_verificadas=len(R),fila=current,
                resumen=summary,ventanas=windows,coeficientes_lectura=last["coef"].tolist(),filas=R)

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
