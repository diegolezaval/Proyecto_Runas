"""Reproduce the causal prefix with only the face minimum enabled earlier."""
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import hashlib,json,sys
import numpy as np

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/"masas_dos_bandas_causal_20261129"
CURRENT=HERE.parent/"caras_anticipadas_causal_20261129"
spec=spec_from_file_location("masa_publicada",SOURCE/"marchar_masas.py")
m=module_from_spec(spec)
spec.loader.exec_module(m)
H=m.d.h
FACE_ON=163
MOTOR_SHA="675a912cc6c5052c0f30b1fb52f03f1cab8f42ee2b69593478ccecbacd81365f"
BASE_SHA="f87f4ea9ee0d70aefaef798809b1d87aaa247abd7b8681a1174471d8b9d74602"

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
    state=dict(vars(m.variant),FACE_ON=FACE_ON)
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
    assert len(rows)==len(details)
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
                control_s30=archived["filas"][-1],rechazo=reject,prueba=guide,filas=rows,detalles=details)

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
