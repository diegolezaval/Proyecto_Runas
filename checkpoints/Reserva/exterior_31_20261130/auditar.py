"""Read-only audit of the first exterior rejection after causal face refinement."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent/"caras_025_causal_20261130"
spec=spec_from_file_location("caras_025_publicadas",PARENT/"marchar.py")
driver=module_from_spec(spec);spec.loader.exec_module(driver)
m,d=driver.m,driver.d
P=m.variant.P
J=247
SHA="40c9a1c9bab0580229256f076cc39ec94ad0865fa1356302749d4b5d37cb94dc"

def study(step,march,table):
    data=gzip.decompress(b"".join(p.read_bytes() for p in sorted(PARENT.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(data).hexdigest()==SHA
    base=json.loads(data)["causal"]
    end=base["rechazo"]["fila"]
    assert base["prefijo"]==30.875 and base["rechazo"]["j"]==J and base["rechazo"]["bandas"]==[4]
    src=(PARENT/"marchar.py").read_text()
    k='    def propose(z):'
    assert src.count(k)==1
    src=src.replace(k,k+'\n        audit_outer(z)')
    ledger={};last={}
    def audit(z):
        j=z["j"];C=z["self"];cur=z["cur"];mem=z["mem"];pending=z["pending"]
        F=np.linalg.norm(C.shapes*z["best"],axis=1)[4]
        S=cur["cota_Sx"][4]
        numeric=np.array([mem["pos"],mem["vel"]])
        fb=cur["fuerza_resto"][4] if pending is None else pending[1]
        v=np.array([F,fb,S])
        h4=C.history[-1][4] if pending is None else pending[0][4]
        v*=h4/v.sum() if v.sum() else 1.
        n4=numeric*(C.numeric[-1]/numeric.sum()) if numeric.sum() else numeric
        terms=[np.r_[v,n4],*[np.r_[s[0],z["chosen"][q+1],s[2],numeric] for q,s in enumerate(z["eff"])]]
        ledger[j]=np.asarray(terms)
        np.testing.assert_allclose(ledger[j].sum(axis=1),
            np.r_[h4+C.numeric[-1],mem["new_terms"]],rtol=8e-12,atol=2e-23)
        if j==J:
            k4=C.E[:j+1,4][::-1]*z["jm"]/P*(z["refsigma"] if pending is not None else 1.)
            last.update(k=np.column_stack([k4,*[s[4] for s in z["eff"]]]),models=z["models"],
                        E4_original=z["oldE4"],E4_nueva=float(cur["energia"][4] if pending is None else pending[2]))
    scope=dict(vars(driver),__name__="auditoria_exterior",audit_outer=audit)
    exec(compile(src,str(PARENT/"marchar.py"),"exec"),scope)
    rep=scope["study"](step,march,table)
    assert (json.dumps(rep,separators=(",",":"),allow_nan=False)+"\n").encode()==data
    assert list(ledger)==list(range(J+1)) and last["E4_nueva"]==end["E"][4]
    E8=base["E8"];e8=E8["serie"]
    left,right,decay=E8["perfil"];alpha=E8["alpha"]
    radial=d.g.r
    w=np.exp(-decay*np.maximum.reduce([left-radial,radial-right,0*radial]))
    W=d.geometry()[0][4]**2
    q=m.variant.q
    cf,margin=q.conversion(W+alpha*w,1.,alpha)
    assert margin==E8["margen_FV"] and margin>0
    jumps=np.asarray([row["salto"] for row in base["filas"]])
    jm=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]*P
    k8=d.causal.gains(E8["tasa"],np.arange(J+1))[1][::-1]*jm
    K=np.column_stack([last["k"],k8])
    emissions=np.concatenate([np.array(list(ledger.values())),np.array([r["fuentes"] for r in e8])[:,None,:]],axis=1)
    contribution=K[:,:,None]*emissions
    total=contribution.sum(axis=0)
    energy=np.array([end["E"][4],end["E6"],end["E7"],e8[-1]["energia"]])
    np.testing.assert_allclose(total.sum(axis=1),energy,rtol=8e-12,atol=2e-23)
    bank=q.q.boxes.banks()
    X=np.asarray(end["X"]); E=np.asarray(end["E"],np.longdouble)
    r=radial[d.bands[4]]
    names=("banco_previo","E6","E7","E8")
    def forms(v):
        D=np.asarray(v,np.longdouble)
        f=E.copy(); f[4]=D[0]
        bank_ext=q.q.boxes.env(bank,4,X,f)
        a=[bank_ext]
        for j,M in enumerate(last["models"]):
            norm=float(np.sqrt(D[0]**2+M["b"]*E[3]**2+M["a"]*D[j+1]**2))*P
            a.append(M["cf"]*norm)
        a.append(cf*(float(np.sqrt(D[0]**2+alpha*D[-1]**2))*P))
        return np.asarray(a)
    def bound(v):return float(forms(v).min(axis=0).max())
    f=forms(energy);mid=f.min(axis=0)
    k=int(mid.argmax());active=int(f[:,k].argmin())
    assert mid[k]==end["punto"][4] and r[k]==e8[-1]["r"]
    assert f[:-1].min(axis=0).max()==e8[-1]["cota_antes"]
    target=end["radios"][4]
    assert end["entrada"][4]<target<mid[k]
    def needed(delta):
        delta=np.asarray(delta)
        def fn(z):return bound(np.maximum(0,energy-z*delta))
        v=fn(1.)
        if v>target:return dict(fraccion=None,cota=v)
        lo,hi=0.,1.
        for _ in range(52):
            z=(lo+hi)/2
            if fn(z)>target:lo=z
            else:hi=z
        return dict(fraccion=hi,cota=v)
    single=[]
    for b,v in enumerate(energy):
        e=np.eye(4)[b]*v
        x=needed(e)
        x["recorte"]=None if x["fraccion"] is None else float(v*x["fraccion"])
        x["derivada"]=(bound(energy+1e-4*e)-bound(energy-1e-4*e))/(2e-4*v)
        single.append(x)
    windows={}
    for n in (1,8,16,32,64,96,J+1):
        fb=contribution[-n:,:,1].sum(axis=0)
        windows[n]=dict(FB=fb.tolist(),por_energia=[needed(z) for z in np.diag(fb)],conjunto=needed(fb))
    i=np.flatnonzero(mid>target)
    alternatives=sorted(i.tolist(),key=lambda j:mid[j],reverse=True)[:10]
    best=[dict(r=float(r[j]),cota=float(mid[j]),forma=names[int(f[:,j].argmin())]) for j in alternatives]
    print("activa",names[active],r[k],f[:,k],"recortes",single,"ventanas",windows,flush=True)
    return dict(prefijo=base["prefijo"],filas_verificadas=len(ledger),fila_fija=end,control_sha256=SHA,
                orden_formas=names,energia=energy.tolist(),E4_provisional=last["E4_original"],
                cota=float(mid[k]),r=float(r[k]),forma_activa=names[active],formas_en_maximo=f[:,k].tolist(),
                celdas_invalidas=len(i),radio_invalido=[float(r[i[0]]),float(r[i[-1]])],maximos=best,
                orden_fuentes=["prescrita","realimentacion","Sx","defecto_pos","defecto_vel"],
                contribuciones=total.tolist(),sensibilidad=single,ventanas=windows,
                cronologia=dict(emisiones=emissions.tolist(),kernel=K.tolist(),saltos=jumps.tolist()))

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
