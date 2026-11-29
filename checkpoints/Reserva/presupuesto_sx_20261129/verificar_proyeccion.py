"""Controles fabricados de magnitud, orden canónico y cuatro combinaciones de signos."""
import json
import numpy as np
from auditar_sx import cv, d, proyeccion


def main():
    o,core=d.o,cv.core
    profile=json.loads((cv.HERE/"perfil.json").read_text())
    w0=core.w
    core.w=core.w.copy()
    core.w[profile["indices"]]=profile["ventana"]
    try:
        const=proyeccion.setup(d,core)
        _,S,_,_=d.floor_operator()
        sl=np.flatnonzero(np.any(S!=0,axis=(1,2)))
        assert sl[-1]<d.bands[1].stop
        mask=d.geometry()[0][1,sl,None]/core.w[sl,None]
        r=d.g.r
        rng=np.random.default_rng(20261129)
        ratio=[]
        for i in range(54):
            scale=rng.uniform(1,12)
            f=np.exp(-(r/scale)**2)
            x=f[:,None]*np.cos(r[:,None]*rng.uniform(0,.4,(1,3)))*rng.normal(size=(1,3))
            if i%3==1:x[:,1]=0.
            if i%3==2:x[:,[0,2]]=0.
            a=np.r_[x[:,0],x[:,2]]
            b=x[:,1]-core.u*(core.u@x[:,1])
            D=np.sqrt(a@o.C(a)+b@(o.P@b))
            Q,B=rng.uniform(0,2,2)*D
            maxnorm=0.
            gain=proyeccion.cap(const,dict(D=D,Q=Q,beta=B))
            for s in [-1,1]:
                for t in [-1,1]:
                    aa,az=np.split(a+s*o.kap*Q,2)
                    z=np.column_stack([aa,b+t*core.u*B,az])
                    value=np.linalg.norm(mask*np.einsum("nij,nj->ni",S[sl],z[sl]))
                    maxnorm=max(value,maxnorm)
            assert maxnorm<=gain,(i,maxnorm,gain)
            ratio.append(maxnorm/gain)
        print(f"{4*len(ratio)} controles; máximo valor/cota {max(ratio):.9f}")
    finally:
        core.w=w0

if __name__=="__main__":
    main()
