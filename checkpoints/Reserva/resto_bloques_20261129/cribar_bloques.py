"""Audita el nuevo rechazo exterior a la misma entrada, radios y ventanas."""
from pathlib import Path
import gzip, sys, json, hashlib, importlib.util
import numpy as np
import bloques

here=Path(__file__).resolve().parent
ref=here.parent/"presupuesto_sx_20261129"
sys.path.insert(0,str(ref))
spec=importlib.util.spec_from_file_location("activar_sx_nuevo",ref/"marchar_proyeccion.py")
runner=importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
cv=runner.cv
sys.path.insert(0,str(here.parent/"resto_cajas_locales_20261129"))
import medir_cajas_locales as boxes
metric=boxes.metric
v,d,cont=metric.v,metric.d,metric.cont
coefficient=metric.coefficient
ext=boxes.ext
formulas=sys.modules["formas"]
rec=json.loads((ref/"RECUPERACION.json").read_text())
def packet(name):
    data=gzip.decompress(b"".join((ref/q).read_bytes() for q in rec["partes"][name]))
    assert hashlib.sha256(data).hexdigest()==rec["sha256"][name+".json"]
    return data
base_full=json.loads(packet("marcha"))
base=base_full["ensayo"]["resultado"]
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
        refg=np.stack([formulas.coefficient(4,*p)[0] for p in params])
        assert np.all(g<=refg*(1+1e-14))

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
        for k in (1,8,16,32,55,96,N):
            for mask in ([0,0,0,0,1],[0,0,0,1,1]):
                line[f"{k}_{'ambas' if mask[3] else 'exterior'}"]=required(
                    X[-k:,:,1].sum(axis=0)*mask,E[-k:,:,1].sum(axis=0)*mask)
        singles={}
        for tag,dx,de,den in [("E4",np.zeros(5),e*np.eye(5)[4],e[4]),
            ("X4",x*np.eye(5)[4],np.zeros(5),x[4]),
            ("E3",np.zeros(5),e*np.eye(5)[3],e[3])]:
            frac,limit=required(dx,de)
            singles[tag]=dict(ahorro=None if frac is None else float(frac*den),eliminacion=limit)
        delta=singles["E4"]["ahorro"]
        out[label]=dict(cota=val(x,e),descuento_E4=float(delta),
            fraccion_E4_realimentacion_reciente=float(delta/E[-32:,4,1].sum()),
            cribados=line,presupuesto_aislado=singles)
    assert out["publicado"]["cota"][0]==base["ultima"]["punto"][4]
    return out

def study(step,march,table):
    solve0,source0=cont.solve,d.sources
    V,S,_,_=d.floor_operator()
    outer=d.bands[4]
    split0=boxes.split
    joint0=ext.joint
    hot={}
    cones={}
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
    def split(m,box,tube,units):
        ref0,non,full=split0(m,box,tube,units)
        if "j" in hot:
            arr=np.stack([ref0,non,full])
            i=hot["j"]
            dd=[]
            for sl in [d.bands[3],d.bands[4]]:
                q=arr[:,sl]
                ratio=q[0]/np.maximum(q[0]+q[1],np.finfo(float).tiny)
                dd.append(dict(frac_temporal_max=float(max(ratio)),
                    frac_temporal_mediana=float(np.median(ratio)),
                    radio_mediano=float(np.median(tube[sl])),
                    maxima_ganancia=float(max(q[2]))))
            cones.setdefault(i,[]).append(dd)
            if i>=N-96:
                sl=slice(d.bands[3].start,None)
                g=bloques.gain(ext,m.centre,m.width,tube,units)
                proposals[i]=(g,tube.copy())
                parts_by_j[i]=dict(ganancia_candidata_mediana=[float(np.median(g[z])) for z in d.bands[3:]],
                                   radio_mediano=[float(np.median(tube[z])) for z in d.bands[3:]])
        return ref0,non,full
    changes={}
    proposals={}
    parts_by_j={}
    chosen=[]
    eval0=ext.evaluate_dual
    def eval_dual(W,b,c,u,t):
        value,margin=eval0(W,b,c,u,t)
        left=t@W
        residual=np.maximum(c-left,0)
        chosen.append(dict(t=t.tolist(),fraccion_normas=float(t@b/(value*value)) if value else 0.,
            coef_caen_en_caja=int(np.count_nonzero(residual>2e-12*c)),
            fraccion_termino_caja=float((residual@u)/(value*value)) if value else 0.,
            margen=margin))
        return value,margin
    inner=[]
    def joint(w,pair,x):
        j=hot["j"]
        chosen.clear()
        a,b=joint0(w,pair,x)
        log=chosen.copy() if j>=N-96 else None
        if j in proposals:
            g,tube=proposals[j]
            G,L=[y.copy() for y in pair]
            sl=slice(d.bands[3].start,None)
            G[sl]=np.minimum(G[sl],g[sl])
            L[sl]=np.minimum(L[sl],G[sl]*d.o.sw[sl]*tube[sl]*(1+5e-11))
            nu,_=joint0(w,(G,L),x)
            inner.append((a.copy(),np.minimum(a,nu),log))
        else:
            inner.append((a.copy(),a.copy(),log))
        return a,b
    def solve(*args,**kw):
        advance0=d.Comparison.advance
        history=[]
        kept={}
        observe0,point0,refine=kw["budget_observer"],kw["point_refiner"],kw["iterative_feedback_refiner"]
        terms=[]
        def cap(j,rho,mask,x):
            inner.clear()
            val=refine(j,rho,mask,x)
            tt,_=ext.p.threshold(rho,mask,x)
            dual,new,details=inner[-1] if inner else (np.full(5,np.inf),np.full(5,np.inf),None)
            np.testing.assert_array_equal(val,np.minimum(tt,dual))
            terms.append((x.copy(),tt.copy(),dual.copy(),new.copy(),details))
            return val
        def instrument(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
            j=len(self.rows)
            terms.clear()
            if hot.get("j")!=j:cones.pop(j,None)
            hot["j"]=j
            advance0(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=shift_cap,feedback_cap=feedback_cap)
            assert len(terms)==4
            R=self.rows[-1]
            F=np.linalg.norm(self.shapes*best,axis=1)
            rad=np.stack([np.sum((self.shapes[:,s]*best[s])**2,axis=1) for s in d.bands],axis=1)
            rad/=np.maximum(F[:,None],np.finfo(float).tiny)
            def parts(x,b,dual,new,details):
                c=np.full(5,np.inf) if feedback_cap is None else feedback_cap
                a=np.stack([max(remainder)*x,np.linalg.norm(self.mask*(remainder*x),axis=1),c,b,dual])
                sh=np.linalg.norm(self.shift*x,axis=1)
                if shift_cap is not None: sh=np.minimum(sh,shift_cap)
                return a.min(axis=0),sh,a.argmin(axis=0),np.minimum(a.min(axis=0),new),details
            fb,sh,r,cand,detail=parts(*terms[-1])
            if j in proposals and detail is not None:
                fp0,_,_,cp0,detail0=parts(*terms[-2])
                changes[j]=dict(t=row["t"],anterior=fb.tolist(),nuevo=cand.tolist(),anterior_X=fp0.tolist(),
                    nuevo_X=cp0.tolist(),dual=detail,dual_X=detail0,
                    **parts_by_j[j])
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
    cont.solve,d.sources,boxes.split,ext.joint,ext.evaluate_dual=solve,sources,split,joint,eval_dual
    out_json=ref/"resultado.json"
    ready=out_json.exists()
    if not ready:out_json.write_bytes(packet("resultado"))
    try:
        exact=runner.study(step,march,table)
    finally:
        cont.solve,d.sources,boxes.split,ext.joint,ext.evaluate_dual=solve0,source0,split0,joint0,eval0
        if not ready:out_json.unlink()
    assert json.loads(json.dumps(exact,allow_nan=False))==base_full
    h=capture["historial"]
    F,pos,vel,jumps,allocated,branches=[np.array(z) for z in zip(*h)]
    weights=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]
    ek=capture["E"]*weights[:,None]
    xk=capture["K"]*weights[:,None]
    E=np.concatenate([F*ek[:,:,None],ek[:,:,None]*np.stack([pos,vel],axis=1)[:,None,:]],axis=2)
    X=np.concatenate([F*xk[:,:,None],E[:,:,3:]/np.sqrt(capture["piso"])],axis=2)
    fp,sp,bp,_,_=capture["penult"]
    X[-1,:,1]=xk[-1]*fp
    X[-1,:,2]=xk[-1]*sp
    e=E.sum(axis=(0,2));x=X.sum(axis=(0,2))
    close(e,base["presupuestos"][-1]["E"])
    close(x,base["presupuestos"][-1]["X"])
    def ledger(A,ker,branch):
        grouped=np.stack([A[s].sum(axis=0) for s in lag])
        close(grouped.sum(axis=0),A.sum(axis=0))
        radial=(allocated*ker[:,:,None]).sum(axis=0)
        recent=(A[-32:]).sum(axis=0)
        branch_recent=np.stack([np.where(branch[-32:]==k,A[-32:,:,1],0).sum(axis=0) for k in range(5)])
        close(radial.sum(axis=1),A[:,:,0].sum(axis=0))
        kind=np.stack([np.where(branch==k,A[:,:,1],0).sum(axis=0) for k in range(5)])
        close(kind.sum(axis=0),A[:,:,1].sum(axis=0))
        return dict(total=A.sum(axis=0)[B].tolist(),retardo=grouped[:,B].tolist(),
                    delta_saltos=(A*(1-1/weights[:,None,None])).sum(axis=0)[B].tolist(),
                    fuerza_por_banda=radial[B].tolist(),rama_resto=kind[:,B].tolist(),
                    rama_resto_ultimas_32=branch_recent[:,B].tolist(),ultimas_32=recent[B].tolist())
    xb=branches.copy();xb[-1]=bp
    const=np.full(d.g.n,f0)
    padded=const.copy();padded[outer]=.189
    cell=const.copy();cell[support]=capture["local"]
    assert len(reductions)==N
    cell=np.maximum(const,cell)
    floors=dict(publicado=padded,piso_original=const)
    if reductions[-1]["exterior"]>.189:
        floors["piso_0189"]=padded
    floors["firmado_local"]=cell
    action=screen(np.asarray(base["presupuestos"][-1]["X"]),np.asarray(base["presupuestos"][-1]["E"]),
                  floors,X,E)
    assert sorted(changes)==list(range(ext.FIRST,N))
    bank=boxes.banks()
    forced={}
    for n in (1,8,32,55,96):
        ax=np.asarray([np.subtract(changes[i]["anterior"],changes[i]["nuevo"]) if i in changes else np.zeros(5) for i in range(N-n,N)])
        ae=ax.copy()
        ax[-1]=np.subtract(changes[N-1]["anterior_X"],changes[N-1]["nuevo_X"])
        dx=(ax*xk[-n:]).sum(axis=0)
        de=(ae*ek[-n:]).sum(axis=0)
        assert np.all(dx>=0) and np.all(de>=0)
        point=[float(max(boxes.env(bank,k,x-dx,e-de))) for k in B]
        forced[str(n)]=dict(e=de.tolist(),x=dx.tolist(),punto=point,
                            fraccion_exterior=float(de[4]/E[-n:,4,1].sum()))
    return dict(cribado_bloques=forced,filas_bloques=changes,
       controles_bloques=bloques.tests(ext,np.array([np.sqrt(2),np.sqrt(2),1.])),
       frontera=base["prefijo"],t=t,entrada=capture["entrada"],radios=capture["radios"],
       fuentes=["prescrita","resto","Sx","defecto_posicion","defecto_velocidad"],
       bandas=[[60,160],[160,256]],orden_ramas=["global","mascara","celular","umbral","dual"],
       retardo=[[0,0],[.125,.875],[1.,3.875],[4.,t-d.h]],E=ledger(E,ek,branches),
       X=ledger(X,xk,xb),salto_max=float(jumps.max()),multiplicador_max=float(weights.max()),
       X_reconstruido=x.tolist(),E_reconstruido=e.tolist(),piso_firmado=reductions,
       max_rel_E=float(np.max(abs(e/np.array(base["presupuestos"][-1]["E"])-1))),
       max_rel_X=float(np.max(abs(x/np.array(base["presupuestos"][-1]["X"])-1))),
       conversion=action,resto_referencia_e_incremento={str(j):cones[j][-2:] for j in range(N-32,N) if j in cones},
       emisiones=[dict(t=(j+1)*d.h,F=F[j,B].tolist(),rama=branches[j,B].tolist(),salto=float(jumps[j]))
                  for j in range(N)])

if __name__=="__main__":
    cont.main(study,here/"resultado.json")
