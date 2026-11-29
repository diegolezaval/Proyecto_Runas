"""Reproduce the selected ramp, accounting for sources and checking the signed metric."""
from pathlib import Path
import gzip, sys, json
import numpy as np

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/"sx_conjunto_20261129"))
import ventana as v
import formas
from coeficiente import coefficient
d,cont=v.d,v.cont
ref=v.s.HERE
base=json.loads(gzip.decompress(b"".join(p.read_bytes() for p in sorted(ref.glob("ventanas.json.gz.parte*")))))["rampa"]
t=base["ultima"]["t"]
N=round(t/d.h)
B=[3,4]
lag=[slice(-1,None),slice(-8,-1),slice(-32,-8),slice(None,-32)]
close=lambda a,b:np.testing.assert_allclose(a,b,rtol=6e-12,atol=2e-25)

def screen(x,e,floors,X,E):
    params=v.old.rep.params[4]
    arr=np.array([p[:3] for p in params],np.longdouble)
    out={}
    for label,floor in floors.items():
        g=np.stack([coefficient(4,*p,floor)[0] for p in params])
        refg=np.stack([formas.coefficient(4,*p)[0] for p in params])
        assert np.all(g<=refg*(1+1e-14))
        if label=="publicado":np.testing.assert_array_equal(g,refg)
        def val(xx,ee):
            ee,xx=np.asarray(ee,np.longdouble),np.asarray(xx,np.longdouble)
            rad=np.asarray(np.sqrt(ee[4]**2+arr[:,1]*xx[4]**2+arr[:,2]*ee[3]**2),float)
            bank=g*rad[:,None]*(1+2e-12)
            env=bank.min(axis=0)
            idx=env.argmax()
            return float(env[idx]),float(d.g.r[d.bands[4]][idx]),arr[bank[:,idx].argmin()].astype(float).tolist()
        def required(dx,de):
            all_=val(x-dx,e-de)[0]
            if val(x,e)[0]<=d.tube:return [0.,all_]
            if all_>d.tube:return [None,all_]
            lo,hi=0.,1.
            for _ in range(52):
                mid=(lo+hi)/2
                if val(x-mid*dx,e-mid*de)[0]>d.tube:lo=mid
                else:hi=mid
            return [hi,all_]
        line={}
        for k in (1,8,32,N):
            for mask in ([0,0,0,0,1],[0,0,0,1,1]):
                line[f"{k}_{'ambas' if mask[3] else 'exterior'}"]=required(
                    X[-k:,:,1].sum(axis=0)*mask,E[-k:,:,1].sum(axis=0)*mask)
        delta=required(np.zeros(5),e*np.eye(5)[4])[0]*e[4]
        out[label]=dict(cota=val(x,e),descuento_E4=float(delta),
            fraccion_E4_realimentacion_reciente=float(delta/E[-32:,4,1].sum()),
            cribados=line)
    assert out["publicado"]["cota"][0]==base["ultima"]["punto"][4]
    return out

def study(step,march,table):
    solve0,source0=cont.solve,d.sources
    V,S,_,_=d.floor_operator()
    outer=d.bands[4]
    support=slice(outer.start-max(p[0] for p in v.old.rep.params[4]),outer.stop)
    assert support.start>=d.loc.i40
    assert np.all(S[support]==0)
    f0=.17-1e-10
    reductions=[]
    capture={}
    def sources(*args,**kwargs):
        for data in source0(*args,**kwargs):
            J=d.blocks(data[3])[support]
            H=V[support]+J
            assert np.array_equal(H,H.transpose(0,2,1))
            diag=np.diagonal(H,axis1=1,axis2=2)
            off=np.abs(H)
            off[:,range(3),range(3)]=0
            # Gershgorin with a relative reserve for matrix addition and row sums.
            size=(abs(V[support])+abs(J)).sum(axis=2).max(axis=1)
            assert np.all(np.isfinite(size))
            gersh=(diag-off.sum(axis=2)).min(axis=1)-1e-12*(1+size)
            # Eigenvalues only propose a floor. Verify each local floor by a
            # positive square factor and reconstruction residual, with spare margin.
            pad=1e-10*(1+size)
            local=np.linalg.eigvalsh(H)[:,0]-2*pad
            identity=np.eye(3)
            reduced=H-(local+pad)[:,None,None]*identity
            L=np.linalg.cholesky(reduced)
            residual=abs(L@L.transpose(0,2,1)-reduced).sum(axis=2).max(axis=1)
            margin=pad-residual-2e-12*(1+size+(abs(L)@abs(L.transpose(0,2,1))).sum(axis=2).max(axis=1))
            assert np.all(margin>0)
            local=np.maximum(gersh,local)
            cut=outer.start-support.start
            reductions.append(dict(t=data[2]["t"],extension=float(local[:cut].min()),exterior=float(local[cut:].min()),
                Gersh_exterior=float(gersh[cut:].min()),margen_factor=float(margin.min())))
            capture["local"]=local.copy()
            yield data
    def solve(*args,**kw):
        advance0=d.Comparison.advance
        history=[]
        kept={}
        observe0,point0,refine=kw["budget_observer"],kw["point_refiner"],kw["iterative_feedback_refiner"]
        terms=[]
        def cap(j,rho,mask,x):
            val=refine(j,rho,mask,x)
            terms.append((x.copy(),val.copy()))
            return val
        def instrument(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
            j=len(self.rows)
            terms.clear()
            advance0(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=shift_cap,feedback_cap=feedback_cap)
            assert len(terms)==4
            R=self.rows[-1]
            F=np.linalg.norm(self.shapes*best,axis=1)
            rad=np.stack([np.sum((self.shapes[:,s]*best[s])**2,axis=1) for s in d.bands],axis=1)
            rad/=np.maximum(F[:,None],np.finfo(float).tiny)
            def parts(x,b):
                c=np.full(5,np.inf) if feedback_cap is None else feedback_cap
                a=np.stack([max(remainder)*x,np.linalg.norm(self.mask*(remainder*x),axis=1),c,b])
                sh=np.linalg.norm(self.shift*x,axis=1)
                if shift_cap is not None: sh=np.minimum(sh,shift_cap)
                return a.min(axis=0),sh,a.argmin(axis=0)
            fb,sh,r=parts(*terms[-1])
            np.testing.assert_array_equal(fb,R["fuerza_resto"])
            np.testing.assert_array_equal(sh,R["cota_Sx"])
            kept[j]=(np.stack([F,fb,sh],axis=1),np.sqrt(self.op**2+op_extra)*row["pos"],row["vel"],jump,rad,r)
            if j==N-1:self.audit_penultimate=parts(*terms[-2])
        def point(j,radii,entry,current,state,pt):
            result=point0(j,radii,entry,current,state,pt)
            if j==N-1:
                capture.update(entrada=entry.tolist(),radios=radii.tolist())
            return result
        def obs(state,best,rem,jump,op,row,cr,ok):
            observe0(state,best,rem,jump,op,row,cr,ok)
            j=len(state.rows)-1
            assert j==len(history)
            history.append(kept.pop(j))
            if j==N-1:
                assert not ok and not kept
                np.testing.assert_array_equal(capture["entrada"],base["filas"][-2]["punto"])
                np.testing.assert_array_equal(capture["radios"],base["ultima"]["radios"])
                capture.update(historial=history,penult=state.audit_penultimate,K=state.K[:N][::-1],
                   E=state.E[:N][::-1],piso=state.floor)
        kw.update(budget_observer=obs,point_refiner=point,iterative_feedback_refiner=cap)
        d.Comparison.advance=instrument
        try:return solve0(*args,**kw)
        finally:d.Comparison.advance=advance0
    cont.solve,d.sources=solve,sources
    try:
        exact=v.run(step,march,table,1.)
    finally:
        cont.solve,d.sources=solve0,source0
    assert exact==base
    h=capture["historial"]
    F,pos,vel,jumps,allocated,branches=[np.array(z) for z in zip(*h)]
    weights=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]
    ek=capture["E"]*weights[:,None]
    xk=capture["K"]*weights[:,None]
    E=np.concatenate([F*ek[:,:,None],ek[:,:,None]*np.stack([pos,vel],axis=1)[:,None,:]],axis=2)
    X=np.concatenate([F*xk[:,:,None],E[:,:,3:]/np.sqrt(capture["piso"])],axis=2)
    fp,sp,bp=capture["penult"]
    X[-1,:,1]=xk[-1]*fp
    X[-1,:,2]=xk[-1]*sp
    e=E.sum(axis=(0,2));x=X.sum(axis=(0,2))
    close(e,base["presupuestos"][-1]["E"])
    close(x,base["presupuestos"][-1]["X"])
    def ledger(A,ker,branch):
        grouped=np.stack([A[s].sum(axis=0) for s in lag])
        close(grouped.sum(axis=0),A.sum(axis=0))
        radial=(allocated*ker[:,:,None]).sum(axis=0)
        close(radial.sum(axis=1),A[:,:,0].sum(axis=0))
        kind=np.stack([np.where(branch==k,A[:,:,1],0).sum(axis=0) for k in range(4)])
        close(kind.sum(axis=0),A[:,:,1].sum(axis=0))
        return dict(total=A.sum(axis=0)[B].tolist(),retardo=grouped[:,B].tolist(),
                    delta_saltos=(A*(1-1/weights[:,None,None])).sum(axis=0)[B].tolist(),
                    fuerza_por_banda=radial[B].tolist(),rama_resto=kind[:,B].tolist())
    xb=branches.copy();xb[-1]=bp
    const=np.full(d.g.n,f0)
    padded=const.copy();padded[outer]=.189
    cell=const.copy();cell[support]=capture["local"]
    assert len(reductions)==N
    cell=np.maximum(const,cell)
    floors=dict(publicado=const)
    if reductions[-1]["exterior"]>.189:
        floors["piso_0189"]=padded
    floors["firmado_local"]=cell
    action=screen(np.asarray(base["presupuestos"][-1]["X"]),np.asarray(base["presupuestos"][-1]["E"]),
                  floors,X,E)
    return dict(frontera=base["prefijo"],t=t,entrada=capture["entrada"],radios=capture["radios"],
       fuentes=["prescrita","resto","Sx","defecto_posicion","defecto_velocidad"],
       bandas=[[60,160],[160,256]],orden_ramas=["global","mascara","celular","min_umbral_dual"],
       retardo=[[0,0],[.125,.875],[1.,3.875],[4.,t-d.h]],E=ledger(E,ek,branches),
       X=ledger(X,xk,xb),salto_max=float(jumps.max()),multiplicador_max=float(weights.max()),
       X_reconstruido=x.tolist(),E_reconstruido=e.tolist(),piso_firmado=reductions,
       max_rel_E=float(np.max(abs(e/np.array(base["presupuestos"][-1]["E"])-1))),
       max_rel_X=float(np.max(abs(x/np.array(base["presupuestos"][-1]["X"])-1))),
       conversion=action)

if __name__=="__main__":
    cont.main(study,here/"resultado.json")
