"""Finite-basis convex screen for the commutator, with independent FV check."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.sparse import diags,eye
from scipy.sparse.linalg import eigsh,splu,LinearOperator
from scipy.interpolate import BSpline
from scipy.optimize import linprog

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"nucleo_rampa_corta_20261129"))
import comparar_rampa_corta as saved
v,d=saved.v,saved.d
core,face=v.core,v.face
CURVE_MAX=.028067409335108096

def design():
    base=v.change_window(1.,.10)[0]
    t=np.clip((d.g.r-12)/26,0.,1.)
    use=(t>0)&(t<1)
    knots=np.r_[[0.]*4,np.linspace(0.,1.,11)[1:-1],[1.]*4]
    B=BSpline.design_matrix(t,knots,3).toarray()*(16*t*t*(1-t)**2)[:,None]
    n=B.shape[1]
    rows,cols=core.comm.nonzero()
    inds=np.unique(rows); lo,hi=cols.min(),cols.max()+1
    support=np.arange(lo,hi)
    faceW=4*np.pi*d.loc.face[support[:-1]]
    nn=len(support)
    sw=d.o.sw[support]
    G=diags([-np.sqrt(faceW)/sw[:-1],np.sqrt(faceW)/sw[1:]],[0,1],shape=(nn-1,nn))
    K=(G.T@G+(.17-1e-10)*eye(nn)).tocsc()
    inv=splu(K)
    M=LinearOperator(K.shape,matvec=inv.solve)
    def comm(w):
        D=diags(w)
        return (core.o.T@D-D@core.o.T)[inds][:,support].tocsc()
    C0=comm(base)
    CB=[comm(col) for col in B.T]
    assert np.all(base[~use]==core.w[~use])
    baseline=d.g.A@base
    curvature=d.g.A@B
    active=np.flatnonzero(use)
    ccut=slice(active[0]-1,active[-1]+2)
    dif=np.diff(B,axis=0)
    db=np.diff(base)
    take=np.any(dif!=0,axis=1)
    safety=2e-12
    A=np.concatenate([dif[take],curvature[ccut],-curvature[ccut]],axis=0)
    b=np.r_[-db[take],CURVE_MAX-safety-baseline[ccut],CURVE_MAX-safety+baseline[ccut]]
    constr=np.c_[A,np.zeros(len(b))]
    objectives=[]
    rhs=[]
    initial=np.zeros(n)
    best=None
    trace=[]
    start=np.sin(.655*d.g.r[support])*sw
    for k in range(22):
        if k:
            ans=linprog(np.r_[np.zeros(n),1.],
                A_ub=np.vstack([constr,np.array(objectives)]),b_ub=np.r_[b,rhs],
                bounds=[(-.5,.5)]*n+[(0,None)],method="highs",
                options={"primal_feasibility_tolerance":1e-10,"dual_feasibility_tolerance":1e-10})
            assert ans.success,ans.message
            y=ans.x[:-1]
            low=float(ans.x[-1])
        else:
            y=initial;low=0.
        # Mix by at most 1e-6 toward a slightly smoother feasible ramp to
        # avoid treating LP roundoff as an admissible constraint violation.
        w=base+B@y
        if k:
            safe=v.change_window(1.,.12)[0]
            w=(1-1e-6)*w+1e-6*safe
        w[~use]=base[~use]
        C=comm(w)
        eig,W=eigsh(C.T@C,k=3,M=K,Minv=M,which="LA",tol=1e-10,v0=start)
        upper=float(np.sqrt(eig[-1]))
        admissible=np.max(np.diff(w))<=0 and np.max(abs(d.g.A@w))<=CURVE_MAX
        if best is None or admissible and upper<best[0]:
            best=(upper,w.copy())
        for x in W.T:
            xx=x/np.sqrt(x@(K@x))
            u=C@xx
            u/=np.linalg.norm(u)
            row=[float(u@(Ck@xx)) for Ck in CB]
            objectives.append([*row,-1.]);rhs.append(float(-u@(C0@xx)))
        trace.append(dict(iteracion=k,propuesta=upper,piso_LP=low,admisible=bool(admissible)))
    w=best[1]
    assert np.max(np.diff(w))<=0 and np.max(abs(d.g.A@w))<=CURVE_MAX
    D=diags(w);C=(core.o.T@D-D@core.o.T).tocsc()
    for a,b in zip(C.nonzero(),core.comm.nonzero(),strict=True):np.testing.assert_array_equal(a,b)
    old=core.w,core.diag,core.comm
    core.w,core.diag,core.comm=w,D,C
    try:m=face.metric()
    finally:core.w,core.diag,core.comm=old
    assert m["margen"]>0 and np.isclose(m["gamma"],best[0],rtol=2e-5)
    return dict(metrica=m,curvatura=float(np.max(abs(d.g.A@w))),curvatura_limite=CURVE_MAX,controles=trace,
                indices=active.tolist(),ventana=w[use].tolist())

if __name__=="__main__":
    z=design()
    (HERE/"perfil.json").write_text(json.dumps(z,separators=(",",":"),allow_nan=False)+"\n")
    print(z["metrica"]["gamma"],z["curvatura"], flush=True)
