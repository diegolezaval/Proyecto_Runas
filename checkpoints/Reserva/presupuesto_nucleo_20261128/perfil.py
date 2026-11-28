"""Calibración geométrica del conmutador; no instala un corte nuevo."""
import json
import numpy as np
from scipy.sparse import diags,eye
from scipy.linalg import cholesky_banded
import desglosar as m

def metrics():
    C,support,T=m.shape()
    d,o,core=m.d,m.o,m.core
    n=len(support)
    K=T+(.17-1e-10)*eye(n)
    I=eye(n)
    def check(A):
        square=(A.T@A).tocsc()
        def factor(g,reserve):
            M=g*g*K-square-reserve*I
            arr=np.zeros((3,n))
            for j in range(3):arr[j,:n-j]=M.diagonal(-j)
            return cholesky_banded(arr,lower=True), M
        lo,hi=0.,1.
        for _ in range(44):
            g=(hi+lo)/2
            try:factor(g,0.);hi=g
            except np.linalg.LinAlgError:lo=g
        g=1.00001*hi
        L,M=factor(g,1e-9)
        l=diags([L[j,:n-j] for j in range(3)],[0,-1,-2],shape=(n,n))
        residual=float(abs(M-l@l.T).sum(axis=1).max())
        rounding=128*np.finfo(float).eps*(1+abs(g*g*K).sum(axis=1).max()+abs(square).sum(axis=1).max())
        margin=1e-9-residual-rounding
        assert margin>0
        return g,margin
    control,_=check(C)
    t=np.clip((d.g.r-12)/26,0.,1.)
    ref_curve=float(np.max(abs(d.g.A@core.w)))
    results=[]
    old_rows,old_cols=core.comm.nonzero()
    for a in (.1,.15,.2,.25,.3,.35,.4):
        s=np.minimum(t,1-t)
        y=np.minimum(s/a,1.)
        p0=np.where(s<a,a*(y**3-.5*y**4),(s-a/2))/(1-a)
        w=np.where(t<=.5,1-p0,p0)
        assert np.all((w>=0)&(w<=1)) and np.all(np.diff(w)<=0)
        assert np.array_equal(w[(t==0)|(t==1)],core.w[(t==0)|(t==1)])
        wmat=diags(w)
        M=(o.T@wmat-wmat@o.T).tocsc()
        ri,cj=M.nonzero()
        np.testing.assert_array_equal(ri,old_rows)
        np.testing.assert_array_equal(cj,old_cols)
        g,margin=check(M[np.unique(ri)][:,support])
        results.append(dict(rampa=a,gamma=g,margen=margin,conmutador_relativo=g/control,
            curvatura=float(np.max(abs(d.g.A@w))),curvatura_relativa=float(np.max(abs(d.g.A@w))/ref_curve)))
    return dict(gamma_control=control,curvatura_control=ref_curve,perfiles=results,
        uso="Comparación geométrica únicamente. Cambiar W obliga a recalcular proyecciones, cargas, cajas, fuerzas y D; las trazas viejas no certifican la variante.")

if __name__=="__main__":
    packet=metrics()
    (m.HERE/"perfil.json").write_text(json.dumps(packet,indent=2,ensure_ascii=False)+"\n")
    print(packet)
