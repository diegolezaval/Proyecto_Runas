"""Reproduce the causal prefix with the two independently screened minima."""
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/"masas_dos_bandas_causal_20261129"
CURRENT=HERE.parent/"caras_j163_causal_20261130"
FROZEN=HERE.parent/"soporte_E4_3025_20261130"
spec=spec_from_file_location("masa_publicada",SOURCE/"marchar_masas.py")
m=module_from_spec(spec)
spec.loader.exec_module(m)
H=m.d.h
FACE_ON=100
EXTERIOR_ON=221
ALPHA=32.
MOTOR_SHA="675a912cc6c5052c0f30b1fb52f03f1cab8f42ee2b69593478ccecbacd81365f"
BASE_SHA="909491328d19c09123aa6de161a05349aa4d15d98e56cdf9be7301dc8c4fae39"

def canonical(v):
    return json.loads(json.dumps(v,allow_nan=False))

def study(step,march,table):
    lp=m.lp
    _,_,baseline=lp.archive_state()
    control=lp.scan.packet(m.BOOK)["causal"]
    raw=m.MOTOR.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==MOTOR_SHA
    import gzip
    packet=gzip.decompress(b"".join(f.read_bytes() for f in sorted(CURRENT.glob("resultado.json.gz.parte*"))))
    assert hashlib.sha256(packet).hexdigest()==BASE_SHA
    archived=json.loads(packet)
    a='if not mem.get("refining",False) or mem["j"]<ON:'
    b='if not mem.get("refining",False) or mem["j"]<FACE_ON:'
    src=raw.decode()
    assert src.count(a)==1
    changed=src.replace(a,b)
    assert changed.replace(b,a)==src
    rec=json.loads((FROZEN/"RECUPERACION.json").read_text())
    proposal=rec["candidato_exterior_no_instalado"]
    assert proposal["perfil"]==[206,241,.15] and proposal["alpha"]==ALPHA and proposal["cota"]<m.d.tube
    assert rec["candidato_nucleo_no_instalado"]["j"]==FACE_ON
    d=m.d
    radial=d.g.r
    pad=m.variant.P
    weight=np.exp(-.15*np.maximum.reduce([206-radial,radial-241,0*radial]))
    edge=d.loc.face[:-1]*np.diff(weight)**2/(weight[:-1]+weight[1:])
    rate=float(.5*np.sqrt(max((np.r_[edge,0]+np.r_[0,edge])/(d.g.w*weight)))*pad)
    assert rate==proposal["tasa"]
    ker=d.causal.gains(rate,np.arange(320))[1]
    root=np.sqrt(weight)
    W0=d.geometry()[0]
    gain_shift=d.floor_operator()[2].max(axis=1)>0
    fac=float(max(root/W0[4]))*pad
    shift=float(max((root/W0[4])[gain_shift]))*pad
    masks=np.array([max(root[b]) for b in d.bands])
    cf,margin=lp.q.conversion(W0[4]**2+ALPHA*weight,1.,ALPHA)
    assert margin==proposal["margen_FV"]
    logged=[]
    def spectral(z,history):
        j=z["j"]
        assert len(history)==j
        X=z["X"]
        mem=z["mem"]
        P=m.P
        feedback=min(z["chosen"][0]*fac,float(np.linalg.norm(masks*mem["rem"]*X))*pad)
        margin_dual=None
        constraints=0
        if z["pair"] is not None:
            W=z["W"]
            b=X**2
            if j>=z["extension"].first:
                extension=z["extension"]
                local=np.stack([M["w"] for M in z["models"]])
                outer=local.copy()
                outer[:,:extension.o]=0.
                W=np.vstack([W,outer,local*extension.floor])
                b=np.r_[b,P*z["first"]**2/.189,P*np.asarray(mem["energias"])**2]
                assert extension.checked[j]>0.
            c=weight*z["gain"]**2
            u=z["u"]
            use=(c>0)&(u>0)
            constraints=len(b)
            if use.any():
                W,c,u=W[:,use],c[use],u[use]
                div=np.maximum(b,1e-300)
                objective=c*u
                scale=objective.max()
                fit=linprog(-objective/scale,A_ub=(W*u)/div[:,None],
                    b_ub=np.ones(len(b)),bounds=(0.,1.),method="highs")
                if fit.success:
                    lam=np.maximum(0.,-fit.ineqlin.marginals)*(scale/div)
                    value,margin_dual=m.variant.ext.evaluate_dual(W,b,c,u,lam)
                    assert margin_dual>=0.
                    feedback=min(feedback,value)
        terms=[float(np.linalg.norm(root*z["best"]))*pad,feedback,z["cur"]["cota_Sx"][4]*shift,
               mem["pos"],mem["vel"]]
        emission=float(sum(terms))
        # The same signed jumps and transport from s=0 are used even before activation.
        envelope=float((ker[:j+1][::-1]*z["jm"])@np.r_[history,emission])
        return dict(emision=emission,fuentes=terms,energia=envelope,margen_LP=margin_dual,restricciones=constraints)
    def conjoin(z):
        norm=float(np.sqrt(z["E"][4]**2+ALPHA*np.longdouble(z["mem"]["e8"]["energia"])**2))*pad
        ep=cf*norm
        orig=z["orig"]
        i=int(np.argmax(np.minimum(orig,ep)))
        z["mem"]["e8"].update(cota_antes=float(orig.max()),cota=float(min(orig[i],ep[i])),
                               r=float(radial[d.bands[4]][i]),cota_pura=float(ep.max()))
        return np.minimum(orig,ep)
    def record(j,ok,meta):
        record=dict(j=j,aceptado=bool(ok),**meta)
        assert j==len(logged)
        logged.append(record)
    anchors=(
        ('    loc_history=[]','    loc_history=[]; history8=[]'),
        ('    def advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):',
         '        mem["e8"]=spectral({**locals(),"extension":extension},history8)\n\n    def advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):'),
        ('                val[4]=min(val[4],max(orig))',
         '                if j>=EXTERIOR_ON:orig=conjoin(locals())\n                val[4]=min(val[4],max(orig))\n            elif j>=EXTERIOR_ON:\n                orig=q.q.boxes.env(bank,4,X,E)\n                orig=conjoin(locals())\n                val[4]=min(val[4],max(orig))'),
        ('            if ok:\n                accepted.append(mem["this"])',
         '            record_e8(j,ok,mem["e8"])\n            if ok:\n                history8.append(mem["e8"]["emision"])\n                accepted.append(mem["this"])'))
    for a0,b0 in anchors:
        assert changed.count(a0)==1
        changed=changed.replace(a0,b0)
    state=dict(vars(m.variant),FACE_ON=FACE_ON,EXTERIOR_ON=EXTERIOR_ON,spectral=spectral,
               conjoin=conjoin,record_e8=record)
    exec(compile(changed,str(m.MOTOR),"exec"),state)
    cert=m.regional.certified
    def certified(*args):
        f=sys._getframe(1)
        if f.f_code.co_filename in (lp.SRC,str(m.MOTOR)) and f.f_code.co_name=="transform" and f.f_locals["j"]>=221:
            args=(*args[:-1],True)
        return cert(*args)
    m.regional.certified=certified
    try:
        raw,rows,details,guide=state["run"](step,march,table,baseline,control,"causal",extension=m.Extended())
    finally:m.regional.certified=cert
    rows=canonical(list(rows.values())); details=canonical(list(details.values()))
    logged=canonical(logged)
    assert len(rows)==len(details)==len(logged)
    assert all("cota" not in z for z in logged[:EXTERIOR_ON])
    assert all(z["cota"]<=z["cota_antes"] for z in logged[EXTERIOR_ON:])
    assert any(z["cota"]<z["cota_antes"] for z in logged[EXTERIOR_ON:])
    assert all(z["aceptado"]==r["aceptado"] for z,r in zip(logged,rows))
    assert rows[:FACE_ON]==archived["filas"][:FACE_ON]
    assert details[:FACE_ON]==archived["detalles"][:FACE_ON]
    assert details[FACE_ON-1]["caras"] is None and details[FACE_ON]["caras"] is not None
    assert details[FACE_ON]["caras"][1]<details[FACE_ON]["caras"][0]
    assert rows[0]["entrada"]==[0.]*5
    for j,(row,detail) in enumerate(zip(rows,details)):
        assert row["t"]==(j+1)*H
        need=np.maximum(row["entrada"],row["punto"])
        passed=bool(np.all(need<=row["radios"]))
        assert passed==row["aceptado"]
        if j<len(rows)-1:
            assert passed and row["punto"]==rows[j+1]["entrada"]
        if detail["caras"] is not None:
            assert detail["caras"][1]<=detail["caras"][0]
        ext=detail["masa_extendida"]
        if ext is not None:
            assert j>=m.N and ext["piso"]>0 and ext["margen_dual"]>=0
            assert np.all(np.asarray(ext["despues"])<=ext["antes"])
    j=len(rows)-1
    end=rows[j]
    reject=None
    if not end["aceptado"]:
        failed=np.flatnonzero(np.maximum(end["punto"],end["entrada"])>end["radios"]).tolist()
        reject=dict(j=j,bandas=failed,fila=end,detalle=details[j])
    assert guide["convoluciones_confirmadas"]*H==raw["prefijo"]
    print("prefijo",raw["prefijo"],"filas",len(rows),"s=30",rows[239] if len(rows)>239 else None,
          "rechazo",reject,flush=True)
    return dict(prefijo=raw["prefijo"],umbral_caras=FACE_ON,primer_s=(FACE_ON+1)*H,
                filas_identicas=FACE_ON,umbral_piso_exterior=state["ON"],umbral_masa=m.N,
                control_s3025=archived["filas"][-1],rechazo=reject,prueba=guide,filas=rows,detalles=details,
                E8=dict(umbral=EXTERIOR_ON,perfil=proposal["perfil"],alpha=ALPHA,tasa=rate,margen_FV=margin,
                        confirmadas=sum(row["aceptado"] for row in logged),serie=logged))

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
