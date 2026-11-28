"""Radio medio de Jacobiano solo para acotar la realimentación exterior."""
from pathlib import Path
import json,sys
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"cota_exterior_20261128"))
import reproducir as rep
from formas import coefficient
work,d,cont=rep.work,rep.d,rep.cont
q,start=work.q,work.start
FB=start.fb
pad=FB.pad
archive=json.loads((rep.HERE/"marcha.json").read_text())
last=round(archive["filas"][-1]["t"]/d.h)-1

def integrated(centre,width,box):
    # Simpson is exact for each quadratic nonnegative radius polynomial.
    rad=[d.columnas.jac_box(centre,width+a*box)[1].astype(np.longdouble) for a in (0.,.5,1.)]
    return np.minimum(rad[-1],((rad[0]+4*rad[1]+rad[2])/6)*(1+2e-12)).astype(float)

def controls():
    rng=np.random.default_rng(20261128)
    n=len(d.g.r); ext=d.bands[2].start
    shape=(n,3)
    centre=rng.normal(0,1e-5,shape)
    W=rng.uniform(0,1e-5,shape)
    B=rng.uniform(0,2e-5,shape)
    rad=lambda w:d.columnas.jac_box(centre,w)[1]
    use=integrated(centre,W,B)
    assert np.array_equal(integrated(centre,W,np.zeros_like(B)),rad(W))
    assert np.all(use<=rad(W+B))
    u=[rad(W+a*B) for a in (.5-np.sqrt(3)/6,.5+np.sqrt(3)/6)]
    check=(u[0]+u[1])/2
    np.testing.assert_allclose(use,check,rtol=3e-12,atol=0)
    # Signed samples: reference variation may take any sign within W.
    v=rng.uniform(-1,1,shape)*W
    z=rng.uniform(-1,1,shape)*B
    exact=sum(d.columnas.jac_box(centre+v+a*z,np.zeros(shape))[0] for a in (.5-np.sqrt(3)/6,.5+np.sqrt(3)/6))/2
    target=abs(exact-d.columnas.jac_box(centre,np.zeros(shape))[0])
    assert np.all(target[:,ext:]<=use[:,ext:])
    return dict(celdas=n,max_diferencia=float(abs(check-use).max()),
                max_relativo=float(np.max(abs(check-use)/use)))

class Refiner(FB.Feedback):
    def __init__(self,model,shapes,first,screen=False):
        super().__init__(model,shapes)
        self.start=0
        self.first=first
        self.screen=screen
        self.info={}
    def caps(self,j,radii,current,cr):
        if j<self.first and not self.screen:
            return super().caps(j,radii,current,cr)
        m=self.m
        ext=d.bands[2].start
        box=np.repeat(radii,np.diff(d.indices))[:,None]*np.ones((1,3))
        sl=d.bands[0]
        box[sl]=np.minimum(box[sl],pad*(m.diag*cr["D"]+m.kr*cr["Q"]+m.ur*cr["beta"])/self.units)
        box=m.transition_box(box,cr["D"]*pad,cr["Q"]*pad,cr["beta"]*pad)
        _,rad=d.columnas.jac_box(m.centre,m.width+box)
        R=np.minimum(rad,m.rad)
        mean=integrated(m.centre,m.width,box)
        avg=R.copy()
        avg[:,ext:]=np.minimum(R[:,ext:],mean[:,ext:])
        assert np.array_equal(avg[:,:ext],R[:,:ext]) and np.all(avg<=R)
        def calc(radius):
            U=d.blocks(radius)
            U[:ext]+=abs(d.blocks(m.signed)[:ext])
            assert U.min()>=0
            p=box*d.o.sw[:,None]*self.units
            local=np.linalg.norm(np.einsum("nij,nj->ni",U,p),axis=1)
            gain=np.sqrt(U.sum(axis=2).max(axis=1)*U.sum(axis=1).max(axis=1))
            out=[]
            for s,X in zip(d.bands,current["volumen"]):
                out.append([pad*np.sqrt(q.wj.squared_dual(pad*w*local[s],pad*w*gain[s],pad*X)[0])
                            for w in self.shapes[:,s]])
            return pad*np.linalg.norm(out,axis=0)
        old,new=calc(R),calc(avg)
        assert np.all(new<=old*(1+3e-12)+1e-30)
        self.info[j]=(old,new,np.asarray(radii).copy())
        return old if self.screen else np.minimum(old,new)

def run(step,march,table,first,screen=False,limit=None):
    ext=work.ext
    middle=ext.Evaluator(np.array([ext.coefficients(v,3)[0] for v in ext.lambdas]),3)
    outer=ext.Evaluator(np.array([ext.coefficients(v)[0] for v in ext.lambdas]))
    outer.first=middle.first=0
    coef=np.array([work.exterior.coefficients(v)[0] for v in ext.lambdas])
    model=work.Model(q.wj.prior["metrica"]["gamma"])
    o=d.o
    residual=np.linalg.norm(o.C(o.kap)-2*o.om*work.gram.core.v)
    model.phase_dual=(o.kc+residual/np.sqrt(o.gap))*(1+1e-9)
    shift=start.fb.sx.Refiner(model)
    shift.start=0
    fb=Refiner(model,shift.shape,first,screen)
    class Policy(start.Activation):
        def start(self,j,ladder,idx,log):
            idx=super().start(j,ladder,idx,log)
            if (screen or first==last) and j==last:
                return np.searchsorted(ladder,archive["filas"][-1]["radios"])
            return idx
    forms={b:np.array([coefficient(b,*p)[0] for p in ps]) for b,ps in rep.params.items()}
    logs=[]
    def point(j,radius,entry,current,state,pt):
        pt=middle.refine(j,radius,entry,current,state,outer.refine(j,radius,entry,current,state,pt))
        E,X=outer.details["E"],outer.details["X"]
        budget=np.hypot(E,np.sqrt(ext.lambdas)*X)[:,None]*(1+1e-12)
        pt[-1]=min(pt[-1],np.minimum(np.min(outer.coeff*budget,axis=0),np.min(coef*budget,axis=0)).max())
        if j>=rep.last:
            X,E=np.array(current["volumen"],np.longdouble),np.array(current["energia"],np.longdouble)
            for b,ps in rep.params.items():
                a=np.array(ps,dtype=np.longdouble)
                budget=np.sqrt(E[b]**2+a[:,1]*X[b]**2+a[:,2]*E[7-b]**2)
                pt[b]=min(pt[b],(forms[b]*np.asarray(budget,float)[:,None]*(1+2e-12)).min(axis=0).max())
        return pt
    def observe(state,best,rem,jump,op,row,cr,ok):
        j=len(state.rows)-1
        if j in fb.info:
            old,new,radius=fb.info[j]
            current=state.rows[-1]
            logs.append(dict(t=row["t"],X=current["volumen"],E=current["energia"],
                             aplicada=current["fuerza_resto"],vieja=old.tolist(),nueva=new.tolist(),radios=radius.tolist(),
                             salto=jump))
    ans=cont.solve(step,march,table,adj=q.base.prev.kernels(),core_model=model,box_observer=model.reference,
                   radii_policy=Policy(model,"doce",0),limit=limit,shift_refiner=shift.caps,feedback_refiner=fb.caps,
                   point_refiner=point,core_final_refiner=lambda j,kernel,old,*args:model.refine(old,*args,model.beta),
                   budget_observer=observe)
    return ans,logs

def study(step,march,table):
    test=controls()
    original=json.loads((work.HERE/"resultado.json").read_text())["causal"]["filas"][:rep.last]+archive["filas"]
    old,l0=run(step,march,table,last+1,screen=True,limit=last+1)
    assert old["filas"]==original
    fixed,l1=run(step,march,table,last,limit=last+1)
    assert fixed["filas"][:-1]==original[:-1] and fixed["filas"][-1]["radios"]==original[-1]["radios"]
    obs0,obs1=l0[-1],l1[-1]
    print("fijo",fixed["filas"][-1]["punto"],flush=True)
    # Frozen-old screen, using actual certified caps on the same old input. The
    # marginal gain in E saved is not installed into the old history.
    rows=np.array([r["aplicada"] for r in l0])
    savings=rows-np.minimum(rows,np.array([r["nueva"] for r in l0]))
    jumps=np.array([r["salto"] for r in l0])
    multipliers=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]
    shapes,rates=d.geometry()
    _,_,S,r=d.floor_operator()
    obj=d.Comparison("firmado",shapes,rates,S,r)
    ES=savings*multipliers[:,None]*obj.E[:len(l0)][::-1]
    xs=savings*multipliers[:,None]*obj.K[:len(l0)][::-1]
    screen=dict(ahorro_1_E=ES[-8:].sum(axis=0).tolist(),ahorro_4_E=ES[-32:].sum(axis=0).tolist(),
                ahorro_1_X_estimativo=xs[-8:].sum(axis=0).tolist(),ahorro_4_X_estimativo=xs[-32:].sum(axis=0).tolist())
    # Screen both X and E together, with exactly the same form coefficients.
    # Only the causal replay, not this subtraction, changes the certificate.
    arr={b:np.array([coefficient(b,*p)[0] for p in ps]) for b,ps in rep.params.items()}
    def screen_bound(n):
        X=np.array(obs0["X"])-xs[-n:].sum(axis=0)
        E=np.array(obs0["E"])-ES[-n:].sum(axis=0)
        out=[]
        for b,ps in rep.params.items():
            a=np.array(ps,dtype=np.longdouble)
            budget=np.sqrt(E[b]**2+a[:,1]*X[b]**2+a[:,2]*E[7-b]**2)
            out.append(float((arr[b]*np.asarray(budget,float)[:,None]*(1+2e-12)).min(axis=0).max()))
        return out
    screen.update(cota_1_estimativa=screen_bound(8),cota_4_estimativa=screen_bound(32))
    enough=max(screen["cota_1_estimativa"])<=d.tube
    first=last if fixed["filas"][-1]["aceptado"] else last-(7 if enough else 31)
    progress,log=run(step,march,table,first)
    assert progress["filas"][:first]==original[:first]
    print("marcha",progress["prefijo"],flush=True)
    return dict(controles=test,original=original[-1],fijo=fixed["filas"][-1],fijo_XE=[obs0,obs1],
        sensibilidad=screen,activacion=(first+1)*d.h,prefijo=progress["prefijo"],filas=progress["filas"][first:],
        comparacion_reciente=l0[-32:],contabilidad_marcha=log)
if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
