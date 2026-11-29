"""Causal double pass for the two checked exterior bands."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import json,sys
import numpy as np
HERE=Path(__file__).resolve().parent
BOOK=HERE.parent/"dual_29625_20261129"
spec=spec_from_file_location("control_lp_publicado",BOOK/"cribar_lp.py")
lp=module_from_spec(spec);spec.loader.exec_module(lp)
m,d,regional=lp.native,lp.d,lp.regional
MOTOR=HERE/"motor.py"
impl=spec_from_file_location("motor_de_masas_simultaneas",MOTOR)
variant=module_from_spec(impl);impl.loader.exec_module(variant)
N=163
P=1+2e-10


class Extended:
    first=N

    def __init__(self):
        self.s=d.bands[3].start
        self.o=d.bands[4].start
        self.V=d.floor_operator()[0]
        self.floor=np.zeros(d.g.n)
        self.floor[self.s:self.o]=.17-1e-10
        self.floor[self.o:]=.189
        self.checked={}
        p=sys.modules["medir_integral"]
        self.params=np.asarray(p.rep.params[3],np.longdouble)
        self.cf=np.stack([p.coefficient(3,*row)[0] for row in p.rep.params[3]])
        self.since=p.rep.last
        assert N<=self.since<=237

    def check_floor(self,j,signed):
        H=self.V[self.s:]+d.blocks(signed[:,self.s:])
        I=np.eye(3)
        norm=abs(H).sum(axis=2).max(axis=1)
        guard=2e-10*(1+norm)
        B=H-(self.floor[self.s:]+guard)[:,None,None]*I
        L=np.linalg.cholesky(B)
        res=abs(B-L@L.transpose(0,2,1)).sum(axis=2).max(axis=1)
        gap=guard-res-5e-12*(1+norm)
        assert np.all(gap>0)
        self.checked[j]=float(gap.min())

    def masses(self,j,W,models,X,gain,cap,first,second,previous):
        assert j>=self.first and self.checked[j]>0
        assert np.all(second<=first*(1+1e-13))
        weights=[M["w"] for M in models]
        u=np.stack(weights)
        narrow=u.copy()
        narrow[:,:self.o]=0.
        w=np.vstack([W,narrow,u*self.floor])
        b=np.r_[X**2,P*first**2/.189,P*second**2]
        g=gain*gain
        tests=[regional.certified(w,b,wi*g,cap,3 if k==0 else 4,True)
                      for k,wi in enumerate([W[3],W[4],*weights])]
        assert min(z[1] for z in tests)>=0
        use=np.minimum(previous,[z[0] for z in tests])
        return use,dict(antes=previous.tolist(),despues=use.tolist(),
                         E6E7_previo=second.tolist(),piso=self.checked[j],
                         margen_dual=float(min(z[1] for z in tests)))

    def middle(self,j,e3,x3,e4_original):
        if j<self.since:return np.inf
        E,X,neighbor=map(np.longdouble,(e3,x3,e4_original))
        v=np.sqrt(E**2+self.params[:,1]*X**2+self.params[:,2]*neighbor**2)
        return float((self.cf*np.asarray(v,float)[:,None]*(1+2e-12)).min(axis=0).max())


def study(step,march,table):
    _,old,baseline=lp.archive_state()
    control=lp.scan.packet(BOOK)["causal"]
    gate=lp.scan.packet(HERE.parent/"dos_bandas_2975_20261129")
    end=control["ultima"]
    assert end==gate["control"] and gate["recorte_fijo_suficiente"]
    frozen=end["punto"].copy()
    frozen[3:]=[z["cota"] for z in gate["ajustes"]["96"]["evaluacion"]]
    assert np.all(np.maximum(frozen,end["entrada"])<=end["radios"])
    cert0=regional.certified
    def restored(*args):
        f=sys._getframe(1)
        if f.f_code.co_filename in (lp.SRC,str(MOTOR)) and f.f_code.co_name=="transform" and f.f_locals["j"]>=221:
            args=(*args[:-1],True)
        return cert0(*args)
    def collect(mode,ext=None):
        archive=control if ext is not None else old
        regional.certified=restored
        try:
            if ext is None:
                result,states,logs,guide=m.run(step,march,table,baseline,archive,mode)
            else:
                result,states,logs,guide=variant.run(step,march,table,baseline,archive,mode,extension=ext)
        finally:regional.certified=cert0
        seq=json.loads(json.dumps(list(states.values()),allow_nan=False))
        for a,b in zip(seq,seq[1:]):
            assert a["aceptado"]
            np.testing.assert_array_equal(a["punto"],b["entrada"])
        return dict(prefijo=result["prefijo"],ultima=seq[-1],filas=seq,
                    prueba=guide,detalles=list(logs.values()))
    control0=collect("causal")
    assert control0["filas"]==control["filas"] and control0["detalles"]==control["detalles"]
    print("control",control0["prefijo"],len(control0["filas"]),flush=True)
    out=dict(control=dict(prefijo=control0["prefijo"],filas=len(control0["filas"]),ultima=end),
             cierre_archivado=frozen,activacion=(N+1)*d.h)
    # Both candidates are tested: fixed radii are a stricter control, not a
    # pretext to force them through if only the adaptive selector can pass.
    out["radio_fijo"]=collect("radio_fijo",Extended())
    print("fijo",out["radio_fijo"]["prefijo"],out["radio_fijo"]["ultima"]["punto"],flush=True)
    out["causal"]=collect("causal",Extended())
    print("causal",out["causal"]["prefijo"],out["causal"]["ultima"]["t"],out["causal"]["ultima"]["punto"],flush=True)
    for a in (out["radio_fijo"],out["causal"]):
        assert len(a["filas"])>N and a["filas"][:N]==control["filas"][:N]
        assert a["detalles"][N]["masa_extendida"] is not None
        for j,r in enumerate(a["filas"]):
            if a["detalles"][j]["masa_extendida"] is not None:
                z=a["detalles"][j]["masa_extendida"]
                assert np.all(np.asarray(z["despues"])<=z["antes"])
            if r["aceptado"]:
                assert np.all(np.maximum(r["punto"],r["entrada"])<=r["radios"])
    assert all(a["radios"]==b["radios"] for a,b in zip(out["radio_fijo"]["filas"],control["filas"],strict=False))
    return out

if __name__=="__main__":
    m.cont.main(study,HERE/"resultado.json")
