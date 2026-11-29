"""Activa solo el mínimo de Sx hacia E1; exige primero el cribado favorable."""
import json
import numpy as np
import auditar_sx as audit

cv, d, cont = audit.cv, audit.d, audit.cont
HERE=audit.HERE


def study(step,march,table):
    study=json.loads((HERE/"resultado.json").read_text())
    comparison=study["proyeccion"]["contrastes"]
    audit0=study["auditoria"]
    n=audit0["n_filas"]
    assert comparison[str(n)]["punto"] <= d.tube
    cls=cv.audit.current.old.start.fb.sx.Refiner
    caps0=cls.caps
    geometry=[]
    counts={}
    def collect(self,j,radii,current,cr):
        old=caps0(self,j,radii,current,cr)
        if old is None:
            return old
        if not geometry:
            geometry.extend(audit.proyeccion.setup(d,cv.core))
            assert json.loads(json.dumps(geometry))==study["proyeccion"]["constantes"]
        new=old.copy()
        new[1]=min(old[1],audit.proyeccion.cap(geometry,cr))
        np.testing.assert_array_equal(new[[0,2,3,4]],old[[0,2,3,4]])
        counts[j]=[float(old[1]),float(new[1])]
        self.after=new.copy()
        return new
    cls.caps=collect
    try:
        profile=json.loads((cv.HERE/"perfil.json").read_text())
        out=cv.trial(step,march,table,profile,False)
    finally:
        cls.caps=caps0
    assert geometry
    return dict(ensayo=out,techo_por_fila=counts,
                cribado=comparison[str(n)],base_prefijo=audit0["prefijo"])


if __name__=="__main__":
    cont.main(study,HERE/"marcha.json")
