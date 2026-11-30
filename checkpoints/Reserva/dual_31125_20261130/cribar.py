"""Read-only credible FB/Sx cuts at j=248, evaluated on the audited history."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from types import SimpleNamespace
import gzip,hashlib,json
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
PA=HERE.parent/"nucleo_31125_20261130"
spec=spec_from_file_location("nucleo_31125_publicado",PA/"auditar.py")
audit=module_from_spec(spec);spec.loader.exec_module(audit)
m,d,P=audit.m,audit.d,audit.P
base=audit.driver
face=base.native.face
N=249
ASH="6713e7682a319739aa7b50f781213cd97d7cf16186bd0e1912fb55698577aa4d"
CSH=audit.SHA
CUTS=(8.,10.,12.,6.)
FIRST=N-32

def unpack(folder,sha):
    data=gzip.decompress(b"".join(p.read_bytes() for p in sorted(folder.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(data).hexdigest()==sha
    return data

def study(step,march,table):
    packed=unpack(audit.BASE,CSH)
    fixed=json.loads(packed);sens=json.loads(unpack(PA,ASH))
    trans=fixed["transporte025"]; tf=trans["filas"];rows=sens["filas"]
    assert len(tf)==len(rows)==N and fixed["causal"]["rechazo"]["bandas"]==[0]
    f=d.floor_operator()
    has=np.flatnonzero(np.any(f[1]!=0,axis=(1,2)))
    assert len(has)>0 and has[-1]<d.bands[1].stop
    _,_,_,bk=face.prepare(None)
    L,R=d.g.r[bk[0]["plateau"]]
    dist=np.maximum(L-d.g.r,0.)+np.maximum(d.g.r-R,0.)
    w=np.exp(-.25*np.maximum(L-d.g.r,0.)-.25*np.maximum(d.g.r-R,0.))
    assert max(abs(w-np.exp(-.25*dist)))<1e-15
    root=np.sqrt(w)
    bank={}
    original_core=[]
    fallback_Sx={}
    sx_fac=float(max((root/d.geometry()[0][1])[f[2].max(axis=1)>0]))*face.P
    captured={}
    propose_log={}
    r=d.g.r
    shapes,rates=d.geometry()
    arr=shapes.copy();arr[1]=root
    lmin,lmax=int(has[0]),int(has[-1])+1
    caps0=face.cls.caps

    def observe_sx(self,j,radii,current,cr):
        out=caps0(self,j,radii,current,cr)
        if out is not None and j>=FIRST:
            if not bank:
                original_core.append(face.core.w.copy())
                assert np.all(original_core[0][has]>0)
                for cut in CUTS:
                    mid=int(np.searchsorted(r,cut))
                    assert lmin<mid<lmax and len(has[has<mid]) and len(has[has>=mid])
                    proxy=SimpleNamespace(o=d.o,geometry=lambda:(arr,rates),floor_operator=d.floor_operator,
                        bands=(slice(lmin,mid),slice(mid,lmax)))
                    bank[cut]=face.proj.setup(proxy,face.core)
            np.testing.assert_array_equal(face.core.w,original_core[0])
            captured[j]=[float(face.proj.cap(bank[cut],cr)*face.P) for cut in CUTS]
        return out

    def observe_fb(z):
        j=z["j"]
        if j<FIRST:return
        fallback_Sx[j]=z["cur"]["cota_Sx"][1]*sx_fac
        if z["pair"] is None:
            propose_log[j]=dict(cota=None,margen=None,dual_coordenadas=None)
            return
        X=z["X"];W=z["W"];b=X**2;u=z["u"];c=w*z["gain"]**2
        ids=(c>0)&(u>0)
        old,_=m.variant.ext.dual(W,b,c,u,1)
        if not np.any(ids):
            propose_log[j]=dict(cota=0.,margen=0.,dual_coordenadas=float(old))
            return
        W,c,u=W[:,ids],c[ids],u[ids]
        div=np.maximum(b,1e-300);obj=c*u;scale=obj.max()
        fit=linprog(-obj/scale,A_ub=(W*u)/div[:,None],b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
        if not fit.success:
            propose_log[j]=dict(cota=None,margen=None,dual_coordenadas=float(old))
            return
        lam=np.maximum(0.,-fit.ineqlin.marginals)*(scale/div)
        cap,gap=m.variant.ext.evaluate_dual(W,b,c,u,lam)
        assert gap>=0 and cap>=0 and np.isfinite(cap)
        # Agreement with the proposed objective is diagnostic only; feasibility
        # of the certified upper bound is checked by evaluate_dual itself.
        propose_log[j]=dict(cota=cap,margen=gap,dual_coordenadas=float(old),multiplicadores=lam.tolist(),
                            restricciones=len(b),celdas=int(sum(ids)),objetivo_LP=float(-fit.fun*scale))

    src=(audit.BASE/"marchar.py").read_text()
    k='        j=z["j"]; mem=z["mem"]; X=z["X"]'
    assert src.count(k)==1
    scope=dict(vars(base),__name__="certificados_fijos_31125",observe_fb=observe_fb)
    exec(compile(src.replace(k,'        observe_fb(z)\n'+k),str(audit.BASE/"marchar.py"),"exec"),scope)
    face.cls.caps=observe_sx
    try:replay=scope["study"](step,march,table)
    finally:face.cls.caps=caps0
    assert (json.dumps(replay,separators=(",",":"),allow_nan=False)+"\n").encode()==packed
    assert list(propose_log)==list(captured)==list(range(FIRST,N))
    e=np.asarray([t["fuentes"] for t in tf])
    cut_fb=np.zeros(N);cut_sx=np.zeros(N);certs=[]
    for j in range(FIRST,N):
        fb=propose_log[j];sx=[min(v,fallback_Sx[j]) for v in captured[j]]
        np.testing.assert_allclose(sx[1],e[j,2],rtol=7e-13,atol=1e-26)
        assert fb["dual_coordenadas"] is None or e[j,1]<=fb["dual_coordenadas"]+1e-26
        cut_fb[j]=0. if fb["cota"] is None else max(0.,e[j,1]-fb["cota"])
        cut_sx[j]=max(0.,e[j,2]-min(sx))
        certs.append(dict(j=j,FB=fb,Sx=sx,disminucion=[cut_fb[j],cut_sx[j]],emisiones_anteriores=e[j,1:3].tolist()))
    h=d.h
    F,I,Z,faces,sep,orig=(np.array([r[k] for r in rows]) for k in ("F","I","Z","caras","NL","trabajo"))
    cf,ck,cb=np.asarray(sens["coeficientes_lectura"])
    gain=d.causal.gains(trans["tasa"],np.arange(N))[1]*face.P
    E=np.asarray([t["energia"] for t in tf]);jumps=np.asarray([t["salto"] for t in tf])
    K=np.zeros((N,N))
    for j in range(N):K[j,:j+1]=gain[:j+1][::-1]*np.r_[np.cumprod(jumps[j:0:-1])[::-1],1.]
    np.testing.assert_allclose(K@e.sum(axis=1),E,rtol=7e-13,atol=1e-25)
    on=fixed["activacion"]["caras"]
    gamma=fixed["causal"]["rechazo"]["detalle"]["caras"][2]
    row=sens["fila"]
    assert row==fixed["causal"]["rechazo"]["fila"]
    def evaluate(cuts):
        delta_e=K@cuts
        f=faces.copy()
        f[on:]=np.minimum(f[on:],(E[on:]-delta_e[on:])*gamma*face.P)
        work=np.minimum(F+sep+f,np.asarray(P*(F+np.asarray(P*np.hypot(I.astype(np.longdouble),Z+f.astype(np.longdouble)),float)),float))
        delta=np.cumsum(h*(orig-work))
        beta=0.
        for r,v in zip(rows,delta):
            b0,g0,b1,g1=r["fase"]
            prev=r["entrada"][2]-beta
            D=r["D"]-v
            beta=r["beta"]-min(r["beta_cap"],prev+h*(b0*D+g0*r["Q"]+r["pos"]),
                            (prev+h*(b1*D+g1*r["Q"]+r["pos"]))*(1+1e-12))
        end=rows[-1]
        quad=float(max(cf*(end["D"]-delta[-1])+np.hypot(ck*end["Q"],cb*(end["beta"]-beta)))*P)
        v=np.asarray(row["punto"]).copy()
        v[0]=min(end["lineal"],quad)
        need=np.maximum(v,row["entrada"])
        return dict(punto=v.tolist(),margen=(np.asarray(row["radios"])-need).tolist(),
                    pasa=bool(np.all(need<=row["radios"])),energia=float(E[-1]-delta_e[-1]),
                    delta_D=float(delta[-1]),delta_beta=float(beta))
    np.testing.assert_allclose(evaluate(np.zeros(N))["punto"],row["punto"],rtol=7e-13,atol=1e-25)
    windows={}
    for n in (8,16,32):
        t=N-n
        suffix=np.arange(N)>=t
        winds={}
        for label,cut in [("FB",cut_fb),("Sx",cut_sx),("ambos",cut_fb+cut_sx)]:
            ee=e[:,1] if label=="FB" else e[:,2] if label=="Sx" else e[:,1]+e[:,2]
            result=evaluate(suffix*cut)
            result["fraccion_ponderada_recortada"]=float((K[-1,t:]@cut[t:])/(K[-1,t:]@ee[t:]))
            winds[label]=result
        windows[n]=winds
    print("cribado",windows,flush=True)
    return dict(entrada_auditoria_SHA256=ASH,entrada_marcha_SHA256=CSH,prefijo=31,filas_verificadas=N,
                fila_fija=row,ventanas=windows,cortes_Sx=CUTS,certificados=certs)

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
