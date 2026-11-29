"""Apply verified point caps using an unmodified preliminary causal comparison."""
import json
import numpy as np
import medir_cajas_locales as p

v,d,cont,ext = p.v,p.d,p.cont,p.ext
BANDS=p.BANDS
START=p.START

def study(step,march,table,preserve_prefix=True):
    a0,solve0,c0,s0=d.Comparison.advance,cont.solve,ext.cells,d.sources
    bank=p.banks()
    V,S,_,_=d.floor_operator()
    sl=d.bands[4]
    assert np.all(S[sl]==0)
    check={}
    trace=[]
    provisional={}
    def sources(*args,**kw):
        for j,z in enumerate(s0(*args,**kw)):
            if j>=START:
                J=d.blocks(z[3])[sl]
                H=V[sl]+J
                e=np.eye(3)
                sz=(abs(V[sl])+abs(J)).sum(axis=2).max(axis=1)
                A=H-(.189+1e-10*(1+sz))[:,None,None]*e
                L=np.linalg.cholesky(A)
                norms=(abs(L)@abs(L.transpose(0,2,1))).sum(axis=2).max(axis=1)
                res=abs(L@L.transpose(0,2,1)-A).sum(axis=2).max(axis=1)
                margin=1e-10*(1+sz)-res-2e-12*(1+sz+norms)
                assert np.all(margin>0)
                check[j]=float(margin.min())
            yield z
    def advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
        a0(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=shift_cap,feedback_cap=feedback_cap)
        j=len(self.rows)-1
        if j>=START and shift_cap is not None and feedback_cap is None:
            provisional[j]=(np.array(self.rows[-1]["volumen"]),np.array(self.rows[-1]["energia"]))
    def cells(ref,radii,cr):
        w,(ordinary,(gain,local))=c0(ref,radii,cr)
        j=next(reversed(provisional))
        assert len(provisional)==1
        assert j in provisional and check[j]>0
        x,e=provisional.pop(j)
        cap=np.repeat(radii,np.diff(d.indices))
        for b in BANDS:
            z=d.bands[b]
            cap[z]=np.minimum(cap[z],p.env(bank,b,x,e))
        old=cap.copy()
        _,_,fg=p.split(ref.m,np.broadcast_to(cap[:,None],(d.g.n,3)),cap,ref.units)
        exterior=slice(d.bands[3].start,None)
        gain=gain.copy()
        local=local.copy()
        gain[exterior]=np.minimum(gain[exterior],fg[exterior]*(1+4e-11))
        local[exterior]=np.minimum(local[exterior],gain[exterior]*d.o.sw[exterior]*cap[exterior]*(1+4e-12))
        trace.append(dict(j=j,radios=radii.tolist(),cap_mediana=[float(np.median(old[d.bands[b]])) for b in BANDS]))
        return w,(ordinary,(gain,local))
    def solve(*args,**kw):
        p0=kw["point_refiner"]
        def point(j,radius,entry,current,state,pt):
            pt=p0(j,radius,entry,current,state,pt)
            if j>=START:
                assert check[j]>0
                pt[4]=min(pt[4],max(p.env(bank,4,current["volumen"],current["energia"])))
            return pt
        kw["point_refiner"]=point
        return solve0(*args,**kw)
    def condition_cells(ref,radii,cr):
        if not provisional:
            return c0(ref,radii,cr)
        return cells(ref,radii,cr)
    d.Comparison.advance,cont.solve,ext.cells,d.sources=advance,solve,condition_cells,sources
    try:
        replay=v.run(step,march,table,1.)
    finally:
        d.Comparison.advance,cont.solve,ext.cells,d.sources=a0,solve0,c0,s0
    if preserve_prefix:
        assert replay["filas"][:START]==p.BASE["filas"][:START]
    assert not provisional
    assert float(replay["prefijo"])>=p.BASE["prefijo"]
    return dict(prefijo=replay["prefijo"],ultima=replay["ultima"],filas=replay["filas"][START:],
        presupuestos=[z for z in replay["presupuestos"] if z["j"]>=START],activacion=(START+1)*d.h,
        candidatos=trace,margen_piso={str(j):a for j,a in check.items()})

if __name__=="__main__":
    data=json.loads((p.HERE/"resultado.json").read_text())
    assert data["caja_fija"]["cierra"]
    cont.main(study,p.HERE/"causal.json")
