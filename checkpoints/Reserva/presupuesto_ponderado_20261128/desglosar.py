"""Diagnóstico aditivo de la marcha ponderada publicada; no modifica la cota."""
from pathlib import Path
import gzip, json, sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / k) for k in
              ("umbral_ponderado_20261128", "presupuesto_exterior_20261128")]
import ponderado as p
from formas import coefficient, profile
from importlib.util import module_from_spec, spec_from_file_location
spec=spec_from_file_location("presupuesto_previo", HERE.parent/"presupuesto_exterior_20261128"/"desglosar.py")
previous=module_from_spec(spec)
spec.loader.exec_module(previous)

d, cont = p.d, p.cont
with gzip.open(p.HERE/"resultado.json.gz","rt") as stream:
    BASE=json.load(stream)
TARGET=BASE["filas"][-1]
T=TARGET["t"]
N=round(T/d.h)
BANDS=(3,4)
GROUPS=previous.keys
close=previous.close

def sums(X,E,factors):
    out={}
    spans=(slice(-8,None),slice(-32,-8),slice(None,-32))
    for key,terms in (("X",X),("E",E)):
        total=terms.sum(axis=0)
        lag=np.stack([terms[s].sum(axis=0) for s in spans])
        flat=(terms/factors[:,None,None]).sum(axis=0)
        close(total,lag.sum(axis=0))
        assert np.all(total>=flat-1e-28)
        out[key]=dict(total=total[list(BANDS)].tolist(),por_retardo=lag[:,BANDS,:].tolist(),
                      sin_saltos=flat[list(BANDS)].tolist(),delta_saltos=(total-flat)[list(BANDS)].tolist())
    return out

def ledger(raw,state,last_x,rama):
    F=np.stack([r[0] for r in raw])
    pos,vel=np.asarray([r[1:3] for r in raw]).T
    jumps=np.array([r[3] for r in raw])
    factors=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]
    assert len(F)==N and np.all(jumps>=1)
    kx,ke=state.K[:N][::-1],state.E[:N][::-1]
    E=np.empty((N,5,5));X=np.empty_like(E)
    E[:,:,:3]=F*factors[:,None,None]*ke[:,:,None]
    X[:,:,:3]=F*factors[:,None,None]*kx[:,:,None]
    for i,v in enumerate((pos,vel),3):
        E[:,:,i]=(factors*v)[:,None]*ke
        X[:,:,i]=E[:,:,i]/np.sqrt(state.floor)
    X[-1,:,1:3]=last_x*kx[-1,:,None]
    close(E.sum(axis=(0,2)),BASE["detalle_final"]["E"])
    close(X.sum(axis=(0,2)),BASE["detalle_final"]["X"])
    radial=np.stack([r[4] for r in raw])*factors[:,None,None]
    radX=radial*kx[:,:,None]
    radE=radial*ke[:,:,None]
    close(radX.sum(axis=2),X[:,:,0])
    close(radE.sum(axis=2),E[:,:,0])
    fb=np.stack([r[5] for r in raw])
    fbX=np.stack([np.where(fb==i,X[:,:,1],0).sum(axis=0) for i in range(4)])
    fbE=np.stack([np.where(fb==i,E[:,:,1],0).sum(axis=0) for i in range(4)])
    # X final comes from the penultimate fixed point evaluation.
    fbX[np.asarray(fb[-1]),np.arange(5)]-=X[-1,:,1]
    fbX[rama,np.arange(5)]+=X[-1,:,1]
    close(fbX.sum(axis=0),X[:,:,1].sum(axis=0))
    close(fbE.sum(axis=0),E[:,:,1].sum(axis=0))
    return X,E,dict(tabla=sums(X,E,factors),grupos=GROUPS,
        retardos=[[0,.875],[1.,3.875],[4.,T-d.h]],bandas=[3,4],
        saltos=jumps.tolist(),max_multiplicador=float(factors.max()),
        asignacion_prescrita_X=radX.sum(axis=0)[list(BANDS)].tolist(),
        asignacion_prescrita_E=radE.sum(axis=0)[list(BANDS)].tolist(),
        ramas=["global","mascara","celular","ponderada"],
        realimentacion_por_rama_X=fbX[:,BANDS].tolist(),
        realimentacion_por_rama_E=fbE[:,BANDS].tolist())

def projection(X,E):
    x,e=X.sum(axis=(0,2)),E.sum(axis=(0,2))
    params=p.old.rep.params
    base={b:profile(b,params[b],dict(X=x,E=e))[1] for b in BANDS}
    close([base[b]["cota"] for b in BANDS],TARGET["punto"][3:])
    assert base[4]["parametros"]==[320.,0.,.25]
    grid=[(320,float(l),float(a)) for l in (0.,.01,.04,.17,.68)
          for a in (.0625,.125,.1875,.21875,.25,.375,.5)]
    _,dense=profile(4,params[4]+grid,dict(X=x,E=e))
    bank={b:[(params,coefficient(b,*params)[0]) for params in params[b]] for b in BANDS}
    def value(xx,ee):
        return [float(np.min([c*float(np.sqrt(np.longdouble(ee[b])**2+
                 np.longdouble(l)*np.longdouble(xx[b])**2+
                 np.longdouble(a)*np.longdouble(ee[7-b])**2))*(1+2e-12)
                 for (_,l,a),c in bank[b]],axis=0).max()) for b in BANDS]
    close(value(x,e),TARGET["punto"][3:])
    def savings(dx,de):
        end=value(x-dx,e-de)
        if end[-1]>d.tube: return dict(cotas_retirando_todo=end,fraccion_exterior_necesaria=None)
        left,right=0.,1.
        for _ in range(52):
            mid=(left+right)/2
            if value(x-mid*dx,e-mid*de)[-1]>d.tube:left=mid
            else:right=mid
        return dict(cotas_retirando_todo=end,fraccion_exterior_necesaria=right,
                    cotas_en_umbral=value(x-right*dx,e-right*de))
    cases={}
    for span in (1,8,32,N):
        for mode in ("solo_exterior","ambas"):
            f=np.zeros(5); f[4]=1.;f[3]=float(mode=="ambas")
            cases[f"{span}_{mode}"]=savings(X[-span:,:,1].sum(axis=0)*f,E[-span:,:,1].sum(axis=0)*f)
    economic={}
    for gi,g in enumerate(GROUPS):
        f=np.zeros(5);f[4]=1.
        economic[g]=savings(X[:,:,gi].sum(axis=0)*f,E[:,:,gi].sum(axis=0)*f)
    de=np.zeros(5); de[4]=e[4]
    reduced=e[4]*savings(np.zeros(5),de)["fraccion_exterior_necesaria"]
    return dict(formas=base,malla_35_formas_adicionales=dense,realimentacion_reciente=cases,
                fuentes_exterior=economic,reduccion_E4_necesaria_con_X_y_E3_fijos=reduced,
                exceso_exterior_relativo=base[4]["cota"]/d.tube-1)

def study(step,march,table):
    C=d.Comparison
    advance=C.advance
    solve0=cont.solve
    result={}
    def solve(*args,**kw):
        history=[]
        orig_obs=kw["budget_observer"]
        orig_point=kw["point_refiner"]
        original_cap=kw["iterative_feedback_refiner"]
        terms=[]
        def cap(j,rho,mask,x):
            val=original_cap(j,rho,mask,x)
            terms.append((x.copy(),val.copy()))
            return val
        def instrument(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
            k=len(self.rows)
            terms.clear()
            Fj=np.linalg.norm(self.shapes*best,axis=1)
            advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap,feedback_cap)
            assert len(terms)==4
            r=self.rows[-1]
            fb=np.array(r["fuerza_resto"])
            sh=np.array(r["cota_Sx"])
            radial=np.stack([np.sum((self.shapes[:,sl]*best[sl])**2,axis=1) for sl in d.bands],axis=1)
            # Positive attribution of a norm, not independent physical sources.
            radial/=np.maximum(Fj[:,None],np.finfo(float).tiny)
            def parts(x,val):
                cellular=np.full(5,np.inf) if feedback_cap is None else feedback_cap
                vv=np.stack([max(remainder)*x,np.linalg.norm(self.mask*(remainder*x),axis=1),
                             cellular,val])
                return vv.min(axis=0),vv.argmin(axis=0)
            fv,which=parts(*terms[-1])
            np.testing.assert_array_equal(fv,fb)
            rec=(np.stack([Fj,fb,sh],axis=1),np.sqrt(self.op**2+op_extra)*row["pos"],row["vel"],jump,radial,which)
            if k==len(history): history.append(rec)
            else:
                assert k==len(history)-1
                history[k]=rec
            if row["t"]==T:
                xv,f=terms[-2]
                sx=np.linalg.norm(self.shift*xv,axis=1)
                if shift_cap is not None: sx=np.minimum(sx,shift_cap)
                ff,which=parts(xv,f)
                ne=np.sum(self.E[:N]*np.array(self.numeric[::-1])[:,None],axis=0)
                rhs=ne/np.sqrt(self.floor)+self.K[0]*Fj+np.sum(self.K[1:N]*self.history[-2::-1],axis=0)
                close(rhs+self.K[0]*(sx+ff),r["volumen"])
                self.ledger_last=np.stack([ff,sx],axis=1),which
        def point(j,radii,entry,current,state,pt):
            out=orig_point(j,radii,entry,current,state,pt)
            if j==N-1:
                result["entrada"]=entry.tolist()
                result["radios"]=radii.tolist()
                result["cotas"]=out.tolist()
            return out
        def obs(state,best,rem,jump,op,row,cr,ok):
            orig_obs(state,best,rem,jump,op,row,cr,ok)
            if row["t"]==T:
                assert not ok
                X,E,details=ledger(history,state,*state.ledger_last)
                result.update(desglose=details,comparacion_diagnostica=projection(X,E))
        kw.update(budget_observer=obs,point_refiner=point,iterative_feedback_refiner=cap)
        C.advance=instrument
        try:return solve0(*args,**kw)
        finally:C.advance=advance
    cont.solve=solve
    try:
        replay,trace=p.run(step,march,table,0,limit=N)
    finally:cont.solve=solve0
    assert replay["filas"]==BASE["filas"] and replay["prefijo"]==BASE["prefijo"]
    assert trace[N-1]==BASE["detalle_final"]
    assert result["entrada"]==BASE["filas"][-2]["punto"]
    assert result["radios"]==TARGET["radios"] and result["cotas"]==TARGET["punto"]
    return dict(prefijo=replay["prefijo"],t=T,filas_reproducidas=N,**result)

if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
