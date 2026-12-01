"""Mayorantes verificables de transición con caja por componente y norma de banda."""
import copy,gzip,json
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"adelanto_31875_20261201"
SENS=HERE.parent/"sensibilidad_31875_20261201"
SHA="dfaeb0331def4285fdc949782c2748985f8cc3c626178222e418b8776143ce46"
SSHA="ff29e1ed7bca24474892ac09982a1b263b4de803cb030e76d304645fd1fdf28e"
LD=np.longdouble
P=LD(1)+LD("2e-11")
NAMES=("caja","uniforme","perron")
def load(path):
    s=spec_from_file_location("adelanto_vigente",path);o=module_from_spec(s);s.loader.exec_module(o);return o
prev=load(PRIOR/"cribar.py")
d,rec=prev.d,prev.rec

def majorants(H,p):
    # Strictly positive even for components with zero displacement budget.
    floor=np.maximum(p.max(axis=1,keepdims=True)*LD("1e-8"),LD("1e-40"))
    zp=np.maximum(p,floor)
    ones=np.ones_like(zp)
    z=ones.copy()
    for _ in range(4):
        z=np.einsum("nij,nj->ni",H,z)
        z=np.maximum(z/np.maximum(z.max(axis=1,keepdims=True),LD("1e-80")),LD("1e-8"))
    result=[]
    for u in (zp,ones,z):
        g=np.einsum("nij,nj->ni",H,u)/u
        assert np.all(np.isfinite(g)) and np.all(g>=0)
        result.append((g*P,u))
    return result

def dual_cell(A,B,x,t):
    # The second expression uses the same per-cell bounds as the installed screened dual.
    return A*np.divide(np.maximum(0,B-t),B,out=np.zeros_like(B),where=B>0)

def cert(U,w,p,snorm,X,native_t):
    V=U.astype(LD)*w.astype(LD)[:,None,None]
    p=np.asarray(p,LD); q=p*p*P
    assert np.all(V>=0) and np.all(p>=0) and X>=0
    H=np.einsum("nki,nkj->nij",V,V)*P
    A=(np.einsum("nij,nj->ni",V,p)**2).sum(axis=1)*P
    B=(w.astype(LD)*snorm.astype(LD))**2*P
    budget=LD(X)**2*P
    good=[]
    for name,(g,z) in zip(NAMES,majorants(H,p)):
        use=g>0
        gs,cs=g[use],q[use]
        if len(gs):
            order=np.argsort(-gs,kind="stable")
            k=np.searchsorted(np.cumsum(cs[order]),budget)
            best_t=gs[order[k]] if k<len(gs) else LD(0)
        else:best_t=LD(0)
        grid=np.unique(np.r_[LD(0),LD(native_t),best_t,LD(native_t)*np.array([.5,.8,.9,1.1,1.25,1.5],LD),
                        best_t*np.array([.65,.85,1.15,1.4],LD)])
        assert np.all(grid>=0.)
        vals=[]
        for t in grid:
            residual_g=(np.maximum(0,g-t)*q).sum(axis=1)*P
            residual_cell=dual_cell(A,B,X,t)*P
            val=(t*budget+np.minimum(residual_g,residual_cell).sum(dtype=LD))*P
            vals.append(val)
        i=int(np.argmin(vals))
        good.append(dict(perfil=name,dual=float(np.nextafter(float(np.sqrt(vals[i])),np.inf)),
                         lambda_dual=float(grid[i]),celdas_diagonal=int(np.sum(
                         (np.maximum(0,g-grid[i])*q).sum(axis=1)<dual_cell(A,B,X,grid[i])))))
    return good

def tests():
    rs=np.random.default_rng(173)
    count=0
    for _ in range(24):
        U=rs.uniform(0.,3.,(5,3,3));w=rs.uniform(.05,1.,5);p=rs.uniform(0.,2.,(5,3))
        x=rs.uniform(.1,2.);snorm=np.sqrt(U.sum(axis=2).max(axis=1)*U.sum(axis=1).max(axis=1))
        bank=cert(U,w,p,snorm,x,0)
        V=U.astype(LD)*w.astype(LD)[:,None,None];H=np.einsum("nki,nkj->nij",V,V)*P
        for _ in range(24):
            v=p*rs.uniform(0.,1.,p.shape)
            v*=min(1.,x/max(np.linalg.norm(v),1e-80))
            y=np.einsum("nij,nj->ni",V,v)
            for c,(g,z) in zip(bank,majorants(H,p.astype(LD))):
                assert (y*y).sum()<=LD(c["dual"])**2*(1+1e-13)
                a=(v*v*g).sum(axis=1)-(y*y).sum(axis=1)
                zz=v/z
                exact=sum(H[:,i,j]*z[:,i]*z[:,j]*(zz[:,i]-zz[:,j])**2 for i in range(3) for j in range(i))
                assert np.all(a>=exact-1e-18)
            count+=1
    return count

def work(step,march,table):
    raw=gzip.decompress((PRIOR/"resultado.json.gz").read_bytes()); assert rec.sha(raw)==SHA
    archive=json.loads(raw)
    ss=gzip.decompress((SENS/"resultado.json.gz").read_bytes()); assert rec.sha(ss)==SSHA
    sensitivity=json.loads(ss)
    count=tests(); pending={}
    sl=d.bands[1]
    def examine(model,refine0,args,j,enter,cap,initial,active,reference,current):
        a=copy.copy(model)
        incoming=enter if j==prev.ON else np.asarray(pending[j-1]["propagada"])
        assert np.all(incoming<=enter+1e-15)
        a.D,a.Q,a.beta=incoming
        a.face_bound=lambda *_:cap
        native=a.transition_force
        iterations=[]
        def transition(previous,upper,cell,snorm,X):
            old=native(previous,upper,cell,snorm,X)
            p=cell[sl]*d.o.sw[sl,None]*np.array([np.sqrt(2),np.sqrt(2),1.])
            w=prev.prev.face.core.w[sl]
            assert np.all(w>=0.)
            alternatives=cert(upper[sl],w,p,snorm[sl],X,a.detail["lambda_optima"])
            v=min([old]+[x["dual"] for x in alternatives])
            iterations.append(dict(antes=float(old),despues=float(v),formas=alternatives))
            return v
        a.transition_force=transition
        cr=refine0(a,*args[:-1],float(incoming[2]))
        v=np.asarray([cr[k] for k in prev.KEYS])
        reduced=np.minimum(v,np.minimum([initial[k] for k in prev.KEYS],[active[k] for k in prev.KEYS]))
        assert np.all(reduced<=current+1e-15) and cr["punto"]<=reference["punto"]+1e-15
        assert len(iterations)==4 and cr["trabajo_conjunto"]["transicion"]==iterations[-1]["despues"]
        pending[j]=dict(j=j,cara=cap,entrada=incoming.tolist(),salida=v.tolist(),propagada=reduced.tolist(),
                        punto=float(cr["punto"]),punto_control=float(reference["punto"]),iteraciones=iterations)
    src=(PRIOR/"cribar.py").read_text()
    anchor='        original=ledger(self,active,bounds[0],args)'
    src=prev.base.prior.replace(src,anchor,'        evaluar(self,refine0,args,j,enter,cap,initial,active,trial,candidate)\n'+anchor)
    ns=dict(vars(prev),__name__="diagonal_31875",evaluar=examine)
    exec(compile(src,str(PRIOR/"cribar.py"),"exec"),ns)
    original=ns["work"](step,march,table)
    assert rec.sha(rec.serialize(original))==SHA
    logs=list(pending.values())
    assert len(logs)==len(archive["serie"]) and all(a["j"]==b["j"] and a["cara"]==b["aplicada"] for a,b in zip(logs,archive["serie"]))
    v=original["historia_fija"]["punto"].copy()
    assert v[0]==logs[-1]["punto_control"]
    v[0]=logs[-1]["punto"]
    outer=json.loads(gzip.decompress(prev.prev.OUTER.read_bytes()))
    margin=np.asarray(outer["punto"]["radios"])-np.maximum(v,outer["punto"]["entrada"])
    delta=[max(0.,1-it["despues"]/it["antes"]) if it["antes"] else 0. for row in logs for it in row["iteraciones"][-1:]]
    return dict(sha_adelanto=SHA,sha_sensibilidad=SSHA,s=archive["s"],n=archive["n"],tramo=archive["prefijo"],
                control=original["historia_fija"]["punto"][0],punto=v,holgura=margin.tolist(),
                cierra_historia_fija=bool(np.all(margin>=0)),pruebas_finitas=count,
                reduccion=dict(filas=sum(u>0 for u in delta),filas_10pct=sum(u>=.1 for u in delta),
                               media=float(np.mean(delta)),maximo=max(delta)),serie=logs,
                cambio_instalado=False,piloto=False)

if __name__=="__main__":
    prev.prev.m.m.cont.main(work,HERE/"resultado.json")
