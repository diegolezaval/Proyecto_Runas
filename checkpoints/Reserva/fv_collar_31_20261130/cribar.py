"""Static exterior FV combinations using immutable chronological budgets."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from itertools import product
import gzip,hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
INPUTS={
    "exterior_31_20261130":"9910adff76ae01e2617d4581fb3797f0618019bd95e05c50bd37307cb643726c",
    "formas_exterior_31_20261130":"34c9b5287ac6b759620643cb73f6d9a03ffc60a6a69f9848f0697f2fcdd794c1",
    "caras_025_causal_20261130":"40c9a1c9bab0580229256f076cc39ec94ad0865fa1356302749d4b5d37cb94dc",
}
def unpack(name):
    data=gzip.decompress(b"".join(i.read_bytes() for i in sorted((BASE/name).glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(data).hexdigest()==INPUTS[name]
    return json.loads(data)

def main():
    audited, profiles, causal=map(unpack,INPUTS)
    path=BASE/"exterior_31_20261130"/"auditar.py"
    spec=spec_from_file_location("publicado",path)
    native=module_from_spec(spec);spec.loader.exec_module(native)
    m,d,P=native.m,native.d,native.P
    q=m.variant.q
    original=causal["causal"]
    end=audited["fila_fija"]
    assert end==original["rechazo"]["fila"]==profiles["fila_fija"]
    assert audited["filas_verificadas"]==len(original["filas"])==248
    W=d.geometry()[0]**2
    r=d.g.r; rx=r[d.bands[4]]
    t=end["radios"][4]
    E=np.asarray(end["E"],np.longdouble)
    E4,E6,E7,E8=np.asarray(audited["energia"],np.longdouble)
    E3=E[3]
    assert E[4]==E4
    def weight(L,R,p):
        return np.exp(-p*np.maximum.reduce([L-r,r-R,0*r]))
    six=json.loads(m.variant.ref.packet("resultado"))
    c=min(six["candidatos"],key=lambda x:x["cota"])
    _,_,w6,_,_=next(a for a in q.geometry()[2] if a[:2]==(c["tope"],c["decaimiento"]))
    a6,b6=c["coef_6"],c["coef_vecina"]
    w7=weight(rx[0],208.,.25)
    w8=weight(206.,241.,.15)
    wfar=weight(206.,250.,.15)
    Efar=np.longdouble(next(x["energia"] for x in profiles["presupuestos"] if x["perfil"]==[206,250,.15]))
    banks=q.q.boxes.env(q.q.boxes.banks(),4,np.asarray(end["X"]),E)
    def cert(k,norm,a=1.):
        cf,margin=q.conversion(k,1.,a)
        return cf*(float(norm)*P),margin
    base=np.minimum.reduce([
        banks,cert(W[4]+b6*W[3]+a6*w6,np.sqrt(E4**2+b6*E3**2+a6*E6**2),a6)[0],
        cert(W[4]+4*w7,np.sqrt(E4**2+4*E7**2),4.)[0],
        cert(W[4]+32*w8,np.sqrt(E4**2+32*E8**2),32.)[0]])
    far,far_res=cert(W[4]+16*wfar,np.sqrt(E4**2+16*Efar**2),16.)
    working=np.minimum(base,far)
    def summary(y):
        j=int(y.argmax()); ids=np.flatnonzero(y>t)
        chunks=np.split(ids,np.flatnonzero(np.diff(ids)>1)+1) if len(ids) else []
        return dict(cota=float(y[j]),r=float(rx[j]),celdas=len(ids),
                    bloques=[[float(rx[a[0]]),float(rx[a[-1]]),len(a),float(y[a].max())] for a in chunks])
    assert summary(base)=={k:profiles["base"][k] for k in summary(base)}
    assert sum(working>t)==4 and working.max()==1.0061079621073595e-4
    hit=np.flatnonzero(working>t)
    assert np.array_equal(hit,np.arange(4))
    ledger=original["detalles"][-1]["masa_extendida"]
    assert ledger["piso"]>0. and ledger["margen_dual"]>0.
    np.testing.assert_allclose(E6,end["E6"],rtol=0.,atol=0.)
    names=["E4","E3","E6"]
    norms=np.asarray([E4,E3,E6],np.longdouble)
    ww=np.vstack((W[4],W[3],w6))
    tested=[]
    def save(x):
        a=np.asarray(x,np.longdouble)
        k=np.asarray(a@ww,np.longdouble)
        cf,res=q.conversion(k,1.,1.) # Same published collar; also runs sparse LU.
        fv=cf*(float(np.sqrt(a@(norms**2)))*P)
        use=np.minimum(working,fv)
        combined=np.asarray(end["punto"]).copy()
        combined[4]=max(use)
        passes=bool(np.all(np.maximum(combined,end["entrada"])<=end["radios"]))
        record=dict(coeficientes=list(map(float,x)),cota_cuatro=fv[hit].tolist(),
                    margen_FV=res,solo=summary(np.minimum(base,fv)),
                    conjunto=summary(use),todas_las_bandas=passes,
                    punto_conjunto=combined.tolist())
        tested.append(record)
        return record
    pure=save((0.,0.,1.))
    grid=(0.,.0625,.25,1.,4.,16.,64.)
    for a,b,c_ in product((0.,1.),grid,grid):
        if not (a or b or c_) or (a==0. and c_ not in (0.,1.)) or (a==b==0. and c_==1.):continue
        save((a,b,c_))
    best=min(tested,key=lambda x:(x["conjunto"]["celdas"],x["conjunto"]["cota"]))
    print("control",summary(base),summary(working),"puro",pure,"mejor",best,flush=True)
    result=dict(entradas_SHA256=INPUTS,filas_archivadas=248,prefijo=original["prefijo"],fila_fija=end,
        control=summary(base),meseta=summary(working),margen_FV_meseta=far_res,radio=t,
        energias=dict(zip(names,map(float,[E4,E3,E6,E7,E8,Efar]))),
        parametros_E6=[c["tope"],c["decaimiento"],a6,b6],piso_publicado=ledger["piso"],
        collar_celdas=320,E6_sola=pure,mejor=best,variantes=tested)
    (HERE/"resultado.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")
if __name__=="__main__":
    main()
