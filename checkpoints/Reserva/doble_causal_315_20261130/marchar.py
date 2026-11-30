"""Validate the two frozen remedies jointly using the unmodified causal selector."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np
HERE=Path(__file__).resolve().parent
FB=HERE.parent/"fb_causal_31125_20261130"
G=HERE.parent/"doble_315_20261130"
CTRL=HERE.parent/"doble_causal_31375_20261130"
MID=HERE.parent/"energia_vecina_r60_20261130"
OLD_SHA="87058ac3845af6a939aa6ce48bd4db7378891aa502637b64464f3e0746cfb236"
G_SHA="0812166d5d6afc192ee10cfa9da2027142b26fb263e317bb35579c22b5c4f04e"
ON_FB=209
ON_MID=251
s=spec_from_file_location("FB_causal_publicado",FB/"marchar.py")
baseline=module_from_spec(s);s.loader.exec_module(baseline)
m,d=baseline.m,baseline.d

def replace(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)

def study(step,march,table):
    arc=baseline.packet(CTRL,OLD_SHA); old=arc["causal"]
    gate=baseline.packet(G,G_SHA); pick=gate["margen_025"]
    assert old["rechazo"]["j"]==ON_MID and old["rechazo"]["bandas"]==[0,3]
    assert gate["fila"]==old["rechazo"]["fila"] and pick["pasa"]
    assert [pick[k] for k in ("activacion","collar","alpha")]==[ON_FB,80,1024.]
    src=(MID/"marchar.py").read_text()
    src=replace(src,'    assert margin>0','    assert margin>0\n    cf8,margin8=joint_forms()(3,80,0.,8.)\n    assert margin8>0\n    cf256,margin256=joint_forms()(3,80,0.,256.)\n    assert margin256>0\n    cf1024,margin1024=joint_forms()(3,80,0.,1024.)\n    assert margin1024>0')
    src=replace(src,'def envelope(e3,x3,e4,e2):','def envelope(e3,x3,e4,e2,stage=0):')
    src=replace(src,'        mixed=np.minimum(old_grid.min(axis=0),new_grid)',
        '        mixed=np.minimum(old_grid.min(axis=0),new_grid)\n'
        '        if stage>=249:mixed=np.minimum(mixed,cf8*float(np.sqrt(e3**2+8*np.longdouble(e2)**2))*P)\n'
        '        if stage>=250:mixed=np.minimum(mixed,cf256*float(np.sqrt(e3**2+256*np.longdouble(e2)**2))*P)\n'
        '        if stage>=251:mixed=np.minimum(mixed,cf1024*float(np.sqrt(e3**2+1024*np.longdouble(e2)**2))*P)')
    src=replace(src,'        f=envelope(e[3],x[3],z["mem"]["oldE4"],e[2])',
        '        f=envelope(e[3],x[3],z["mem"]["oldE4"],e[2],j)')
    src=replace(src,'    src=(PREV/"marchar.py").read_text()',
        '        if j>=249:log[j].update(alpha_E2=8.,margen_FV_E2=margin8)\n        if j>=250:log[j].update(alpha_E2=256.,margen_FV_E2=margin256)\n        if j>=251:log[j].update(alpha_E2=1024.,margen_FV_E2=margin1024)\n    src=(PREV/"marchar.py").read_text()')
    # A nested compilation retains file identities and reads the exact published
    # sources. Only their copies in memory are amended.
    def enhance_middle(faces):
        check='            pre_diff[j]=float(np.sum(abs(np.array(terms)-old_terms)))'
        preserved=(
            '            # Preserve the old-profile comparison on its own FB.\n'
            '            control=np.array(terms)\n'
            '            if extra is not None:control[1]=extra["previa"]\n'
            '            pre_diff[j]=float(np.sum(abs(control-old_terms)))'
        )
        faces=replace(faces,check,preserved)
        return replace(faces,'    src=(PARENT/"marchar.py").read_text()','    src='+repr(src))
    text=(FB/"marchar.py").read_text()
    text=replace(text,'ACT=241','ACT=209')
    text=replace(text,'assert len(old["filas"])-8==ACT and','assert len(old["filas"])-40==ACT and')
    text=replace(text,'        return src.replace(k,','        src=enhance_middle(src)\n        return src.replace(k,')
    text=replace(text,'    first=next(x for x in screen["certificados"] if x["j"]==ACT)',
                 '    first={"FB":primero_retrospectivo}')
    first=gate["certificados_previos"][str(ON_FB)]
    assert first["cota"] is not None and first["margen"]>=0.
    ns=dict(vars(baseline),__name__="causal_conjunto_315",enhance_middle=enhance_middle,
            primero_retrospectivo=first)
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
    assert trace["alpha_E2"]==1024. and trace["margen_FV_E2"]>0 and trace["punto"]==boundary["punto"][3]
    assert all("alpha_E2" not in r for j,r in result["seguimiento"].items() if j<249)
    assert result["seguimiento"][249]["alpha_E2"]==8. and result["seguimiento"][250]["alpha_E2"]==256.
    actual=result["transporte025"]["filas"][ON_FB]["FB_certificado"]
    np.testing.assert_allclose(actual["previa"],first["anterior"],rtol=7e-13,atol=2e-23)
    # Before the existing j=215 face gate, only its dormant emission ledger can change.
    assert c["filas"][:215]==old["filas"][:215]
    delta=[old_z["fuentes"][1]-new_z["fuentes"][1] for old_z,new_z in
           zip(arc["transporte025"]["filas"][ON_FB:215],result["transporte025"]["filas"][ON_FB:215])]
    assert len(delta)==6 and all(v>=0 for v in delta) and any(v>0 for v in delta)
    for j,row in enumerate(c["filas"]):
        required=np.maximum(row["punto"],row["entrada"])
        assert row["aceptado"]==bool(np.all(required<=row["radios"]))
        if j+1<len(c["filas"]):assert row["punto"]==c["filas"][j+1]["entrada"]
    print("paso",boundary,"cobertura",c["prefijo"],"rechazo",c["rechazo"],flush=True)
    result["ajuste_315"]=dict(activacion_FB=ON_FB,activacion_banda_media=ON_MID,collar=80,alpha=1024.,
                                filas_previas=ON_FB,control_fijo=pick,resultado_315=boundary,recortes_FB_antes_de_215=delta)
    return result

if __name__=="__main__":
    m.m.cont.main(study,HERE/"resultado.json")
