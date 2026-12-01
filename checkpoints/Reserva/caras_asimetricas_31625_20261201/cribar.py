"""Frozen face transport comparison with asymmetric profiles and separate sources."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"sx_gram_31625_20261201"
SHA="c0d2c97b7123ce22c4ecdadcafee788501302da6ff31e609379a829ec00893df"
SCRIPT="eb26985cfe52aa4f349f5c4fddfc9ed17e882b00e5db54fdd91214dba5666bb9"
PARENT=HERE.parent/"doble_causal_315_20261130"
ACTUAL="ad4c1010ce136005059d020d82033e98afacb375b312caf2aabfbcc3c997d3d8"
PAIRS=((.25,.305),(.22,.26),(.20,.24))
J=252

def load():
    spec=spec_from_file_location("gram_publicado",PREV/"cribar.py")
    m=module_from_spec(spec);spec.loader.exec_module(m);return m

def replace(t,a,b):
    assert t.count(a)==1,a
    return t.replace(a,b)

def compare(step,march,table):
    m=load()
    p=PREV/"cribar.py"; t=p.read_text()
    assert hashlib.sha256(t.encode()).hexdigest()==SCRIPT
    traj=m.triple.build()["packet"](PARENT,ACTUAL)
    archived=json.loads(traj)["transporte025"]
    tr=archived["filas"]
    profiles=[]; hist={}; caps_source={}
    def geometry(d,face,control,l,r):
        y=d.g.r; shapes,_=d.geometry()
        sign=d.floor_operator()[1]
        support=np.flatnonzero(np.any(sign!=0,axis=(1,2)))
        def weight(a,b):
            w=np.exp(-a*np.maximum(l-y,0.)-b*np.maximum(y-r,0.))
            return w,face.rate(w)*face.P
        base,rate0=weight(.25,.25)
        np.testing.assert_array_equal(control,np.sqrt(base))
        assert rate0==archived["tasa"]
        for a,b in PAIRS:
            w,rate=weight(a,b); ws,rate_s=weight(a,a)
            assert np.all(w<=ws) and np.array_equal(w[support],ws[support]) and rate==rate_s
            assert np.all(w[(y>=l)&(y<=r)]==1)
            root=np.sqrt(w)
            if a==.25:
                assert rate==rate0 and np.array_equal(root[support],control[support])
            masks=np.array([max(root[q]) for q in d.bands])*face.P
            profiles.append(dict(perfil=[a,b],w=w,f=root,rate=rate,
                masks=masks,ratio=float(max(root/shapes[1]))*face.P,
                weight_ratio=float(max(root[support]/control[support]))*face.P,
                ratio_fb=float(max(root/control))*face.P,
                cache=None))
    def capture_gram(d,face,cv,j):
        caps_source.update(j=j,ids=[])
        for q in profiles:
            if q["perfil"][0]==.25:
                caps_source["ids"].append(None)
                continue
            if q["cache"] is None:q["cache"],q["gram"]=m.assemble(d,face,q["f"])
            value,test=q["cache"](*cv)
            assert value>=test
            caps_source["ids"].append(float(value*face.P))
    def record(loc,d,m0):
        j=loc["j"]; z=loc["z"];face=m0.variant.face; W=z["W"]
        mem=z["mem"]; X=z["X"];prev=tr[j]["fuentes"]
        values=[]
        for i,q in enumerate(profiles):
            F=float(np.linalg.norm(q["f"]*z["best"]))*face.P
            # Two old certified bounds converted by pointwise domination,
            # plus a replayed dual on the new objective when the pair exists.
            fb=min(float(np.linalg.norm(q["masks"]*mem["rem"]*X)),float(z["cur"]["fuerza_resto"][1]*q["ratio"]))
            margin=None
            if z["pair"] is not None:
                c=q["w"]*z["gain"]**2;u=z["u"]; b0=X**2
                keep=(c>0)&(u>0)
                if np.any(keep):
                    WW=W[:,keep];c=c[keep];u=u[keep]
                    div=np.maximum(b0,1e-300);obj=c*u;norm=obj.max()
                    lp=linprog(-obj/norm,A_ub=(WW*u)/div[:,None],b_ub=np.ones(len(b0)),bounds=(0.,1.),method="highs")
                    if lp.success:
                        lam=np.maximum(0.,-lp.ineqlin.marginals)*(norm/div)
                        fit,margin=m0.variant.ext.evaluate_dual(WW,b0,c,u,lam)
                        assert np.isfinite(fit) and fit>=0 and margin>=0.
                        fb=min(fb,fit)
            if q["perfil"][0]==.25:
                # Identity on support permits the existing cap exactly.
                sx=float(prev[2])
                # Entire new weight is no larger. Right-tail tightening
                # preserves all previously certified FB bounds by monotonicity.
                fb=min(prev[1],fb)
                F=min(prev[0],F)
            else:
                sx=float(prev[2]*q["weight_ratio"])
                fb=min(fb,prev[1]*q["ratio_fb"])
            if j>=157:
                assert caps_source["j"]==j
                val=caps_source["ids"][i]
                if val is not None:sx=min(sx,val)
            values.append(dict(fuentes=[F,float(fb),sx,*prev[3:]],margen_FB=margin))
        hist[j]=values
    extra={}
    def measure(f,base,mm,xx,radios,entry,orig):
        assert list(hist)==list(range(J+1))
        oldE=f["energy"]; D,E,Z,F,NL=(np.asarray([q[k] for q in f["rows"]]) for k in ("D","I","Z","F","NL"))
        K=f["K"]; caps=f["caps"]; face=f["face"]; onset=f["onset"]; gamma=f["gamma"]; cost=f["cost"]
        _,reduced_FB=f["head_at"](185)
        pad=face.P
        d=f["d"] if "d" in f else m.triple.build()["d"]
        Z0=np.asarray([q["fuentes"] for q in tr])
        baseGram=Z0.copy()
        for j,q in orig.items():baseGram[j,2]=min(q["anterior"],q["candidata"])
        ds=K@(Z0[:,2]-baseGram[:,2])
        v=f["faces"].copy()
        v[onset:]=np.minimum(caps[onset:],(oldE-reduced_FB-ds)[onset:]*gamma*pad)
        baseline=cost(v)
        np.testing.assert_allclose(baseline,1.0299583989424354e-4,rtol=4e-14)
        jump=np.asarray([q["salto"] for q in tr])
        def kernel(rate):
            g=d.causal.gains(rate,np.arange(J+1))[1]*pad
            out=np.zeros_like(K)
            for j in range(J+1):
                out[j,:j+1]=g[:j+1][::-1]*np.r_[np.cumprod(jump[j:0:-1])[::-1],1.]
            return out
        np.testing.assert_array_equal(kernel(archived["tasa"]),K)
        out=[]
        for i,q in enumerate(profiles):
            cand=np.array([rows[i]["fuentes"] for rows in hist.values()])
            for j,b in orig.items():
                # Same-support profile inherits the prior signed Gram.
                if q["perfil"][0]==.25:cand[j,2]=min(cand[j,2],b["candidata"])
            if i==0:
                changed=f["cut"]
                cand[:,1]=np.minimum(cand[:,1],np.maximum(0.,Z0[:,1]-changed))
            H=kernel(q["rate"])
            by=[]
            for w in (32,64,96,253):
                energy=H@cand.sum(axis=1)
                vv=v.copy()
                t0=max(onset,J+1-w)
                vv[t0:]=np.minimum(v[t0:],energy[t0:]*gamma*pad)
                z=base.copy();z[[0,3,4]]=cost(vv),mm["cota"],xx["cota"]
                gaps=radios-np.maximum(z,entry)
                by.append(dict(ventana=w,punto=z.tolist(),margen=gaps.tolist(),pasa=bool(np.all(gaps>=0)),
                               mejora_caras=int(np.sum(vv<v)),cara=float(vv[-1])))
            assert np.all(np.isfinite(cand)) and np.all(cand>=0.)
            out.append(dict(perfil=q["perfil"],tasa=q["rate"],gram=q.get("gram"),control_Sx_mismo=(i==0),
                            integral=(H[-1]@cand).tolist(),pruebas=by))
        # Sensitivities use the exact already reconstructed D/readout.
        if f["rows"]:
            rep=f["rows"][-1]
            sens=[dict(reduccion=amt,punto=cost(np.r_[v[:onset],v[onset:]*(1-amt)])) for amt in (0.,.01,.02,.04,.08)]
            extra.update(dependencia=sens,componentes_finales=rep)
        extra.update(perfiles=out,mejor_previo=baseline,cara_previa=float(v[-1]))
    t=replace(t,'        def observe_cap(self,j,radii,row,cr):',
      '        new_geometry(d,face,root,l,r)\n        def observe_cap(self,j,radii,row,cr):')
    t=replace(t,'                np.testing.assert_array_equal(trial["w"],face.core.w)',
      '                np.testing.assert_array_equal(trial["w"],face.core.w)\n                new_cap(d,face,val,j)')
    t=replace(t,'                if j<BEGIN or j>J:return',
      '                if j>J:return\n                new_record(loc,d,m)\n                if j<BEGIN:return')
    t=replace(t,'    print("Gram firmado",info,"ensayos",opts,flush=True)',
      '    measure(frozen,base,middle,outer,radios,entry,direct)\n    print("Gram firmado",info,"ensayos",opts,flush=True)')
    sc=dict(vars(m),__name__="pesos_asimetricos",__file__=str(HERE/"cribar.py"),
           new_geometry=geometry,new_cap=capture_gram,new_record=record,measure=measure)
    exec(compile(t,str(p),"exec"),sc)
    r=sc["study"](step,march,table)
    raw=(json.dumps(r,separators=(",",":"),allow_nan=False)+"\n").encode()
    assert hashlib.sha256(raw).hexdigest()==SHA
    print("Transporte:",extra["perfiles"],flush=True)
    return dict(control_sha256=SHA,filas=r["filas"],prefijo=r["prefijo"],selector=r["selector"],**extra,
                emisiones=hist)

if __name__=="__main__":
    load().orig_build()["m"].m.cont.main(compare,HERE/"resultado.json")
