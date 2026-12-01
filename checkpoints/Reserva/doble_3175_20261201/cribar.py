"""Joint observational screen at the new first rejected slab, without changing the selector."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from scipy.optimize import linprog
import hashlib,json,sys
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"doble_3125_20261130"/"cribar.py"
BASE=HERE.parent/"caras_causal_31625_20261201"
SHA="1f2d274f3052b58cf11c45d90621583c3c05f6169542b2d9161d946bbc900a85"
J=253
def load(name,path):
    sp=spec_from_file_location(name,path);m=module_from_spec(sp);sp.loader.exec_module(m);return m
latest=load("causal_31625_publicada",BASE/"marchar.py")
m,d=latest.m,latest.d

def replace(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

def work(step,march,table):
    external={}
    face=m.variant.face
    _,_,_,bk=face.prepare(None)
    r=d.g.r; l,h=r[bk[0]["plateau"]]
    w=np.exp(-.25*np.maximum(l-r,0.)-.305*np.maximum(r-h,0.))
    guard=m.P
    def observe(frame,event,arg):
        if event!="return" or frame.f_code.co_name!="propose":return
        expected=HERE.parent/"exterior_31_causal_20261130"/"marchar.py"
        if frame.f_code.co_filename!=str(expected):return
        z=frame.f_locals.get("z",{});j=z.get("j")
        if j is None or j<J+1-96 or z.get("pair") is None:return
        ext=z["extension_outer"]
        if j<ext.first:return
        assert ext.checked[j]>0.
        loc=np.stack([v["w"] for v in z["models"]])
        outer=loc.copy();outer[:,:ext.o]=0.
        W=np.vstack([z["W"],outer,loc*ext.floor])
        b=np.r_[z["X"]**2,guard*z["first"]**2/.189,guard*np.asarray(z["mem"]["energias"])**2]
        u=z["u"];c=w*z["gain"]**2
        hit=(u>0)&(c>0.)
        if not np.any(hit):
            external[j]=dict(cota=0.,margen=0.);return
        W,c,u=W[:,hit],c[hit],u[hit]
        div=np.maximum(b,1e-300);obj=c*u;scale=obj.max()
        fit=linprog(-obj/scale,A_ub=(W*u)/div[:,None],b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
        if not fit.success:return
        lam=np.maximum(0.,-fit.ineqlin.marginals)*(scale/div)
        val,margin=m.variant.ext.evaluate_dual(W,b,c,u,lam)
        assert val>=0 and np.isfinite(val) and margin>=0
        external[j]=dict(cota=float(val),margen=float(margin),restricciones=len(b),multiplicadores=lam.tolist())
    def finish(f):
        t=f["t"];a=f["a"];tr=f["tr"];frames=f["rows"];faces=f["faces"]
        K,E,cost,radios=(f[k] for k in ("K","energy","cost","target"))
        point=f["original"];entry=np.array(f["f"]["entrada"]);d=f["d"];mod=f["m"]
        start=t["activacion"];gamma=f["c"]["rechazo"]["detalle"]["caras"][2]
        base_src=np.array([q["fuentes"] for q in tr])
        np.testing.assert_allclose(K@base_src.sum(axis=1),E,rtol=3e-13,atol=1e-25)
        caps=np.array([q.get("cara_control",faces[j]) for j,q in enumerate(tr)])
        a.same(np.minimum(caps[start:],E[start:]*gamma*face.P),faces[start:])
        def replay(delta):
            v=faces.copy()
            v[start:]=np.minimum(caps[start:],(E-delta)[start:]*gamma*face.P)
            return cost(v)
        cut=np.zeros(J+1)
        for j,q in external.items():cut[j]=max(0.,base_src[j,1]-q["cota"])
        nuclear=[]
        sens=[]
        for window in (16,32,64,96):
            mask=np.arange(J+1)>=J+1-window
            delta=K@np.where(mask,cut,0.)
            val=replay(delta)
            nuclear.append(dict(ventana=window,cota=val,recorte=float(delta[-1]),emisiones=int(np.count_nonzero(cut[mask])),pasa=bool(val<=radios[0])))
            def need(delta,fn):
                if fn(delta)>radios[0]:return None
                l,h=0.,1.
                for _ in range(53):
                    q=(l+h)/2
                    if fn(q*delta)>radios[0]:l=q
                    else:h=q
                return h
            left=max(start,J+1-window)
            def direct(y):
                v=faces.copy();v[left:]-=y
                return cost(v)
            h0=np.zeros_like(faces);h0[left:]=faces[left:]
            sx=K@np.where(mask,base_src[:,2],0.)
            fb=K@np.where(mask,base_src[:,1],0.)
            sens.append(dict(ventana=window,caras=need(h0[left:],direct),Sx=need(sx,replay),
                            FB=need(fb,replay),FB_y_Sx=need(fb+sx,replay)))
        # Reconstruct the pointwise middle envelope before trying new forms.
        middle=f["middle"]
        raw=f["arc"]["seguimiento"][str(J)]
        e2,e3,x,e4=map(np.longdouble,(raw["E2"],raw["E3"],raw["X3"],raw["E4_provisional"]))
        ext=mod.Extended()
        old=(ext.cf*np.asarray(np.sqrt(e3**2+ext.params[:,1]*x**2+ext.params[:,2]*e4**2),float)[:,None]*middle.P).min(axis=0)
        coef=middle.joint_forms()
        def calc(n,k,lam):
            c,g=coef(3,n,lam,k)
            assert g>0.
            return c*float(np.sqrt(e3**2+np.longdouble(k)*e2**2+np.longdouble(lam)*x**2))*middle.P,g
        env=np.minimum.reduce([old,*[calc(80,i,0.)[0] for i in (1.,8.,256.,1024.,16384.)]])
        r=d.g.r[d.bands[3]]
        assert float(env.max())==point[3] and r[env.argmax()]==raw["r"]
        tests=[]
        for n in (80,160,320):
            for k in (32768.,65536.,131072.,262144.,1048576.):
                for lam in (0.,.001,.01,.1):
                    c,g=calc(n,k,lam)
                    v=np.minimum(env,c);i=int(v.argmax())
                    tests.append(dict(collar=n,alpha=k,lam=lam,cota=float(v[i]),margen_LDL=g,r=float(r[i]),pasa=bool(v[i]<=radios[3])))
        n=min(nuclear,key=lambda z:z["cota"])
        x0=min(tests,key=lambda z:z["cota"])
        p=point.copy();p[[0,3]]=n["cota"],x0["cota"]
        gaps=radios-np.maximum(p,entry)
        return dict(control_sha256=SHA,prefijo=f["c"]["prefijo"],filas=len(frames),selector=f["f"],
          presupuesto_nuclear=frames[-1],fraccion_fuentes=(K[-1]@base_src/E[-1]).tolist(),sensibilidad=sens,
          certificados_FB=external,nuclear=nuclear,formas_medias=tests,mejor=dict(nucleo=n,media=x0,
             puntos=p.tolist(),margenes=gaps.tolist(),pasa=bool(np.all(gaps>=0.))))
    text=PRIOR.read_text()
    text=replace(text,'PARENT=HERE.parent/"fb_causal_31125_20261130"','PARENT=HERE.parent/"caras_causal_31625_20261201"')
    text=replace(text,'14130ad73c759d08268dadfc007d28bfe17a458ae4f5a34c673ab5373d7619ce',SHA)
    text=replace(text,'J=249','J=253')
    text=replace(text,'c["prefijo"]==31.125','c["prefijo"]==31.625')
    text=replace(text,'    start=arc["FB_causal"]["activacion"]\n    t=arc["transporte025"]; tr=t["filas"]; jcore={}',
                       '    t=arc["ajuste_asimetrico"]; tr=t["filas"]; jcore={}')
    text=replace(text,'    try:rep=base.study(step,march,table)\n    finally:cls.refine,cls.trial=r0,t0',
      '''    previous=sys.getprofile()
    sys.setprofile(observe)
    try:rep=base.study(step,march,table)
    finally:
        sys.setprofile(previous)
        cls.refine,cls.trial=r0,t0''')
    text=text[:text.index('    caps=np.array([q.get("cara_original"')]+'    return finish({**globals(),**locals()})\n'
    ns=dict(__name__="dual_medio",__file__=__file__,sys=sys,observe=observe,finish=finish)
    exec(compile(text,str(PRIOR),"exec"),ns)
    assert ns["m"].variant.face is face
    out=ns["study"](step,march,table)
    print(out["mejor"],out["sensibilidad"],flush=True)
    return out

if __name__=="__main__":
    m.m.cont.main(work,HERE/"resultado.json")
