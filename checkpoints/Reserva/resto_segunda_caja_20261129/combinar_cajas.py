"""Earlier first pass and a separate second pass, with fully recomputed history."""
from pathlib import Path
import json,sys
import numpy as np
import cribar_segunda_caja as s
import anticipar_caja_fija as f
m,p,d,cont,ext=s.m,s.p,s.d,s.cont,s.ext

def study(step,march,table,fixed,preserve_prefix=True):
    init,j0=cont.solve,ext.joint
    bank=p.banks()
    mem={}
    records={}
    def joint(w,pair,x):
        mem["pair"]=pair
        return j0(w,pair,x)
    def solve(*args,**kw):
        original=kw["box_observer"]
        def reference(centre,width):
            mem["model"]=original.__self__
            return original(centre,width)
        def refiner(j,radii,current):
            if j<s.START:return False
            ref=type("Transfer",(object,),{})()
            ref.m=mem["model"]
            ref.units=np.array([np.sqrt(2),np.sqrt(2),1.])
            G,L=mem["pair"]
            g,l=s.box_caps(bank,ref,radii,G,L,current["volumen"],current["energia"])
            assert np.all(g<=G) and np.all(l<=L)
            records[j]=dict(E_provisional=current["energia"],X_provisional=current["volumen"],
                radios=radii.tolist(),celdas_ganancia_reducida=int(np.sum(g<G)))
            G[:],L[:]=g,l
            return True
        kw.update(box_observer=reference,post_feedback_refiner=refiner)
        return init(*args,**kw)
    cont.solve,ext.joint=solve,joint
    start0=m.START
    try:
        if fixed:
            run=f.study(step,march,table)
        else:
            m.START=ext.FIRST
            run=m.study(step,march,table,preserve_prefix=preserve_prefix)
    finally:
        m.START,cont.solve,ext.joint=start0,init,j0
    return dict(run,segunda_pasada={str(j):row for j,row in records.items()})

if __name__=="__main__":
    frozen="--fijo" in sys.argv
    if not frozen:
        q=json.loads((s.HERE/"combinacion_fija.json").read_text())
        assert q["prefijo"]>=s.BASE["ultima"]["t"]
    cont.main(lambda a,b,c:study(a,b,c,frozen),s.HERE/("combinacion_fija.json" if frozen else "causal.json"))
