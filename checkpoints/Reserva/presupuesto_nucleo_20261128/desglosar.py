"""Instrumentación de la cota original: núcleo r<10 y energía de transición."""
from pathlib import Path
import sys,json,gzip
import numpy as np
from scipy.sparse import diags,eye
from scipy.linalg import cholesky_banded

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"realimentacion_conjunta_20261128"))
import conjunto as current

d,cont,work=current.d,current.cont,current.old.work
c,o=d.Comparison,d.o
Model=work.Model
with gzip.open(current.HERE/"resultado.json.gz","rt") as f:
    BASE=json.load(f)
N=round(BASE["ultima"]["t"]/d.h)
sl=d.bands[1]
core=work.gram.core
pad=1+2e-11
DT=d.h
names=["prescrita","realimentacion_interior","realimentacion_transicion","caras","carga",
       "defecto_posicion","defecto_velocidad","defecto_fase"]
en_names=["prescrita","realimentacion","desplazamiento","defecto_posicion","defecto_velocidad"]

def same(a,b):
    np.testing.assert_allclose(a,b,rtol=6e-12,atol=1e-23)

def assert_bound(a,b):
    assert a<=b*(1+6e-12)+1e-23,(a,b)

def shape():
    i,j=core.comm.nonzero()
    support=np.arange(j.min(),j.max()+1)
    assert np.all((support>=sl.start)&(support<sl.stop))
    assert np.all(d.geometry()[0][1,support]==1)
    C=core.comm[np.unique(i)][:,support].tocsr()
    sw=o.sw[support]
    f=4*np.pi*d.loc.face[support[:-1]]
    G=diags([-np.sqrt(f)/sw[:-1],np.sqrt(f)/sw[1:]],[0,1],shape=(len(support)-1,len(support)))
    return C,support,(G.T@G).tocsc()

def face_banks(C,support,T):
    V,S,*_=d.floor_operator()
    floor=.17-1e-10
    eig=np.linalg.eigvalsh((V+S)[support])[:,0]-1e-9
    assert np.all(eig>=floor-1e-9)
    A=(C.T@C).tocsc(); n=len(support); eye0=eye(n)
    out={}
    for label,diag in (("piso",np.full(n,floor)),("celda",eig)):
        bank=[]
        for lam in (0.,.01,.03,.06,.1,.17,.25,.4,.68,1.,2.,4.,8.):
            K=T+diags(diag+lam)
            def fac(g,reserve):
                M=g*g*K-A-reserve*eye0
                arr=np.zeros((3,n))
                for i in range(3):arr[i,:n-i]=M.diagonal(-i)
                return cholesky_banded(arr,lower=True),M
            lo,hi=0.,1.
            for _ in range(44):
                m=(lo+hi)/2
                try:fac(m,0.);hi=m
                except np.linalg.LinAlgError:lo=m
            g=hi*1.00001
            L,M=fac(g,1e-9)
            LL=diags([L[i,:n-i] for i in range(3)],[0,-1,-2],shape=(n,n))
            err=float(abs(M-LL@LL.T).sum(axis=1).max())
            arithmetic=128*np.finfo(float).eps*(1+abs(g*g*K).sum(axis=1).max()+abs(A).sum(axis=1).max())
            margin=1e-9-err-arithmetic
            assert margin>0
            bank.append(dict(lam=lam,gamma=g,margen=margin))
        out[label]=bank
    return out

def ledger(records,kernels):
    x=np.array([r["E1"] for r in records])
    J=np.array([r["salto"] for r in records])
    F=np.array([r["fuerzas"] for r in records])
    rad=np.array([r["prescrita_por_banda"] for r in records])
    same(rad.sum(axis=1),F[:,0])
    history=[]
    for i in range(N):
        jump=np.r_[np.cumprod(J[1:i+1][::-1])[::-1],1.]
        factor=jump*kernels[:i+1,1][::-1]
        parts=F[:i+1]*factor[:,None]
        same(parts.sum(),x[i])
        from_rad=np.sum((rad[:i+1]*factor[:,None]),axis=0)
        same(from_rad.sum(),parts[:,0].sum())
        history.append(dict(t=records[i]["t"],total=parts.sum(axis=0).tolist(),
            ultimas_8=parts[-8:].sum(axis=0).tolist(),ultimas_32=parts[-32:].sum(axis=0).tolist(),
            prescrita_por_banda=from_rad.tolist()))
    return history,parts

def assemble(log, raw, kernels, banks, coef):
    D=np.zeros(len(names))
    Q=np.zeros(2)
    phase=np.zeros(len(names)+3)  # D terms, carga, defecto posición, reinicios de volumen
    phases=[]
    for i,q in enumerate(log):
        same(D.sum(),q["entrada"][0])
        same(Q.sum(),q["entrada"][1])
        same(phase.sum(),q["entrada"][2])
        D+=DT*np.array(q["D_dot"])
        if q["rama_Q"]=="integral":
            Q[0]+=DT*q["dq"]
        else:
            Q=np.array([0.,q["Q"]])
        if q["rama_beta"]=="volumen":
            phase*=0.;phase[-1]=q["beta"]
        else:
            cD,cQ,scale=q["coef_fase"]
            phase[:len(names)]+=DT*cD*D
            phase[len(names)]+=DT*cQ*q["Q"]
            phase[len(names)+1]+=DT*q["pos"]
            phase*=scale
        same(D.sum(),q["D"]);same(Q.sum(),q["Q"]);same(phase.sum(),q["beta"])
        phases.append(dict(t=q["t"],D=D.tolist(),Q=Q.tolist(),beta=phase.tolist()))
    hist,parts=ledger(raw,kernels)
    final=log[-1]
    E1=np.array([r["E1"] for r in raw])
    X1=np.array([q["X1"] for q in log])
    F=np.array([q["caras"] for q in log])
    I=np.array([q["trabajo"][0] for q in log])
    Z=np.array([q["trabajo"][1] for q in log])
    Fpr=np.array([q["F"] for q in log])
    separate=np.array([q["no_lineal"] for q in log])
    assert np.all(F>=0)
    work0=np.minimum(Fpr+separate+F,pad*(Fpr+pad*np.hypot(I,Z+F)))
    same(work0,[q["directo"] for q in log])
    def project(f,phase_on=True):
        wf=np.minimum(Fpr+separate+f,pad*(Fpr+pad*np.hypot(I,Z+f)))
        DD=np.cumsum(DT*(work0-wf))
        bb=0.
        for q,v in zip(log,DD):
            c0,_,p0=q["coef_fase"]
            bb=0. if q["rama_beta"]=="volumen" else p0*(bb+DT*c0*v)
        Dn=final["D"]-DD[-1]
        bn=final["beta"]-bb if phase_on else final["beta"]
        return float(pad*max(coef[0]*Dn+np.hypot(coef[1]*final["Q"],coef[2]*bn)))
    same(project(F),final["punto"])
    def required(dir_,phase_on):
        if project(F-dir_,phase_on)>d.tube:return None
        a,b=0.,1.
        for _ in range(52):
            m=(a+b)/2
            if project(F-m*dir_,phase_on)>d.tube:a=m
            else:b=m
        return b
    sample={}
    for n in (1,8,16,32,64,N):
        dir_=F.copy();dir_[:-n]=0.
        sample[str(n)]=dict(recorte_todo=project(F-dir_),fase_variable=required(dir_,True),
                            fase_fija=required(dir_,False))
    gamma=final["gamma"]
    for q in log[-37:]:same(q["caras"],gamma*q["E1"])
    out={}
    for name,bank in banks.items():
        best=F.copy(); wins={}
        for g in bank:
            projected=g["gamma"]*np.hypot(E1,np.sqrt(g["lam"])*X1)
            here=np.minimum(F,projected)
            g["recorte_rel_min_32"]=float(min(1-here[-32:]/F[-32:]))
            g["recorte_rel_max_32"]=float(max(1-here[-32:]/F[-32:]))
            best=np.minimum(best,here)
        best[:-32]=F[:-32]
        out[name]=dict(cota=project(best),cota_fase_fija=project(best,False),
            suma_reduccion=float(sum(F-best)),cierra=bool(project(best)<=d.tube))
    box=np.minimum(F,[q["cota_caja_caras"] for q in log])
    box[:-32]=F[:-32]
    out["caja"] = dict(cota=project(box),cierra=bool(project(box)<=d.tube),
        suma_reduccion=float(sum(F-box)))
    fb=np.array([r["ultimas_32"][1] for r in hist])
    cand=np.zeros(N);cand[-32:]=np.maximum(F[-32:]-gamma*np.maximum(E1[-32:]-fb[-32:],0),0)
    candidates=dict(solos_recortes_caras=sample,metrica_y_cajas=out,
        fraccion_realimentacion_E1_ultimas_32=required(cand,True))
    return dict(orden_D=names,orden_Q=["integral_dq_desde_ultimo_reinicio","reinicio_energetico"],
        orden_fase=[*names,"integral_Q","defecto_posicion","reinicio_por_volumen"], acumulado=phases,
        orden_E1=en_names,E1_historial=hist,
        E1_retardos=[parts[-8:].sum(axis=0).tolist(),parts[-32:-8].sum(axis=0).tolist(),parts[:-32].sum(axis=0).tolist()],
        contrastes=candidates,coeficientes=banks)

def study(step,march,table):
    a0=c.advance
    r0=Model.refine
    trial0=Model.trial
    records={};log={}
    C,support,T=shape()
    banks=face_banks(C,support,T)
    final_coeff=[]
    Eker=None
    watched_trial={}
    def trial(self,*a,**k):
        q=trial0(self,*a,**k)
        if self.active_work:watched_trial["value"]=q.copy()
        return q
    def advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
        nonlocal Eker
        j=len(self.rows)
        a0(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap,feedback_cap)
        r=self.rows[-1]
        Fj=np.linalg.norm(self.shapes[1]*best)
        radial=np.array([np.sum((self.shapes[1,b]*best[b])**2) for b in d.bands])/max(Fj,np.finfo(float).tiny)
        records[j]=dict(t=row["t"],salto=jump,E1=r["energia"][1],prescrita_por_banda=radial.tolist(),
          fuerzas=[Fj,r["fuerza_resto"][1],r["cota_Sx"][1],np.sqrt(self.op*self.op+op_extra)*row["pos"],row["vel"]])
        Eker=self.E
    def refine(self,old,x,e,J,qcoeff,row,F,beta_in):
        j=round(row["t"]/DT)-1
        incoming=[self.D,self.Q,self.beta]
        r=r0(self,old,x,e,J,qcoeff,row,F,beta_in)
        z=watched_trial["value"]
        wk=r["trabajo_conjunto"]
        I,Z,faces=(wk[k] for k in ("interior","transicion","caras"))
        n=np.hypot(I,Z+faces)
        previous=F+r["no_lineal"]+faces
        now=float(pad*(np.longdouble(F)+np.longdouble(wk["conjunto"])))
        direct=min(previous,now)
        if now<=previous:
            g=(wk["conjunto"]/n)*pad if n else 0.
            direct_parts=[pad*F,g*I*I/n if n else 0.,g*Z*(Z+faces)/n if n else 0.,g*faces*(Z+faces)/n if n else 0.]
        else:
            nn=r["no_lineal"]
            same(nn,np.hypot(I,Z))
            direct_parts=[F,I*I/nn if nn else 0.,Z*Z/nn if nn else 0.,faces]
        same(direct,sum(direct_parts))
        Ddot=[*direct_parts,o.kc*r["dq"],d.p.op*row["pos"],row["vel"],o.eps*(self.uw@x)]
        same(r["D"],self.D+DT*sum(Ddot))
        q1=self.Q+DT*r["dq"];q2=self.uw@(e+2*o.om*x)
        same(r["Q"],min(q1,q2))
        b_volume=self.uw@x
        cOld=2*o.om/np.sqrt(o.gap)
        cNew=self.phase_dual
        b_old=beta_in+DT*(cOld*r["D"]+abs(o.gamma)*r["Q"]+row["pos"])
        b_new=(beta_in+DT*(cNew*r["D"]+(abs(o.gamma)+1e-12)*r["Q"]+row["pos"]))*(1+1e-12)
        same(z["beta"],min(b_volume,b_old))
        same(r["beta"],min(b_volume,b_old,b_new))
        choice=int(np.argmin([b_volume,b_old,b_new]))
        coef=[(0.,0.,1.),(cOld,abs(o.gamma),1.),(cNew,abs(o.gamma)+1e-12,1+1e-12)][choice]
        pointD=self.coef*r["D"]; pointQ=self.kap*r["Q"];pointB=self.phase*r["beta"]
        envelope=pad*(pointD+np.hypot(pointQ,pointB))
        active="cuadratura" if envelope.max()<=z["punto"] else "lineal"
        if active=="cuadratura":ii=envelope.argmax()
        else:ii=np.argmax(pointD+pointQ+self.phase*z["beta"])
        same(r["punto"],min(envelope.max(),z["punto"]))
        F0=[self.s*e[1],self.c*x[1]]
        candidate=min(sum(F0),self.gamma*e[1]) if self.active_face else sum(F0)
        same(candidate,faces)
        # Independent triangle candidate from the same box already used
        # for the physical forces, applying the exact absolute matrix.
        box=np.repeat(self.radius,np.diff(d.indices))[:,None]*np.ones((1,3))
        unit=np.array([np.sqrt(2),np.sqrt(2),1.])
        box=self.transition_box(box,r["D"]*pad,r["Q"]*pad,r["beta"]*pad)
        local=box[support]*o.sw[support,None]*unit
        cap=float(pad*np.linalg.norm(abs(C)@local))
        if j==N-1:final_coeff[:]=[self.coef.copy(),self.kap.copy(),self.phase.copy()]
        log[j]=dict(t=row["t"],entrada=incoming,D=r["D"],Q=r["Q"],beta=r["beta"],
            X1=x[1],E1=e[1],F=F,dq=r["dq"],D_dot=Ddot,directo=direct,no_lineal=r["no_lineal"],
            trabajo=[I,Z],caras=faces,gamma=self.gamma,cara_x_e=sum(F0),cota_caja_caras=cap,
            rama_cara="E" if self.active_face and self.gamma*e[1]<=sum(F0) else "triangular",
            rama_D="conjunto" if now<=previous else "triangular",rama_Q="integral" if q1<=q2 else "energia",
            rama_beta=["volumen","integral_anterior","dual"][choice],coef_fase=coef,pos=row["pos"],
            r_max=d.g.r[ii],punto=r["punto"],rama_punto=active,punto_term=[pointD[ii],pointQ[ii],
                pointB[ii] if active=="cuadratura" else self.phase[ii]*z["beta"]])
        return r
    c.advance=advance;Model.refine=refine;Model.trial=trial
    try:
        run,actual=current.run(step,march,table,variant=1)
    finally:
        c.advance=a0;Model.refine=r0;Model.trial=trial0
    assert run["filas"][current.FIRST:]==BASE["marcha"] and actual==BASE["presupuestos"]
    assert run["prefijo"]==BASE["prefijo"] and len(run["filas"])==N
    assert log[N-1]["rama_punto"]=="cuadratura"
    assert all(log[i]["t"]==records[i]["t"]==run["filas"][i]["t"] for i in range(N))
    seq=[log[i] for i in range(N)]
    result=assemble(seq,[records[i] for i in range(N)],Eker,banks,final_coeff)
    print("reconciliado",run["prefijo"],result["contrastes"],flush=True)
    return dict(prefijo=run["prefijo"],t=BASE["ultima"]["t"],n_filas=N,
        ultima=seq[-1],radios=run["filas"][-1]["radios"],core=seq,**result)

if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
