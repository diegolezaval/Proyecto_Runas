"""Cribado a historia fija: mínimo activo, separación del resto y cajas por celda."""
import sys, json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"metrica_exterior_20261129"))
import auditar_metrica as metric
import formas
from coeficiente import coefficient
v,d,cont,ext=metric.v,metric.d,metric.cont,metric.v.ext
BASE=metric.base
N=metric.N
START=N-32
BANDS=(3,4)
BASE_FLOOR=np.full(d.g.n,.17-1e-10)
FIXED_FLOOR=BASE_FLOOR.copy()
FIXED_FLOOR[d.bands[4]]=.189
audit=json.loads((metric.here/"resultado.json").read_text())
assert min(audit["piso_firmado"][j]["exterior"] for j in range(START,N))>.189

def banks():
    return {i:np.stack([coefficient(i,*p,FIXED_FLOOR)[0] if i==4
                        else formas.coefficient(i,*p)[0] for p in v.old.rep.params[i]])
            for i in BANDS}

def env(bank,i,x,e):
    arr=np.asarray(v.old.rep.params[i],np.longdouble)
    x,e=np.asarray(x,np.longdouble),np.asarray(e,np.longdouble)
    r=np.sqrt(e[i]**2+arr[:,1]*x[i]**2+arr[:,2]*e[7-i]**2)
    return (bank[i]*np.asarray(r,float)[:,None]*(1+2e-12)).min(axis=0)

def split(m,box,tube,units):
    """Positive majorants of reference-time term and error-dependent increment."""
    W,C=m.width,m.centre
    f=d.p.f
    model=d.p.m
    x,b,y=C.T; dx,db,dy=W.T; ux,ub,uy=(box*.5).T
    # Average of radius(W+s*box) minus radius(W): monomials expanded
    # explicitly so cancellation cannot round the increment down.
    da=2*abs(f+x)*ux+2*dx*ux+(box[:,0]**2)/3
    dbb=2*abs(b)*ub+2*db*ub+(box[:,1]**2)/3
    lam,h=model.quartic,model.mixed
    gz=abs(h*(d.p.z+y))
    k=2*lam*(da+dbb)+gz*uy+h*dy*uy+h*box[:,2]**2/6
    xy=dx*uy+dy*ux+box[:,0]*box[:,2]/3
    by=db*uy+dy*ub+box[:,1]*box[:,2]/3
    sq=np.sqrt(2)
    inc=np.array([k+4*lam*da,4*lam*(abs(f+x)*ub+abs(b)*ux+dx*ub+db*ux+box[:,0]*box[:,1]/3),
       sq*(gz*ux+h*abs(f+x)*uy+h*xy),k+4*lam*dbb,
       sq*(gz*ub+h*abs(b)*uy+h*by),h*(da+dbb)])
    base=ext.mixed_radius(C,W)
    def norm(M):
        M=d.blocks(M)
        return M.sum(axis=2).max(axis=1)
    g=abs(model.trilinear)/np.sqrt(3)
    ref=norm(base)+2*g*np.linalg.norm(W*units,axis=1)
    non=norm(inc)+g*tube
    full=norm(base+inc)+g*(2*np.linalg.norm(W*units,axis=1)+tube)
    return ref,non,full

def observation(step,march,table):
    bank=banks()
    init,advance0=cont.solve,d.Comparison.advance
    old_cells,old_eval=ext.cells,ext.evaluate_dual
    mem={}
    data={}
    chosen=[]
    def probe_eval(W,b,c,u,t):
        value,margin=old_eval(W,b,c,u,t)
        chosen.append((t.copy(), (t@b)/(value*value) if value else 0.,margin))
        return value,margin
    def cells(ref,radii,cr):
        value=old_cells(ref,radii,cr)
        mem["ref"],mem["radii"],mem["cell"] = ref,radii.copy(),value
        return value
    def solve(*args,**kwargs):
        old_obs=kwargs["budget_observer"]
        def observe(state,best,rem,jump,op,row,cr,ok):
            old_obs(state,best,rem,jump,op,row,cr,ok)
            j=len(state.rows)-1
            if j<START:return
            # Old joint result selected for this candidate. All original
            # candidates ran untouched; only observer code calls extra duals.
            ref,radii,(w,(_, (gain,local)))=(mem[k] for k in ("ref","radii","cell"))
            x=np.array(state.rows[-1]["volumen"]); e=np.array(state.rows[-1]["energia"])
            m=ref.m
            upper=np.repeat(radii,np.diff(d.indices))
            uniform=upper.copy()
            for b in BANDS:
                upper[d.bands[b]]=np.minimum(upper[d.bands[b]],env(bank,b,x,e))
            box=np.broadcast_to(upper[:,None],(len(upper),3))
            broad=np.broadcast_to(uniform[:,None],box.shape)
            rt,nt,full=split(m,broad,uniform,ref.units)
            rt2,nt2,full2=split(m,box,upper,ref.units)
            np.testing.assert_array_equal(rt,rt2)
            outer=slice(d.bands[3].start,None)
            # Cross-check polynomial expansion at original radii plus safe
            # outward margins; preserve r<60 exactly.
            prod=ext.split_gain(m.centre,m.width,broad,uniform,ref.units)
            np.testing.assert_allclose(full,prod,rtol=4e-11,atol=0.)
            assert np.all(full2[outer]<=full[outer]*(1+2e-12))
            newgain=gain.copy(); newlocal=local.copy()
            newgain[outer]=np.minimum(gain[outer],full2[outer]*(1+4e-11))
            newlocal[outer]=np.minimum(local[outer],newgain[outer]*d.o.sw[outer]*upper[outer]*(1+4e-12))
            rows=[]
            prev=state.feedback_terms
            for k in (2,3):
                xv,saved=state.fb_captures[k]
                chosen.clear()
                olddual,_=ext.joint(w,(gain,local),xv)
                tdual,level=ext.p.threshold(rem,state.mask,xv)
                np.testing.assert_array_equal(np.minimum(olddual,tdual),saved)
                assert len(chosen)==2
                detail=[dict(pesos=normal.tolist(),aporte_normas=float(frac),margen=margin) for normal,frac,margin in chosen]
                global_=max(rem)*xv
                mask=np.linalg.norm(state.mask*(rem*xv),axis=1)
                terms=np.stack([global_,mask,prev["celular"],tdual,olddual])
                before=terms.min(axis=0)
                if k==3:np.testing.assert_array_equal(before,prev["aplicada"])
                refined,_=ext.joint(w,(newgain,newlocal),xv)
                after=np.minimum(before,refined)
                rows.append(dict(Xiter=xv.tolist(),antes=before[3:].tolist(),despues=after[3:].tolist(),
                    rama=terms.argmin(axis=0)[3:].tolist(),nivel=level[3:].tolist(),dual=detail))
            def ratios(a,b):
                return [float(np.max(a[d.bands[i]]/np.maximum(b[d.bands[i]],1e-300))) for i in BANDS]
            data[j]=dict(t=row["t"],salto=jump,iteraciones=rows,
                radio_max=[float(max(upper[d.bands[i]])) for i in BANDS],
                fraccion_radio_mediana=[float(np.median(upper[d.bands[i]]/radii[i])) for i in BANDS],
                max_ratio_gain=ratios(newgain,gain),max_ratio_celda=ratios(newlocal,local),
                fraccion_temporal_max=ratios(rt,rt+nt),fraccion_incremento_max=ratios(nt,rt+nt))
        kwargs["budget_observer"]=observe
        return init(*args,**kwargs)
    cont.solve,ext.cells,ext.evaluate_dual=solve,cells,probe_eval
    try: replay=v.run(step,march,table,1.)
    finally: cont.solve,ext.cells,ext.evaluate_dual=init,old_cells,old_eval
    assert replay==BASE and list(data)==list(range(START,N))
    history=BASE["presupuestos"]
    end=history[-1]
    x,e=np.array(end["X"]),np.array(end["E"])
    shapes,rates=d.geometry(); _,_,S,q=d.floor_operator()
    c=d.Comparison("firmado",shapes,rates,S,q)
    hops=np.array([z["salto"] for z in history[-32:]])
    mult=np.r_[np.cumprod(hops[:0:-1])[::-1],1.][:,None]
    KE,KK=c.E[:32,3:][::-1],c.K[:32,3:][::-1]
    before=np.asarray([[z["antes"] for z in y["iteraciones"]] for y in data.values()])
    after=np.asarray([[z["despues"] for z in y["iteraciones"]] for y in data.values()])
    np.testing.assert_array_equal(before[:,1,:],np.array([z["aplicada"][3:] for z in history[-32:]]))
    Dx=(KK*mult*(before[:,1]-after[:,1]));Dx[-1]=KK[-1]*(before[-1,0]-after[-1,0])
    De=KE*mult*(before[:,1]-after[:,1])
    branches=np.asarray([y["iteraciones"][1]["rama"] for y in data.values()])
    component=np.stack([(KE*mult*before[:,1]*(branches==i)).sum(axis=0) for i in range(5)])
    projected_x=x.copy();projected_e=e.copy()
    projected_x[3:]-=Dx.sum(axis=0); projected_e[3:]-=De.sum(axis=0)
    initial=[float(max(env(bank,i,x,e))) for i in BANDS]
    afterp=[float(max(env(bank,i,projected_x,projected_e))) for i in BANDS]
    metric.close(initial[-1],audit["conversion"]["piso_0189"]["cota"][0])
    return dict(frontera=BASE["prefijo"],original=BASE["ultima"]["punto"],
       ramas=["global","mascara","celular","umbral","dual"],aporte_E_32_por_rama=component.tolist(),
       filas=list(data.values()),caja_fija=dict(delta_X=Dx.sum(axis=0).tolist(),delta_E=De.sum(axis=0).tolist(),
           E_resto_reciente=(KE*mult*before[:,1]).sum(axis=0).tolist(),
           punto_antes=initial,punto_despues=afterp,cierra=bool(max(afterp)<=d.tube)))

if __name__=="__main__":
    cont.main(observation,HERE/"resultado.json")
