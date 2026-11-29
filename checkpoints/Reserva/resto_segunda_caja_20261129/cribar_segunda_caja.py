"""Frozen input/radii: second intersection versus earlier first intersection."""
from pathlib import Path
import gzip,json,sys
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"resto_cajas_locales_20261129"))
import marchar_cajas_locales as m
p,d,ext,cont=m.p,m.d,m.ext,m.cont
with gzip.open(p.HERE/"causal.json.gz","rt") as f:
    BASE=json.load(f)
N=BASE["presupuestos"][-1]["j"]+1
BANDS=p.BANDS
START=N-32

def box_caps(bank,ref,radii,gain,local,x,e):
    cap=np.repeat(radii,np.diff(d.indices))
    for b in BANDS:
        sl=d.bands[b]
        cap[sl]=np.minimum(cap[sl],p.env(bank,b,x,e))
    _,_,fg=p.split(ref.m,np.broadcast_to(cap[:,None],(d.g.n,3)),cap,ref.units)
    outer=slice(d.bands[3].start,None)
    G,L=gain.copy(),local.copy()
    G[outer]=np.minimum(G[outer],fg[outer]*(1+4e-11))
    L[outer]=np.minimum(L[outer],G[outer]*d.o.sw[outer]*cap[outer]*(1+4e-12))
    return G,L

def study(step,march,table):
    bank=p.banks()
    solve0,cell0,joint0=cont.solve,ext.cells,ext.joint
    mem={}; observed={}
    def cell(ref,radii,cr):
        mem.update(ref=ref,radii=radii.copy())
        return cell0(ref,radii,cr)
    def joint(w,data,x):
        mem.update(w=w,pair=data)
        return joint0(w,data,x)
    def solve(*args,**kw):
        ob0=kw["budget_observer"]
        def obs(st,best,rem,jump,op,row,cr,ok):
            ob0(st,best,rem,jump,op,row,cr,ok)
            j=len(st.rows)-1
            if j<ext.FIRST or m.START<=j<START:return
            assert j<N
            old=mem["pair"]
            ref,radii,w=[mem[k] for k in ("ref","radii","w")]
            r=st.rows[-1]; x,e=np.asarray(r["volumen"]),np.asarray(r["energia"])
            new=box_caps(bank,ref,radii,*old,x,e)
            data=[]
            for k in (2,3):
                a,b=st.fb_captures[k]
                raw=np.minimum.reduce([max(rem)*a,np.linalg.norm(st.mask*(rem*a),axis=1),
                    st.feedback_terms["celular"],b])
                if k==3: np.testing.assert_array_equal(raw,r["fuerza_resto"])
                target,margin=joint0(w,new,a)
                revised=np.minimum(raw,target)
                data.append([raw[3:].tolist(),revised[3:].tolist(),margin])
            observed[j]=dict(t=row["t"],j=j,salto=jump,iteraciones=data,radios=radii.tolist())
        kw["budget_observer"]=obs
        return solve0(*args,**kw)
    cont.solve,ext.cells,ext.joint=solve,cell,joint
    try: replay=m.study(step,march,table)
    finally: cont.solve,ext.cells,ext.joint=solve0,cell0,joint0
    assert replay==BASE
    j0=ext.FIRST
    hist={r["j"]:r for r in p.BASE["presupuestos"] if r["j"]<m.START}
    hist.update({r["j"]:r for r in BASE["presupuestos"]})
    assert set(hist)==set(range(j0,N))
    jumps=np.array([hist[j]["salto"] for j in range(j0,N)])
    weights=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]
    shapes,rates=d.geometry()
    _,_,s,q=d.floor_operator()
    co=d.Comparison("firmado",shapes,rates,s,q)
    x=np.asarray(hist[N-1]["X"]); e=np.asarray(hist[N-1]["E"])
    def pos(xx,ee):return [float(max(p.env(bank,b,xx,ee))) for b in BANDS]
    assert pos(x,e)[-1]==BASE["ultima"]["punto"][4]
    outputs={}
    for key,js in [("anticipar_ocho",range(j0,m.START)),("segunda_32",range(START,N)),("solo_ultima",[N-1])]:
        deltaE=np.zeros(5); deltaX=np.zeros(5); allE=np.zeros(5); allX=np.zeros(5)
        for j in js:
            r=observed[j]
            assert r["salto"]==hist[j]["salto"]
            chosen=np.asarray(r["iteraciones"][1][:2])
            pre=np.asarray(r["iteraciones"][0][:2]) if j==N-1 else chosen
            np.testing.assert_array_equal(chosen[0],hist[j]["aplicada"][3:])
            ek=weights[j-j0]*co.E[N-1-j,3:]
            xk=weights[j-j0]*co.K[N-1-j,3:]
            deltaE[3:]+=ek*(chosen[0]-chosen[1]); deltaX[3:]+=xk*(pre[0]-pre[1])
            allE[3:]+=ek*chosen[0]; allX[3:]+=xk*pre[0]
        target=None
        if pos(x-allX,e-allE)[-1]<=d.tube:
            lo,hi=0.,1.
            for _ in range(53):
                z=(lo+hi)/2
                if pos(x-z*allX,e-z*allE)[-1]>d.tube:lo=z
                else:hi=z
            target=hi
        c=pos(x-deltaX,e-deltaE)
        outputs[key]=dict(E_resto=allE[3:].tolist(),X_resto=allX[3:].tolist(),descuento_uniforme_requerido=target,
           deltaE=deltaE[3:].tolist(),deltaX=deltaX[3:].tolist(),punto=c,cierra=max(c)<=d.tube)
    return dict(control=pos(x,e),frontera=BASE["prefijo"],t=BASE["ultima"]["t"],casos=outputs,filas=list(observed.values()))

if __name__=="__main__":
    cont.main(study,HERE/"cribado.json")
