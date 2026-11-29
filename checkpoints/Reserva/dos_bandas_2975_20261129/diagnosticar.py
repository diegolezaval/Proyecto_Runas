"""Joint frozen-budget audit of both rejected exterior bands."""
import json,sys
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np
HERE=Path(__file__).resolve().parent
priorfile=HERE.parent/"dual_29625_20261129"/"cribar_lp.py"
sp=spec_from_file_location("lp29625_publicado",priorfile)
lp=module_from_spec(sp);sp.loader.exec_module(lp)
m,d,q,regional=lp.native,lp.d,lp.q,lp.regional
J=237
WINDOWS=(1,4,16,32,96)
START=J+1-max(WINDOWS)
SRC=lp.SRC
MIDDLE=str(HERE.parent/"jacobiano_integrado_20261128"/"medir_integral.py")
P=lp.P


def cap_form(c, E, X, A, b):
    n=np.sqrt(E**2+A[:,1]*X**2+A[:,2]*b**2)
    return c*np.asarray(n,float)[:,None]*(1+2e-12)


def study(step,march,table):
    _, old, baseline=lp.archive_state()
    control=lp.scan.packet(lp.HERE)["causal"]
    assert len(control["filas"])==J+1 and control["primera_j"]==221
    src0=d.sources
    cert0=regional.certified
    orig=sys.getprofile()
    rows={}; saved={}; floor={}
    V=d.floor_operator()[0]
    start=d.bands[3].start; outer=d.bands[4].start
    phi0=.17-1e-10
    ell=np.zeros(d.g.n);ell[start:outer]=phi0;ell[outer:]=.189
    def sources(*a,**kw):
        for z in src0(*a,**kw):
            j=round(z[2]["t"]/d.h)-1
            if j>=START:
                C=V[start:]+d.blocks(z[3][:,start:])
                A=C-ell[start:,None,None]*np.eye(3)
                reserve=2e-10*(1+abs(C).sum(axis=2).max(axis=1))
                B=A-reserve[:,None,None]*np.eye(3)
                L=np.linalg.cholesky(B)
                res=abs(B-L@L.transpose(0,2,1)).sum(axis=2).max(axis=1)
                gap=reserve-res-5e-12*(1+abs(C).sum(axis=2).max(axis=1))
                assert np.all(gap>0)
                floor[j]=float(min(gap))
            yield z
    def restored(*args):
        f=sys._getframe(1)
        if f.f_code.co_filename==SRC and f.f_code.co_name=="transform" and f.f_locals["j"]>=221:
            args=(*args[:-1],True)
        return cert0(*args)
    def profile(f,event,value):
        if event!="return":return
        z=f.f_locals; path=f.f_code.co_filename; name=f.f_code.co_name
        if path==MIDDLE and name=="point" and value is not None and z["j"]==J:
            middle=z["middle"]
            A=np.asarray(z["rep"].params[3],np.longdouble) if "rep" in z else np.asarray(f.f_globals["rep"].params[3],np.longdouble)
            saved["middle"]=(z["forms"][3],A,middle.coeff,np.asarray(f.f_globals["work"].ext.lambdas),
                      dict(middle.details),float(value[3]),z["state"].inv[3],z["state"].vol[3],z["state"].res[3])
        if path!=SRC:return
        if name=="point" and value is not None and z["j"]==J:
            saved["last"]={k:z[k] for k in ("E","X","models","bank","fterms")}
            saved["actual"]=value.copy()
        if name!="transform":return
        j=z["j"]
        C=z["self"]; cur=z["cur"];mem=z["mem"]
        F=np.linalg.norm(C.shapes*z["best"],axis=1)
        fb=np.asarray(cur["fuerza_resto"]);S=np.asarray(cur["cota_Sx"])
        numeric=[mem["pos"],mem["vel"]]
        before=np.r_[fb[3],z["chosen"]]
        e4h=C.history[-1][4] if z["pending"] is None else z["pending"][0][4]
        scale=e4h/(F[4]+before[1]+S[4]) if F[4]+before[1]+S[4] else 1.
        comps=[np.r_[F[3],fb[3],S[3],numeric],np.r_[scale*np.array([F[4],before[1],S[4]]),numeric]]
        for k,(Fx,_,Sx,__,ker) in enumerate(z["eff"]):
            comps.append(np.r_[Fx,before[k+2],Sx,numeric])
        actual=np.array(comps)
        candidate=before.copy()
        if j>=START and z["pair"] is not None:
            W=z["W"]; models=z["models"];g2=z["gain"]**2;u=z["u"]
            # Two additional constraints on a strictly larger region, plus
            # the previous constraints on the exterior. No inner mass charged.
            masks=np.stack([M["w"].copy() for M in models])
            masks[:,:outer]=0.
            w=np.vstack([W,masks,ell*models[0]["w"],ell*models[1]["w"]])
            b=np.r_[np.asarray(cur["volumen"])**2,(1+2e-10)*z["first"]**2/.189,
                       (1+2e-10)*np.asarray(mem["energias"])**2]
            for k,w0 in enumerate([W[3],W[4],*[M["w"] for M in models]]):
                ans,gap=cert0(w,b,w0*g2,u,3 if k==0 else 4,True)
                assert gap>=0 and floor[j]>0
                candidate[k]=min(candidate[k],ans)
        discount=(before-candidate)*np.array([1.,scale,1.,1.])
        rows[j]=dict(t=float((j+1)*d.h),salto=float(mem["jump"]),emision=actual.tolist(),
                     realim=before.tolist(),recorte=discount.tolist(),E4_provisional=z["oldE4"],
                     piso=floor.get(j))
        if j==J:
            saved["kernels"]=np.column_stack([C.E[:J+1,3][::-1]*z["jm"]/P,
                C.E[:J+1,4][::-1]*z["jm"]/P,
                z["eff"][0][4],z["eff"][1][4]])
            saved["scale"]=1+2e-10 if z["pending"] is not None else 1.
    d.sources= sources
    regional.certified=restored
    sys.setprofile(profile)
    try:result,states,details,_=m.run(step,march,table,baseline,old,"causal")
    finally:
        sys.setprofile(orig);regional.certified=cert0;d.sources=src0
    assert result["prefijo"]==control["prefijo"]
    assert json.loads(json.dumps(list(states.values()),allow_nan=False))==control["filas"]
    assert json.loads(json.dumps(list(details.values()),allow_nan=False))==control["detalles"]
    assert set(rows)==set(range(J+1))
    end=control["ultima"]
    bounds=np.r_[end["E"][3:],[end["E6"],end["E7"]]]
    K=saved["kernels"]
    K[:,1]*=saved["scale"]
    hist=np.asarray([rows[j]["emision"] for j in range(J+1)])
    totals=(K[:,:,None]*hist).sum(axis=0)
    np.testing.assert_allclose(totals.sum(axis=1),bounds,rtol=7e-12,atol=1e-22)
    fm,A,cm,lam,det,native3,ci,cv,cr=saved["middle"]
    s=saved["last"]
    X=np.asarray(end["X"],np.longdouble)
    last4=rows[J]["E4_provisional"]
    def mid(v,x3,e4):
        xx=np.longdouble(x3);ee=np.longdouble(v)
        mix=cap_form(fm,ee,xx,A,np.longdouble(e4))
        a=(cm[0]*v*(1+1e-12))[None,:]
        if det["uso_lambda"]:
            a=cm*np.hypot(v,np.sqrt(lam)*x3)[:,None]*(1+1e-12)
        # The historical implementation takes minimum of maxima, not
        # maximum of the combined per-cell minimum between these families.
        limits=[float(ci*x3),float(cv*x3+cr*v),float(a.min(axis=0).max()),float(mix.min(axis=0).max())]
        family=int(np.argmin(limits))
        shape=(mix if family==3 else a)
        k=int(np.argmax(shape.min(axis=0)))
        r=None if family<2 else float(d.g.r[d.bands[3]][k])
        return dict(cota=min(limits),familia=["masa","gradiente","energia_medio","mixta"][family],
                  r=r,forma=None if family<2 else int(shape[:,k].argmin()),familias=limits)
    def both(v,x3=X[3],x4=X[4],e4=last4):
        t={**s,"E":s["E"].copy(),"X":s["X"].copy()}
        t["E"][3]=v[0];t["X"][4]=x4
        return [mid(v[0],x3,e4),lp.envelope(t,v[1:])]
    a=both(bounds)
    np.testing.assert_allclose([z["cota"] for z in a],end["punto"][3:],rtol=2e-15,atol=1e-24)
    # Keep frozen provisional E4 independent of the last committed row.
    # Whole-window scenarios reduce that provisional only with past savings.
    windows={}
    disc=np.asarray([rows[j]["recorte"] for j in range(J+1)])
    def find(fn,band):
        if fn(1)[band]["cota"]>d.tube:return None
        lo,hi=0.,1.
        for _ in range(46):
            m=(lo+hi)/2
            if fn(m)[band]["cota"]<=d.tube:hi=m
            else:lo=m
        return hi
    for count in WINDOWS:
        j0=J+1-count
        savings=(K[j0:]*disc[j0:]).sum(axis=0)
        pv=(K[j0:J,1]*disc[j0:J,1]).sum()/saved["scale"]
        available=(K[j0:]*hist[j0:,:,1]).sum(axis=0)
        prev=(K[j0:J,1]*hist[j0:J,1,1]).sum()/saved["scale"]
        def alt(f):
            return both(bounds-f*savings,e4=last4-f*pv)
        def hypot(f):
            return both(bounds-f*available,e4=last4-f*prev)
        necessary=[find(hypot,k) for k in (0,1)]
        windows[str(count)]=dict(ahorros=savings.tolist(),recorte_E4_provisional=float(pv),
               evaluacion=alt(1.),realimentacion_disponible=available.tolist(),
               recorte_rel_teorico=necessary)
    singles={}
    for k,label in enumerate(("E3","E4","E6","E7","X3","X4")):
        def reduce(f):
            v=bounds.copy(); z=X.copy(); p=last4
            if k<4:
                v[k]*=1.-f
                if k==1:p*=1.-f
            else:z[k-1]*=1.-f
            return both(v,z[3],z[4],p)
        singles[label]=[find(reduce,b) for b in (0,1)]
    report=dict(control=end,bandas=a,fuentes=totals.tolist(),ajustes=windows,
            umbral_fraccion_aislada=singles,recorte_fijo_suficiente=any(
                all(z["cota"]<=d.tube for z in s["evaluacion"]) for s in windows.values()),
            filas=[rows[j] for j in range(J+1)])
    print(json.dumps({k:v for k,v in report.items() if k not in ("filas",)}),flush=True)
    return report

if __name__=="__main__":
    m.cont.main(study,HERE/"resultado.json")
