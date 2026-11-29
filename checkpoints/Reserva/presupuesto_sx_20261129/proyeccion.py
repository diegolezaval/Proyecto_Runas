"""Candidato conjunto para la emisión Sx hacia E1, sin instalar en la marcha."""
import numpy as np
from scipy.linalg import cholesky, eigh
from scipy.sparse import bmat,csc_matrix
from scipy.sparse.linalg import splu

PAD=1+2e-10


def certify(K,resid,gap,Tnorm):
    # Symmetrization plus ||T||_F ||resid||_F/gap controls the computed inverse.
    # In phase both inputs and residuals are projected to u-perp.
    H=(K+K.T)/2
    peak=eigh(H,subset_by_index=[len(H)-1,len(H)-1],eigvals_only=True)[0]
    delta=2e-10+Tnorm*resid/gap
    cap=(peak+delta)*PAD
    r=cholesky((cap-delta)*np.eye(len(H))-H)
    error=np.linalg.norm(r.T@r+H-(cap-delta)*np.eye(len(H)),ord="fro")
    assert error < delta/4
    # Include observed factorization backward error in addition to inverse error.
    return float(np.sqrt(cap+PAD*error)),float(resid),float(error)


def setup(d,core):
    o=d.o
    n=core.n
    _,signed,_,_=d.floor_operator()
    v=csc_matrix(core.v[:,None])
    u=csc_matrix(core.u[:,None])
    amp=splu(bmat([[o.A,v],[v.T,csc_matrix([[-1/(4*o.om**2)]])]],format="csc"))
    phase=splu(bmat([[o.P,u],[u.T,None]],format="csc"))
    data=[]
    for sl in (*d.bands[:2],slice(d.bands[0].start,d.bands[1].stop)):
        cells=np.arange(sl.start,sl.stop)
        cells=cells[np.any(signed[cells]!=0,axis=(1,2))]
        weights=d.geometry()[0][1,cells]/core.w[cells]
        assert np.all(weights>0)
        cross=np.linalg.norm(weights[:,None]*signed[cells,1,:][:,[0,2]])
        cross2=np.linalg.norm(weights[:,None]*signed[cells,:,1][:,[0,2]])
        mixed=float(max(cross,cross2))
        m=len(cells)
        b=np.arange(m)
        T=np.zeros((2*n,2*m))
        T[cells,b]=weights*signed[cells,0,0]
        T[cells,b+m]=weights*signed[cells,2,0]
        T[cells+n,b]=weights*signed[cells,0,2]
        T[cells+n,b+m]=weights*signed[cells,2,2]
        a=amp.solve(np.vstack([T,np.zeros(2*m)]))[:-1]
        ra=T-o.A@a-4*o.om**2*core.v[:,None]*(core.v@a)
        ac=certify(T.T@a,np.linalg.norm(ra),o.gap,np.linalg.norm(T))
        rhs=np.zeros((n,m))
        rhs[cells,b]=weights*signed[cells,1,1]
        pj=rhs-core.u[:,None]*(core.u@rhs)
        y=phase.solve(np.vstack([pj,np.zeros(m)]))[:-1]
        y-=core.u[:,None]*(core.u@y)
        ry=pj-o.P@y
        ry-=core.u[:,None]*(core.u@ry)
        pc=certify(pj.T@y,np.linalg.norm(ry),o.gap,np.linalg.norm(pj))
        # Amplitude and phase columns inhabit disjoint output blocks, so
        # all four combinations of their signs give the same combined norm.
        ca=np.linalg.norm(T.T@o.kap)
        cb=np.linalg.norm(rhs.T@core.u)
        data.append(dict(n_celdas=m,amplitud=ac,fase=pc,
                         norma_carga=float(ca),norma_fase=float(cb), mixto=mixed,
                         mezcla=[mixed/np.sqrt(o.gap),mixed*np.linalg.norm(o.kap),mixed*np.linalg.norm(core.u)]))
    return data


def cap(data,cr):
    D,Q,B=[cr[k] for k in ("D","Q","beta")]
    def f(r):
        coeff=np.array([r["amplitud"][0],r["fase"][0]])
        shift=np.array([r["norma_carga"]*Q,r["norma_fase"]*B])*PAD
        triangle=max(coeff)*D+np.linalg.norm(shift)
        sq=coeff**2
        # Supremum of (a*d_a+c_a)^2+(b*d_b+c_b)^2 with d_a^2+d_b^2<=D^2.
        # Each multiplier strictly above both eigenvalues gives a bound.
        mu=max(sq)*(1+np.geomspace(.001,10,121))
        den=mu[:,None]-sq
        assert np.all(den>0)
        bound=mu*D*D+mu*np.sum(shift**2/den,axis=1)
        dual=np.sqrt(np.min(bound))*PAD
        mixed=r["mezcla"]@np.array([D,Q,B])
        return (min(triangle,dual)+mixed)*PAD
    return min(np.hypot(*(f(r) for r in data[:2]))*PAD,f(data[2]))
