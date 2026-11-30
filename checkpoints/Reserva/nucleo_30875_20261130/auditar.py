"""Read-only ledger and frozen sensitivity at the first nuclear rejection."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent/"energia_vecina_r60_20261130"
spec=spec_from_file_location("E2E3_publicado",PARENT/"marchar.py")
driver=module_from_spec(spec);spec.loader.exec_module(driver)
m=driver.driver.m
a=m.variant.audit
d,o,h=a.d,a.o,a.DT
P=a.pad
FACE_ON=100
END=246
SHA="c9ec7168cfb548b10abb8695dac45b8c70592f255ad480c600f574c35d7cae87"


def study(step,march,table):
    data=gzip.decompress(b"".join(p.read_bytes() for p in sorted(PARENT.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(data).hexdigest()==SHA
    archived=json.loads(data)["causal"]
    Model=a.Model
    r0,t0=Model.refine,Model.trial
    local,rows,trials,last={},{},{},{}
    def trace(z):
        j=z["j"];mem=z["mem"]
        local[j]=(np.array([z["fs"],z["fb"],z["sh"],mem["pos"],mem["vel"]]),
                  np.array(z["weights"]),mem["local_en"])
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
                     punto=r["punto"],cuadratura=bool(quad.max()<=lin),rmax=d.g.r[quad.argmax()],lineal=float(lin),
                     Q_sin_minimo=float(integral),beta_candidatas=bs,
                     componentes_punto=[float(P*self.coef[quad.argmax()]*r["D"]),
                                         float(P*self.kap[quad.argmax()]*r["Q"]),
                                         float(P*self.phase[quad.argmax()]*r["beta"])])
        last.update(coef=np.array([self.coef,self.kap,self.phase]),volb=self.uw.copy(),
                    phaseb=self.pw.copy(),commb=self.cw.copy(),qcoeff=np.asarray(qcoeff).copy())
        return r
    src=(PARENT/"marchar.py").read_text()
    needle='    assert src.count(k)==1 and src.count("conjoin=conjoin,record_e8=record)")==1'
    assert src.count(needle)==1
    tail=r"""    inject+='''
    trigger='        mem["e8"]=spectral'
    assert changed.count(trigger)==1
    changed=changed.replace(trigger,'        trace_core(locals())\\n'+trigger)
'''
"""
    src=src.replace(needle,tail+needle)
    needle='"conjoin=conjoin,record_e8=record,convert_mid=convert_mid)"'
    assert src.count(needle)==1
    src=src.replace(needle,needle.replace('mid)"','mid,trace_core=trace_core)"'))
    k='__name__="e8_E2",convert_mid=add)'
    assert src.count(k)==1
    src=src.replace(k,k[:-1]+',trace_core=trace_core)')
    scope=dict(vars(driver),__name__="auditoria_nuclear",trace_core=trace)
    exec(compile(src,str(PARENT/"marchar.py"),"exec"),scope)
    Model.refine,Model.trial=refine,trial
    try:run=scope["study"](step,march,table)
    finally:Model.refine,Model.trial=r0,t0
    assert (json.dumps(run,separators=(",",":"),allow_nan=False)+"\n").encode()==data
    assert archived["prefijo"]==30.75 and archived["rechazo"]["bandas"]==[0]
    assert list(rows)==list(local)==list(range(END+1))
    info=archived["detalles"]; final=archived["filas"][END]
    end=rows[END]
    assert end["cuadratura"] and end["punto"]==final["punto"][0]
    accD=np.zeros(8);accQ=np.zeros(11);accB=np.zeros(11)
    frec=np.array([local[j][0] for j in rows])
    ledger=[]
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
        ledger.append(dict(energia_local=pieces.sum(axis=0).tolist(),emision=frec[j].tolist(),
                           D=accD.tolist(),Q=accQ.tolist(),beta=accB.tolist()))
    F,I,Z,f,sep,orig=(np.array([r[k] for r in rows.values()]) for k in ("F","I","Z","caras","separado","directo"))
    cf,ck,cb=last["coef"]
    def screen(D,Q,B):
        return float(P*max(cf*D+np.hypot(ck*Q,cb*B)))
    def compare(y):
        work=np.minimum(F+sep+y,P*(F+P*np.hypot(I,Z+y)))
        saved=np.cumsum(h*(orig-work))
        beta=0.
        for r,dt in zip(rows.values(),saved):
            b,_,p=r["beta_coef"]
            beta=0. if r["beta_rama"]==0 else p*(beta+h*b*dt)
        return screen(end["D"]-saved[-1],end["Q"],end["beta"]-beta)
    a.same(compare(f),end["punto"])
    target=final["radios"][0]
    assert target==d.tube and final["entrada"][0]<target
    def needed(fn):
        if fn(1.)>target:return None
        low,high=0.,1.
        for _ in range(53):
            mid=(low+high)/2
            if fn(mid)>target:low=mid
            else:high=mid
        return high
    x=np.array([end[k] for k in ("D","Q","beta")])
    targets=[]
    for k,v in enumerate(x):
        delta=np.eye(3)[k]*v
        fn=lambda ratio:screen(*(x-ratio*delta))
        z=needed(fn)
        targets.append(dict(fraccion=z,recorte=z*v if z is not None else None,cota_anulando=fn(1.)))
    windows={}
    local_e=np.array([local[j][2] for j in rows])
    oldface=np.array([info[j]["caras"][0] if j>=FACE_ON else f[j] for j in rows])
    for n in (1,8,16,32,64,96,END+1):
        cut=END+1-n
        delta=f.copy();delta[:cut]=0.
        rf=lambda ratio:compare(f-ratio*delta)
        panel=dict(caras_eliminadas=rf(1.),fraccion_caras=needed(rf))
        for label,k in (("Sx",2),("resto",1),("fuerza",0)):
            saved=np.array([local[j][1][cut:]@frec[cut:j+1,k] if j>=cut else 0. for j in rows])
            def source(ratio):
                y=f.copy()
                y[FACE_ON:]=np.minimum(oldface,(local_e-ratio*saved)*end["gamma"]*m.variant.face.P)[FACE_ON:]
                return compare(y)
            a.same(source(0.),end["punto"])
            panel[label]=dict(eliminada=source(1.),fraccion=needed(source))
        windows[n]=panel
    earlier={}
    for first in (0,32,64,80,FACE_ON):
        y=f.copy()
        for j in range(first,FACE_ON):
            y[j]=min(y[j],rows[j]["gamma"]*local[j][2]*m.variant.face.P)
        earlier[first]=dict(cota=compare(y),filas_con_recorte=int(np.sum(y<f)))
    assert earlier[FACE_ON]["cota"]==compare(f)
    print("ultima",end,"ledger final",ledger[-1],"recortes",targets,"ventanas",windows,"activacion",earlier,flush=True)
    return dict(prefijo=archived["prefijo"],filas_verificadas=len(rows),rechazo=final,
                control_sha256=SHA,orden_D=a.names,orden_local=a.en_names,ultima=end,
                detalle_final=ledger[-1],recortes_D_Q_beta=targets,ventanas=windows,
                activacion_anticipada=earlier,serie=list(rows.values()),historia=ledger)


if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
