"""Joint fixed-history screen at the first rejected s=31.5 row."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import hashlib,sys
HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"doble_3125_20261130"/"cribar.py"
BASE_SHA="87058ac3845af6a939aa6ce48bd4db7378891aa502637b64464f3e0746cfb236"
SCRIPT_SHA="ef4bfbd97d9ab3b22348e0fc98657b5db2fa5f71bcc8835ff5aef4e499fbf350"
EARLIEST=185
def replace(t,a,b):
    assert t.count(a)==1,a
    return t.replace(a,b)
def build():
    text=PRIOR.read_text()
    assert hashlib.sha256(text.encode()).hexdigest()==SCRIPT_SHA
    text=replace(text,'PARENT=HERE.parent/"fb_causal_31125_20261130"','PARENT=HERE.parent/"doble_causal_31375_20261130"')
    text=replace(text,'14130ad73c759d08268dadfc007d28bfe17a458ae4f5a34c673ab5373d7619ce',BASE_SHA)
    text=replace(text,'J=249','J=251')
    text=replace(text,'c["prefijo"]==31.125','c["prefijo"]==31.375')
    text=replace(text,'(241,237,233,229,225,221,217)','(229,225,221,217,213,209,205,201,197,193,189,185)')
    text=replace(text,'    env=np.minimum(env_old,old_form)',
        '    c8,margin8=coeff(3,80,0.,8.)\n'
        '    c256,margin256=coeff(3,80,0.,256.)\n'
        '    assert raw["alpha_E2"]==256. and raw["margen_FV_E2"]==margin256\n'
        '    grid8=c8*float(np.sqrt(E3**2+8*np.longdouble(E2)**2))*middle.P\n'
        '    grid256=c256*float(np.sqrt(E3**2+256*np.longdouble(E2)**2))*middle.P\n'
        '    env=np.minimum.reduce([env_old,old_form,grid8,grid256])')
    text=replace(text,'if n==80 and alpha==1.:continue','if n==80 and alpha in (1.,8.,256.):continue')
    text=replace(text,'margen_FV=margin0),','margen_FV=min(margin0,margin8,margin256)),')
    text=replace(text,'    try:rep=base.study(step,march,table)\n    finally:cls.refine,cls.trial=r0,t0',
        '    extra={}\n'
        '    profiler=collector(extra,m)\n'
        '    prior_prof=sys.getprofile()\n'
        '    sys.setprofile(profiler)\n'
        '    try:rep=base.study(step,march,table)\n'
        '    finally:\n'
        '        sys.setprofile(prior_prof)\n'
        '        cls.refine,cls.trial=r0,t0')
    text=replace(text,'    assert np.any(cut>0)',
        '    assert list(extra)==list(range(185,217))\n'
        '    for j,p in extra.items():\n'
        '        a.same(p["anterior"],tr[j]["fuentes"][1])\n'
        '        cut[j]=max(0.,p["anterior"]-p["cota"]) if p["cota"] is not None else 0.\n'
        '    assert np.any(cut>0)')
    text=replace(text,'                recortes_FB=cut.tolist())',
        '                recortes_FB=cut.tolist(),certificados_previos=extra,\n'
        '                fuentes_ponderadas=source_screen(tr,K,energy,head_at,cost,faces,caps,onset,gamma,face.P,target[0]))')
    ns=dict(__name__="cribado_315",__file__=__file__,sys=sys,collector=collector,source_screen=source_screen)
    exec(compile(text,str(PRIOR),"exec"),ns)
    return ns

def collector(data,m):
    import numpy as np
    from scipy.optimize import linprog
    path=str(HERE.parent/"caras_025_causal_20261130"/"marchar.py")
    def profile(frame,event,result):
        if event!="return" or frame.f_code.co_name!="propose" or frame.f_code.co_filename!=path:return
        loc=frame.f_locals; j=loc["j"]
        if not EARLIEST<=j<217 or "terms" not in loc:return
        z=loc["z"];prev=float(loc["terms"][1])
        if z["pair"] is None:
            data[j]=dict(anterior=prev,cota=None,margen=None)
            return
        W=z["W"];b=z["X"]**2;c=loc["w"]*z["gain"]**2;u=z["u"]
        ids=(c>0)&(u>0)
        if not ids.any():
            data[j]=dict(anterior=prev,cota=0.,margen=0.)
            return
        W,c,u=W[:,ids],c[ids],u[ids]
        div=np.maximum(b,1e-300);obj=c*u;scale=obj.max()
        fit=linprog(-obj/scale,A_ub=(W*u)/div[:,None],b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
        if not fit.success:
            data[j]=dict(anterior=prev,cota=None,margen=None);return
        lam=np.maximum(0.,-fit.ineqlin.marginals)*(scale/div)
        value,margin=m.variant.ext.evaluate_dual(W,b,c,u,lam)
        assert np.isfinite(value) and value>=0 and margin>=0
        data[j]=dict(anterior=prev,cota=value,margen=margin,multiplicadores=lam.tolist())
    return profile

def source_screen(tr,K,E,head_at,cost,faces,caps,on,gamma,pad,target):
    import numpy as np
    total=np.asarray([t["fuentes"] for t in tr])
    values={}
    for n in (8,16,32,64,96):
        table=K[:,-n:]@total[-n:]
        records={}
        for first in (229,217,185):
            y,extra=head_at(first)
            src=table[:,2]
            def get(w):
                f=y.copy()
                f[on:]=np.minimum(caps[on:],(E[on:]-extra[on:]-w*src[on:])*gamma*pad)
                return cost(f)
            now,end=get(0.),get(1.)
            q=None
            if now<=target:q=0.
            elif end<=target:
                a,b=0.,1.
                for _ in range(53):
                    mid=(a+b)/2
                    if get(mid)>target:a=mid
                    else:b=mid
                q=b
            records[first]=dict(control=now,anulando_Sx=end,fraccion_Sx_necesaria=q)
        values[n]=dict(por_fuente=table[-1].tolist(),sensibilidad=records)
    return dict(energia=float(E[-1]),proporcion=((K[-1]@total)/E[-1]).tolist(),ventanas=values)

if __name__=="__main__":
    ns=build()
    ns["m"].m.cont.main(ns["study"],HERE/"resultado.json")
