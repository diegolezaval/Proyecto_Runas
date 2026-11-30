"""Frozen test of an inner exterior collar and independent outer weights."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
AUDIT=HERE.parent/"exterior_31_20261130"
spec=spec_from_file_location("exterior_publicado",AUDIT/"auditar.py")
native=module_from_spec(spec);spec.loader.exec_module(native)
m,d,J,P=native.m,native.d,native.J,native.P
SHA="9910adff76ae01e2617d4581fb3797f0618019bd95e05c50bd37307cb643726c"
PROFILES=((206,241,.15),(206,250,.15),(206,255,.15),(216,252,.15),(229,256,.15),(237,255,.15),(240,255,.2),(244,255,.16))
ALPHAS=(16.,32.,64.,128.)
COLLAR=(.125,.25,.5,1.,2.,4.)
GUARD=m.P

def study(step,march,table):
    data=gzip.decompress(b"".join(p.read_bytes() for p in sorted(AUDIT.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(data).hexdigest()==SHA
    old=json.loads(data);end=old["fila_fija"]
    r=d.g.r;sl=d.bands[4];rx=r[sl]
    shape=d.geometry()[0]
    affected=d.floor_operator()[2].max(axis=1)>0
    models=[]
    for L,R,p in PROFILES:
        w=np.exp(-p*np.maximum.reduce([L-r,r-R,0*r]))
        root=np.sqrt(w)
        edge=d.loc.face[:-1]*np.diff(w)**2/(w[:-1]+w[1:])
        rate=float(.5*np.sqrt(max((np.r_[edge,0]+np.r_[0,edge])/(d.g.w*w)))*P)
        kern=d.causal.gains(rate,np.arange(J+1))[1]
        models.append(dict(w=w,f=root,rate=rate,kern=kern,
            ratio=float(max(root/shape[4]))*P,shift=float(max((root/shape[4])[affected]))*P,
            masks=np.array([max(root[s]) for s in d.bands])))
    traces={}; final={}
    def trace(z):
        mem=z["mem"];j=z["j"];q=z["pair"];X=z["X"];cur=z["cur"]
        ext=z["extension"]
        W=z["W"];b=X**2
        if q is not None and j>=ext.first:
            loc=np.stack([M["w"] for M in z["models"]]);outer=loc.copy()
            outer[:,:ext.o]=0.
            W=np.vstack([W,outer,loc*ext.floor]);b=np.r_[b,GUARD*z["first"]**2/.189,GUARD*np.asarray(mem["energias"])**2]
            assert ext.checked[j]>0.
        vals=[];proof=[]
        for M in models:
            fb=min(z["chosen"][0]*M["ratio"],float(np.linalg.norm(M["masks"]*mem["rem"]*X))*P)
            margin=None
            if q is not None:
                c=M["w"]*z["gain"]**2;u=z["u"];hit=(c>0)&(u>0)
                if np.any(hit):
                    A=W[:,hit];c=c[hit];u=u[hit]
                    div=np.maximum(b,1e-300);obj=c*u;scale=obj.max()
                    fit=linprog(-obj/scale,A_ub=(A*u)/div[:,None],b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
                    if fit.success:
                        lam=np.maximum(0.,-fit.ineqlin.marginals)*(scale/div)
                        f,margin=m.variant.ext.evaluate_dual(A,b,c,u,lam)
                        assert margin>=0
                        fb=min(f,fb)
            vals.append([float(np.linalg.norm(M["f"]*z["best"]))*P,fb,cur["cota_Sx"][4]*M["shift"],
                         mem["pos"],mem["vel"]])
            proof.append(margin)
        traces[j]=dict(terms=vals,margen=proof)
    def setup(f):final["shapes"]=np.asarray(f).copy()
    src=(AUDIT/"auditar.py").read_text()
    for anchor,by in [('        j=z["j"];C=z["self"]','        trace_shape(z)\n'),
                      ('    k=int(mid.argmax());active=int(f[:,k].argmin())','    save_env(f)\n')]:
        assert src.count(anchor)==1
        src=src.replace(anchor,by+anchor)
    scope=dict(vars(native),__name__="formas_exteriores_fijas",trace_shape=trace,save_env=setup)
    exec(compile(src,str(AUDIT/"auditar.py"),"exec"),scope)
    replay=scope["study"](step,march,table)
    assert (json.dumps(replay,separators=(",",":"),allow_nan=False)+"\n").encode()==data
    assert list(traces)==list(range(J+1))
    rows=np.asarray([x["terms"] for x in traces.values()])
    bm=final["shapes"]; orig=bm.min(axis=0)
    assert orig.max()==old["cota"]
    target=end["radios"][4]
    q=m.variant.q
    def summary(y):
        j=int(y.argmax())
        ids=np.flatnonzero(y>target)
        chunks=np.split(ids,np.flatnonzero(np.diff(ids)>1)+1) if len(ids) else []
        return dict(cota=float(y[j]),r=float(rx[j]),celdas=len(ids),
                    bloques=[[float(rx[a[0]]),float(rx[a[-1]]),len(a),float(y[a].max())] for a in chunks],
                    pasaria=bool(y[j]<=target))
    E3,E4=np.asarray(end["E"][3:5],np.longdouble)
    jumps=np.asarray(old["cronologia"]["saltos"])
    jm=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]*P
    budgets=[]; candidates=[]; selected=[]
    for pos,M in enumerate(models):
        terms=(M["kern"][::-1]*jm)@rows[:,pos]
        en=float(terms.sum())
        if pos==0:
            np.testing.assert_allclose(rows[:,pos],np.asarray(old["cronologia"]["emisiones"])[:,3],rtol=7e-12,atol=2e-23)
            np.testing.assert_allclose(en,old["energia"][3],rtol=7e-12,atol=2e-23)
        budgets.append(dict(perfil=PROFILES[pos],tasa=M["rate"],energia=en,fuentes=terms.tolist()))
        for a in ALPHAS:
            cf,margin=q.conversion(shape[4]**2+a*M["w"],1.,a)
            assert margin>0
            p=cf*(float(np.sqrt(E4**2+a*np.longdouble(en)**2))*P)
            candidates.append(dict(perfil=PROFILES[pos],alpha=a,margen_FV=margin,solo=summary(np.minimum(orig,p))))
            selected.append(p)
            if pos==0 and a==32.:np.testing.assert_allclose(p,bm[3],rtol=7e-12,atol=2e-23)
    banks=[];bank_forms=[]
    for b in COLLAR:
        cf,margin=q.conversion(shape[4]**2+b*shape[3]**2,1.,b)
        assert margin>0
        p=cf*(float(np.sqrt(E4**2+b*E3**2))*P)
        bank_forms.append(p)
        banks.append(dict(alpha=b,margen_FV=margin,solo=summary(np.minimum(orig,p))))
    combined=[]
    for i,a in enumerate(selected):
        for j,b in enumerate(bank_forms):
            y=np.minimum.reduce([orig,a,b])
            combined.append(dict(espectral=i,collar=j,resultado=summary(y)))
    combined.sort(key=lambda a:(a["resultado"]["cota"],a["espectral"],a["collar"]))
    lo=min(candidates,key=lambda a:a["solo"]["cota"])
    joint=combined[0]
    print("base",summary(orig),"mejor espectral",lo,"mejor mixto",joint,
          "familias",[candidates[joint["espectral"]],banks[joint["collar"]]],flush=True)
    return dict(control_sha256=SHA,prefijo=old["prefijo"],fila_fija=end,base=summary(orig),
                presupuestos=budgets,formas=candidates,collares=banks,combinadas=combined,
                minimo_global=summary(np.minimum.reduce([orig,*selected,*bank_forms])),filas=list(traces.values()))

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
