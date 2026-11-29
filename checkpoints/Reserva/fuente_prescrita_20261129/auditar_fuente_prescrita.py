"""Reconcile archived energy/displacement and test how much the forcing matters."""
from pathlib import Path
import gzip,json,sys
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"resto_segunda_caja_20261129"))
import combinar_cajas as mod
p,d,cont=mod.p,mod.d,mod.cont
with gzip.open(mod.s.HERE/"causal.json.gz","rt") as s: BASE=json.load(s)
N=BASE["presupuestos"][-1]["j"]+1
BANDS=[3,4]
RTOL=6e-12

def study(step,march,table):
    solve0=cont.solve
    logs=[]
    saved={}
    def solve(*args,**kw):
        advance0=d.Comparison.advance
        orig=kw["iterative_feedback_refiner"]
        obs0,point0=kw["budget_observer"],kw["point_refiner"]
        terms=[]; allrow={}
        def refiner(j,rho,mask,x):
            z=orig(j,rho,mask,x)
            terms.append((x.copy(),z.copy()))
            return z
        def adv(self,best,J,row,adj,linear,rem,jump,op_extra,shift_cap=None,feedback_cap=None):
            j=len(self.rows)
            terms.clear()
            advance0(self,best,J,row,adj,linear,rem,jump,op_extra,shift_cap=shift_cap,feedback_cap=feedback_cap)
            assert len(terms)==4
            r=self.rows[-1]
            squared=np.array([np.sum((self.shapes[:,b]*best[b])**2,axis=1) for b in d.bands]).T
            F=np.linalg.norm(self.shapes*best,axis=1)
            allrow[j]=(F,np.asarray(r["fuerza_resto"]),np.asarray(r["cota_Sx"]),
                        np.sqrt(self.op**2+op_extra)*row["pos"],row["vel"],jump,
                        squared/np.maximum(F[:,None],np.finfo(float).tiny))
            if j==N-1:
                x,local=terms[-2]
                mask=np.linalg.norm(self.mask*(rem*x),axis=1)
                old=np.full(5,np.inf) if feedback_cap is None else feedback_cap
                fb=np.minimum.reduce([max(rem)*x,mask,old,local])
                sf=np.linalg.norm(self.shift*x,axis=1)
                if shift_cap is not None: sf=np.minimum(sf,shift_cap)
                self.penultimate=(fb,sf)
        def point(j,radius,entry,current,state,pt):
            val=point0(j,radius,entry,current,state,pt)
            if j==N-1:
                saved.update(entrada=entry.tolist(),radios=radius.tolist())
            return val
        def observe(state,best,rem,jump,op,row,cr,ok):
            obs0(state,best,rem,jump,op,row,cr,ok)
            j=len(state.rows)-1
            assert len(logs)==j
            logs.append(allrow.pop(j))
            if j==N-1:
                assert not ok
                saved.update(last=state.penultimate,K=state.K[:N][::-1],E=state.E[:N][::-1],floor=state.floor)
        kw.update(budget_observer=observe,point_refiner=point,iterative_feedback_refiner=refiner)
        d.Comparison.advance=adv
        try:return solve0(*args,**kw)
        finally:d.Comparison.advance=advance0
    cont.solve=solve
    try:run=mod.study(step,march,table,False)
    finally:cont.solve=solve0
    assert run==BASE
    assert saved["entrada"]==BASE["filas"][-2]["punto"]
    assert saved["radios"]==BASE["ultima"]["radios"]
    F,fb,sx,pos,vel,jump,parts=[np.array(col) for col in zip(*logs)]
    f=np.r_[np.cumprod(jump[:0:-1])[::-1],1.]
    Eker=saved["E"]*f[:,None]; Xker=saved["K"]*f[:,None]
    src=np.stack([F,fb,sx,np.broadcast_to(pos[:,None],F.shape),np.broadcast_to(vel[:,None],F.shape)],axis=2)
    E=src*Eker[:,:,None]; X=src*Xker[:,:,None]; X[:,:,3:]=E[:,:,3:]/np.sqrt(saved["floor"])
    X[-1,:,1]=Xker[-1]*saved["last"][0];X[-1,:,2]=Xker[-1]*saved["last"][1]
    xt=np.array(BASE["presupuestos"][-1]["X"]); et=np.array(BASE["presupuestos"][-1]["E"])
    np.testing.assert_allclose(X.sum(axis=(0,2)),xt,rtol=RTOL,atol=1e-25)
    np.testing.assert_allclose(E.sum(axis=(0,2)),et,rtol=RTOL,atol=1e-25)
    np.testing.assert_allclose(parts.sum(axis=2),F,rtol=RTOL,atol=1e-25)
    bank=p.banks()
    def env(x,e):return [float(max(p.env(bank,b,x,e))) for b in BANDS]
    base=env(xt,et)
    assert base[1]==BASE["ultima"]["punto"][4]
    def contrast(dx,de):
        final=env(xt-dx,et-de)
        lo=hi=None
        if final[-1]<=d.tube:
            lo,hi=0.,1.
            for _ in range(53):
                mid=(lo+hi)/2
                if env(xt-mid*dx,et-mid*de)[-1]>d.tube:lo=mid
                else:hi=mid
        return dict(al_retirar=final,fraccion_uniforme_necesaria=hi,deltaX=dx[BANDS].tolist(),deltaE=de[BANDS].tolist())
    masks={"exterior":np.array([0,0,0,0,1]),"ambas":np.array([0,0,0,1,1])}
    windows={"antes_s20_5":slice(None,163),"antes_32":slice(None,-32),"ultimas_32":slice(-32,None),"todas":slice(None)}
    conditions={}
    for name,i in [("prescrita",0),("resto",1)]:
        for key,span in windows.items():
            for space,m in masks.items():
                conditions[f"{name}_{key}_{space}"]=contrast(X[span,:,i].sum(axis=0)*m,E[span,:,i].sum(axis=0)*m)
    for k,i in [("r60_160",3),("r160",4)]:
        z=np.eye(5)[4]
        conditions["sustituir_norma_prescrita_r"+k]=contrast((parts[:,:,i]*Xker).sum(axis=0)*z,(parts[:,:,i]*Eker).sum(axis=0)*z)
    parts_time={str(k):dict(E=E[(slice(i-8,i)),:,0].sum(axis=0)[BANDS].tolist(),X=X[(slice(i-8,i)),:,0].sum(axis=0)[BANDS].tolist())
        for i,k in [(i,i*d.h) for i in range(8,N+1,8)]}
    return dict(t=BASE["ultima"]["t"],frontera=BASE["prefijo"],entrada=saved["entrada"],radios=saved["radios"],
        base=base,salto_por_fila=jump.tolist(),fuentes=["prescrita","resto","Sx","defecto_posicion","defecto_velocidad"],
        E=E.sum(axis=0)[BANDS].tolist(),X=X.sum(axis=0)[BANDS].tolist(),
        saltos_E=(E*(1-1/f[:,None,None])).sum(axis=0)[BANDS].tolist(),
        saltos_X=(X*(1-1/f[:,None,None])).sum(axis=0)[BANDS].tolist(),
        E_prescrita_radial=(parts*Eker[:,:,None]).sum(axis=0)[BANDS].tolist(),
        X_prescrita_radial=(parts*Xker[:,:,None]).sum(axis=0)[BANDS].tolist(),prescrita_por_losas=parts_time,cribados=conditions)

if __name__=="__main__":
    cont.main(study,HERE/"auditoria.json")
