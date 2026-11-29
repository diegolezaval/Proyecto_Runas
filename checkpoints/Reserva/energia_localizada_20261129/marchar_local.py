"""Usa la sexta energía desde el primer rechazo, sin cambiar las cinco anteriores."""
import json
import numpy as np
import cribar_local as q

d,ext,cont=q.d,q.ext,q.cont
def study(step,march,table):
    fixed=json.loads((q.HERE/"resultado.json").read_text())
    archive=json.loads(q.packet("marcha"))["marcha"]["ensayo"]["resultado"]
    start=round(archive["ultima"]["t"]/d.h)-1
    chosen=min(fixed["candidatos"],key=lambda r:r["cota"])
    assert chosen["cota"]<=d.tube
    weights,_,models=q.geometry()
    _,_,w,f,rate=next(a for a in models if a[:2]==(chosen["tope"],chosen["decaimiento"]))
    W=weights**2
    ratio=np.max(f/weights[4])*q.pad
    _,S,ev,_=d.floor_operator()
    assert not np.any(S[d.bands[2].start:])
    ratioS=np.max((f/weights[4])[ev.max(axis=1)>0])*q.pad
    masks=np.asarray([max(f[b]) for b in d.bands])
    a,b=chosen["coef_6"],chosen["coef_vecina"]
    coeff,margin=q.conversion(W[4]+b*W[3]+a*w,1.,a)
    _,kernel=d.causal.gains(rate,np.arange(320))
    record={}
    accepted=[]
    work={}
    adv0,joint0,solve0=d.Comparison.advance,ext.joint,cont.solve
    def joint(w0,pair,x):
        work["pair"]=pair
        return joint0(w0,pair,x)
    def advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
        work.pop("pair",None)
        adv0(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=shift_cap,feedback_cap=feedback_cap)
        work.update(j=len(self.rows)-1,rem=remainder,pos=np.sqrt(self.op**2+op_extra)*row["pos"],
                    vel=row["vel"],jump=jump,best=best)
    def solve(*args,**kw):
        pt0=kw["point_refiner"]
        obs0=kw["budget_observer"]
        def point(j,rad,entry,cur,state,pt):
            assert work["j"]==j and len(accepted)==j
            result=pt0(j,rad,entry,cur,state,pt)
            x=np.asarray(cur["volumen"])
            Fb=min(cur["fuerza_resto"][4]*ratio,np.linalg.norm(masks*work["rem"]*x)*q.pad)
            if "pair" in work:
                g,L=work["pair"]
                u=np.divide(L*L,g*g,out=np.zeros_like(g),where=g>0)
                bound,_=ext.dual(W,x*x,w*g*g,u,4)
                Fb=min(Fb,bound)
            F=np.linalg.norm(f*work["best"])*q.pad
            Sx=cur["cota_Sx"][4]*ratioS
            work["this"]=(F+Fb+Sx+work["pos"]+work["vel"],work["jump"])
            entries=np.array([*accepted,work["this"]])
            jumps=np.r_[np.cumprod(entries[:0:-1,1])[::-1],1.]*q.pad
            E6=float((kernel[:j+1][::-1]*jumps)@entries[:,0])
            E=np.asarray(cur["energia"],np.longdouble)
            norm=float(np.sqrt(E[4]**2+b*E[3]**2+a*np.longdouble(E6)**2))*q.pad
            row_bound=coeff*norm
            if j>=start:
                old=q.q.boxes.env(bank,4,x,E)
                envelope=np.minimum(row_bound,old)
                result[4]=min(result[4],max(envelope))
                record[j]=dict(E6=E6,punto=float(result[4]),r=float(d.g.r[q.sl][envelope.argmax()]),radio=float(rad[4]))
                if j==start and np.array_equal(rad,archive["ultima"]["radios"]):
                    np.testing.assert_allclose(E6,chosen["E6"],rtol=6e-12)
            return result
        def obs(state,best,rem,jump,op,row,cr,ok):
            obs0(state,best,rem,jump,op,row,cr,ok)
            if ok:accepted.append(work["this"])
        kw.update(point_refiner=point,budget_observer=obs)
        return solve0(*args,**kw)
    bank=q.q.boxes.banks()
    out_file=q.PRIOR/"resultado.json"
    ready=out_file.exists()
    if not ready:out_file.write_bytes(q.packet("resultado"))
    d.Comparison.advance,ext.joint,cont.solve=advance,joint,solve
    try:
        out=q.blocks.study(step,march,table)
    finally:
        d.Comparison.advance,ext.joint,cont.solve=adv0,joint0,solve0
        if not ready:out_file.unlink()
    resumed=out["marcha"]["ensayo"]["resultado"]
    assert resumed["filas"][:len(archive["filas"])-1]==archive["filas"][:-1]
    assert record and len(accepted)==round(resumed["prefijo"]/d.h)
    return dict(actual=out,forma=chosen,activacion=(start+1)*d.h,margen_LDL=margin,muestras=record)

if __name__=="__main__":
    cont.main(study,q.HERE/"marcha.json")
