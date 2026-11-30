"""Reproduce the new causal failure and screen the two bands without evolving candidates."""
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"doble_3125_20261130"/"cribar.py"
BASE_SHA="9094b7ec7dd6c50d2697cc0bbdc0139e72c23ffbd222f8b22af92a325df0c515"
SCRIPT_SHA="ef4bfbd97d9ab3b22348e0fc98657b5db2fa5f71bcc8835ff5aef4e499fbf350"
def replace(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)
def build():
    prior=PRIOR.read_text()
    assert hashlib.sha256(prior.encode()).hexdigest()==SCRIPT_SHA
    text=replace(prior,'PARENT=HERE.parent/"fb_causal_31125_20261130"','PARENT=HERE.parent/"doble_causal_3125_20261130"')
    text=replace(text,'14130ad73c759d08268dadfc007d28bfe17a458ae4f5a34c673ab5373d7619ce',BASE_SHA)
    text=replace(text,'J=249','J=250')
    text=replace(text,'c["prefijo"]==31.125','c["prefijo"]==31.25')
    text=replace(text,'(241,237,233,229,225,221,217)','(237,233,229,225,221,217)')
    text=replace(text,'    env=np.minimum(env_old,old_form)',
        '    c8,margin8=coeff(3,80,0.,8.)\n'
        '    assert raw["alpha_E2"]==8. and raw["margen_FV_E2"]==margin8\n'
        '    grid8=c8*float(np.sqrt(E3**2+8*np.longdouble(E2)**2))*middle.P\n'
        '    env=np.minimum.reduce([env_old,old_form,grid8])')
    text=replace(text,'if n==80 and alpha==1.:continue','if n==80 and alpha in (1.,8.):continue')
    text=replace(text,'margen_FV=margin0),','margen_FV=min(margin0,margin8)),')
    ns=dict(__name__="cribado_actualizado",__file__=__file__)
    exec(compile(text,str(PRIOR),"exec"),ns)
    return ns

if __name__=="__main__":
    ns=build()
    ns["m"].m.cont.main(ns["study"],HERE/"resultado.json")
