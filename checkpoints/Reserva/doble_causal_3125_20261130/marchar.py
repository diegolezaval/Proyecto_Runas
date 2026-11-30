"""Validate the two frozen remedies jointly using the unmodified causal selector."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np
HERE=Path(__file__).resolve().parent
FB=HERE.parent/"fb_causal_31125_20261130"
G=HERE.parent/"doble_3125_20261130"
MID=HERE.parent/"energia_vecina_r60_20261130"
OLD_SHA="14130ad73c759d08268dadfc007d28bfe17a458ae4f5a34c673ab5373d7619ce"
G_SHA="33ba977324b72e903593bf4da32d42596035c85690fee3cf76012f442080f391"
ON_FB=237
ON_MID=249
s=spec_from_file_location("FB_causal_publicado",FB/"marchar.py")
baseline=module_from_spec(s);s.loader.exec_module(baseline)
m,d=baseline.m,baseline.d

def replace(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)

def study(step,march,table):
    arc=baseline.packet(FB,OLD_SHA); old=arc["causal"]
    gate=baseline.packet(G,G_SHA); pick=gate["margen_025"]
    assert old["rechazo"]["j"]==ON_MID and old["rechazo"]["bandas"]==[0,3]
    assert gate["fila"]==old["rechazo"]["fila"] and pick["pasa"]
    assert [pick[k] for k in ("activacion","collar","alpha")]==[ON_FB,80,8.]
    src=(MID/"marchar.py").read_text()
    src=replace(src,'    assert margin>0','    assert margin>0\n    cf8,margin8=joint_forms()(3,80,0.,8.)\n    assert margin8>0')
    src=replace(src,'def envelope(e3,x3,e4,e2):','def envelope(e3,x3,e4,e2,on8=False):')
    src=replace(src,'        mixed=np.minimum(old_grid.min(axis=0),new_grid)',
        '        mixed=np.minimum(old_grid.min(axis=0),new_grid)\n'
        '        if on8:mixed=np.minimum(mixed,cf8*float(np.sqrt(e3**2+8*np.longdouble(e2)**2))*P)')
    src=replace(src,'        f=envelope(e[3],x[3],z["mem"]["oldE4"],e[2])',
        '        f=envelope(e[3],x[3],z["mem"]["oldE4"],e[2],j>=249)')
    src=replace(src,'    src=(PREV/"marchar.py").read_text()',
        '        if j>=249:log[j].update(alpha_E2=8.,margen_FV_E2=margin8)\n    src=(PREV/"marchar.py").read_text()')
    # A nested compilation retains file identities and reads the exact published
    # sources. Only their copies in memory are amended.
    def enhance_middle(faces):
        return replace(faces,'    src=(PARENT/"marchar.py").read_text()','    src='+repr(src))
    text=(FB/"marchar.py").read_text()
    text=replace(text,'ACT=241','ACT=237')
    text=replace(text,'assert len(old["filas"])-8==ACT and','assert len(old["filas"])-12==ACT and')
    text=replace(text,'        return src.replace(k,','        src=enhance_middle(src)\n        return src.replace(k,')
    ns=dict(vars(baseline),__name__="causal_conjunto_3125",enhance_middle=enhance_middle)
    exec(compile(text,str(FB/"marchar.py"),"exec"),ns)
    result=ns["study"](step,march,table)
    c=result["causal"]
    assert all(c[k][:ON_FB]==old[k][:ON_FB] for k in ("filas","detalles"))
    assert c["E8"]["serie"][:ON_FB]==old["E8"]["serie"][:ON_FB]
    for k,key in (("transporte025","filas"),("exterior31","serie")):
        assert result[k][key][:ON_FB]==arc[k][key][:ON_FB]
    assert c["prefijo"]>=old["prefijo"]
    boundary=c["filas"][ON_MID]
    trace=result["seguimiento"][ON_MID]
    assert trace["alpha_E2"]==8. and trace["margen_FV_E2"]>0 and trace["punto"]==boundary["punto"][3]
    assert all("alpha_E2" not in r for j,r in result["seguimiento"].items() if j<ON_MID)
    for j,row in enumerate(c["filas"]):
        required=np.maximum(row["punto"],row["entrada"])
        assert row["aceptado"]==bool(np.all(required<=row["radios"]))
        if j+1<len(c["filas"]):assert row["punto"]==c["filas"][j+1]["entrada"]
    print("paso",boundary,"cobertura",c["prefijo"],"rechazo",c["rechazo"],flush=True)
    result["ajuste_3125"]=dict(activacion_FB=ON_FB,activacion_banda_media=ON_MID,collar=80,alpha=8.,
                                filas_previas=ON_FB,control_fijo=pick,resultado_3125=boundary)
    return result

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
