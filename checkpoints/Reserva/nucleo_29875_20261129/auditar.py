"""Read-only replay of the causal march and fixed-history nuclear budget."""
from pathlib import Path
import sys, json, importlib.util
import numpy as np

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/"masas_dos_bandas_causal_20261129"
spec=importlib.util.spec_from_file_location("masa_publicada",SOURCE/"marchar_masas.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
a=m.variant.audit
d,o,h=a.d,a.o,a.DT
P=a.pad


def study(step,march,table):
    lp=m.lp
    _,_,baseline=lp.archive_state()
    control=lp.scan.packet(m.BOOK)["causal"]
    archived=lp.scan.packet(SOURCE)["causal"]
    Model=a.Model
    r0,t0,cert=Model.refine,Model.trial,m.regional.certified
    local,rows,trials={}, {}, {}
    last={}
    candidates=[]
    def capture_local(j, fs, fb, sh, mem, weights):
        local[j]=(np.array([fs,fb,sh,mem["pos"],mem["vel"]]), np.array(weights), mem["local_en"])
    def capture_candidate(j, rad, entry, val):
        if j==238:
            candidates.append(dict(radios=np.asarray(rad).tolist(),entrada=np.asarray(entry).tolist(),
                                   puntos=np.asarray(val).tolist(),local=local[238][2],
                                   D=rows[238]["D"],Q=rows[238]["Q"],beta=rows[238]["beta"]))
    # Install only read-only recorders in a private in-memory copy. Leave
    # the archived motor on disk intact and require exact rows and details.
    observed=dict(vars(m.variant), capture_local=capture_local,capture_candidate=capture_candidate)
    src=m.MOTOR.read_text()
    anchors=[
        ('    def advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):',
         '        capture_local(j, fs, fb, sh, mem, weights)\n\n'),
        ('            return val\n        def observer(state,best,rem,jump,op,row,cr,ok):',
         '            capture_candidate(j, rad, entry, val)\n')]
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
        res,states,info,_=observed["run"](step,march,table,baseline,control,"causal",extension=m.Extended())
    finally:
        m.regional.certified=cert
        Model.refine,Model.trial=r0,t0
    for series,key in [(states,"filas"),(info,"detalles")]:
        assert json.loads(json.dumps(list(series.values()),allow_nan=False))==archived[key]
    assert len(states)==len(rows)==len(local)==239 and res["prefijo"]==29.75
    end=rows[238]
    assert end["cuadratura"] and end["punto"]==states[238]["punto"][0]
    assert all(max(v,e)<=c for v,e,c in zip(states[238]["punto"][1:],states[238]["entrada"][1:],states[238]["radios"][1:]))
    frec=np.array([local[j][0] for j in rows])
    L=[]
    accD=np.zeros(8);accQ=np.zeros(11);accB=np.zeros(11)
    for j,r in rows.items():
        a.same([accD.sum(),accQ.sum(),accB.sum()],r["entrada"])
        a.same(frec[j].sum(),info[j]["fuente_local"])
        pieces=local[j][1][:,None]*frec[:j+1]
        a.same(pieces.sum(),local[j][2])
        if j>=m.variant.ON:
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
    for n in (1,8,16,32,64,96,239):
        cut=len(f)-n
        delta=f.copy();delta[:cut]=0.
        rf=lambda ratio:compare(f-ratio*delta)
        saved=np.array([local[j][1][cut:]@frec[cut:j+1,2] if j>=cut else 0. for j in range(len(f))])
        local_e=np.array([local[j][2] for j in range(len(f))])
        oldface=np.array([info[j]["caras"][0] if j>=m.variant.ON else f[j] for j in range(len(f))])
        def rs(ratio):
            y=f.copy()
            y[m.variant.ON:]=np.minimum(oldface,(local_e-ratio*saved)*end["gamma"]*m.variant.face.P)[m.variant.ON:]
            return compare(y)
        a.same(rs(0.),end["punto"])
        screen[n]=dict(caras_eliminadas=rf(1.),fraccion_caras=needed(rf),Sx_eliminado=rs(1.),
                       fraccion_Sx=needed(rs))
    # Upper effect of deleting both charge channels sourced in the third band
    # in the last slab alone; holds recorded inputs/other work fixed.
    b2=end["dq"][2]+last["phaseb"][2]*states[238]["X"][2]+last["commb"][2]*states[238]["X"][2]
    D=end["D"]-h*o.kc*b2
    Q=min(end["Q_volumen"],end["entrada"][1]+h*(sum(end["dq"])-b2))
    b,g,p=end["beta_coef"]
    B=end["beta"] if not end["beta_rama"] else p*(end["entrada"][2]+h*(b*D+g*Q+end["pos"]))
    contrast=float(P*max(cf*D+np.hypot(ck*Q,cb*B)))
    assert candidates and all(c["entrada"]==states[238]["entrada"] for c in candidates)
    active=np.array(states[238]["radios"])
    isolated=[c for c in candidates if c["radios"][2]==1e-7 and
              np.array_equal(np.delete(c["radios"],2),np.delete(active,2))]
    if isolated:
        assert isolated[-1]["puntos"][2]>1e-7
    earlier={}
    for first in (0,64,128,163,180,190,195,198,m.variant.ON):
        y=f.copy()
        for j in range(first,m.variant.ON):
            y[j]=min(y[j],rows[j]["gamma"]*local[j][2]*m.variant.face.P)
        earlier[first]=dict(primer_s=(first+1)*h,cota=compare(y),
                            filas_con_recorte=int(np.sum(y<f)),suma_recorte=float(np.sum(f-y)))
    print("activacion anticipada",earlier,flush=True)
    print("candidatos fila final",candidates,flush=True)
    print("verificadas",len(rows),"punto",end["punto"],"r",end["rmax"],"ventanas",screen,flush=True)
    return dict(prefijo=res["prefijo"],filas_verificadas=len(rows),rechazo=states[238],
                orden_D=a.names,orden_local=a.en_names,ultima=end,detalle_final=L[-1],
                radio_40_60_carga_unicamente=dict(dq_eliminado=float(b2),punto=contrast),
                radio_40_60_mismos_radios=isolated,selector=candidates,activacion_anticipada=earlier,
                ventanas=screen,serie=list(rows.values()),historia=L)

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
