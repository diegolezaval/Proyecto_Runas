"""Frozen E1 feedback audit with separate reference, temporal and error terms."""
import gzip, hashlib, json, sys
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import numpy as np

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent/"caras_forma_fv_20261129"
spec=spec_from_file_location("caras_fv_archivadas",PARENT/"cribar.py")
face=module_from_spec(spec)
spec.loader.exec_module(face)
prior,ref,audit,d,cont=face.prior,face.ref,face.audit,face.d,face.cont
q=ref.q
ext=q.ext
B=q.blocks.q.bloques
P=1+9e-11
zones=("nucleo","transicion","60_previa","media","exterior")


def packet(where):
    rec=json.loads((where/"RECUPERACION.json").read_text())
    if "partes" in rec:
        raw=gzip.decompress(b"".join((where/n).read_bytes() for n in rec["partes"]))
    else:raw=(where/"resultado.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==rec["sha256"]["resultado.json"]
    return json.loads(raw)


def block_non(ext,centre,width,radius,units):
    # Mixed polynomial Simpson increment, plus the trilinear increment
    # with the conservative norm of the whole canonical coordinate box.
    box=np.broadcast_to(radius[:,None],centre.shape)
    f=d.p.f
    x,b,y=centre.T; dx,db,dy=width.T
    ux,ub,uy=(.5*box).T
    lam,h=d.p.m.quartic,d.p.m.mixed
    ax=2*(abs(f+x)+dx)*ux+box[:,0]**2/3
    ab=2*(abs(b)+db)*ub+box[:,1]**2/3
    z=abs(h*(d.p.z+y))
    dk=2*lam*(ax+ab)+z*uy+h*dy*uy+h*box[:,2]**2/6
    sq=np.sqrt(2)
    amp=4*lam*((abs(f+x)+dx)*ub+(abs(b)+db)*ux+box[:,0]*box[:,1]/3)
    xz=sq*(z*ux+h*((abs(f+x)+dx)*uy+dy*ux+box[:,0]*box[:,2]/3))
    bz=sq*(z*ub+h*((abs(b)+db)*uy+dy*ub+box[:,1]*box[:,2]/3))
    M=d.blocks(np.array([dk+4*lam*ax,amp,xz,dk+4*lam*ab,bz,h*(ax+ab)]))
    spectral=np.linalg.eigvalsh(M)[:,-1]
    assert np.all(spectral>=0)
    tri=abs(d.p.m.trilinear)*np.linalg.norm(units)*radius/np.sqrt(3)
    return (spectral+tri)*P


def study(step,march,table):
    parent=packet(PARENT)
    gr=packet(prior.HERE)
    earlier=packet(ref.HERE)
    n=gr["filas"]
    gcap=parent["contrastes"]["matriz_meseta_completa"]["geometria"]["gamma"]
    dis=np.asarray(gr["nucleo"]["emisiones"],dtype=object)[:,2].astype(float)
    weights,_=d.geometry()
    W=weights**2
    areas=np.repeat(np.arange(5),np.diff(d.indices))
    active=areas<2
    units=np.array([np.sqrt(2),np.sqrt(2),1.])
    us=np.linalg.norm(units)
    mem,rows,report={},{},{}
    src0,adv0,joint0,solve0,assemble0=d.sources,d.Comparison.advance,ext.joint,cont.solve,audit.assemble

    def source(*args,**kw):
        for row in src0(*args,**kw):
            mem["source"]=row
            yield row

    def advance(self,*a,**kw):
        mem.pop("pair",None)
        return adv0(self,*a,**kw)

    def joint(w,pair,x):
        mem["pair"]=(np.copy(pair[0]),np.copy(pair[1]))
        return joint0(w,pair,x)

    def solve(*a,**kw):
        obs=kw["budget_observer"]
        def observe(state,best,rem,jump,op,row,cr,ok):
            j=len(state.rows)-1
            now=state.rows[-1]
            r=np.asarray(now["volumen"])
            row1=mem["source"]
            assert row1[2]["t"]==row["t"]
            signed,centre,width=row1[3],row1[-2],row1[-1]
            # The solve-local ladder is the trial that produced the observed row.
            f=sys._getframe(1)
            assert f.f_code is solve0.__code__
            rad=np.asarray(f.f_locals["radius"])
            radius=rad[areas]
            mass=(d.o.sw*us*radius)*P
            cx=d.bands[2].start
            K=d.blocks(signed[:,:cx])
            centre_gain=np.zeros(d.g.n)
            centre_gain[:cx]=np.linalg.eigvalsh(K).__abs__().max(axis=1)*P
            # Time-only remainder (same temporal width) and separate error term.
            temp=B.gain(ext,centre,width,np.zeros_like(radius),units)*P
            increment=block_non(ext,centre,width,radius,units)
            full=B.gain(ext,centre,width,us*radius,units)*P+centre_gain
            sep=(centre_gain+temp+increment)*P
            candidate=np.minimum(full,sep)
            # Original local pair may already be tighter. If absent, the
            # independent nonnegative spectral bounds apply on every cell.
            gold,lold=mem.get("pair",(candidate,candidate*mass))
            boxsq=np.minimum(mass**2,np.divide(lold*lold,gold*gold,out=mass**2,where=gold>0))*P
            # A local cap from a matrix norm is NOT an upper bound on the error
            # mass. Keep the independent broadcast-radius cap; use lold as
            # an output cap only when computing a current, not altered, gain.
            del boxsq
            def dual(g,cells=None,output=None):
                u=mass**2
                if output is not None:
                    u=np.minimum(u,np.divide(output**2,g**2,out=u.copy(),where=g>0))*P
                obj=W[1]*g*g
                if cells is not None:obj=np.where(cells,obj,0.)
                return ext.dual(W,r*r,obj,u,1)[0]
            base=float(now["fuerza_resto"][1])
            G=np.minimum(candidate,gold)
            L=np.minimum(G*mass,lold)
            actual=dual(G,output=L)
            regional=[]
            for k in range(2):
                cell=areas==k
                regional.append([dual(centre_gain,cell),dual(temp,cell),dual(increment,cell),dual(G,cell,L)])
            # Counterfactual duals rebuilt from the coefficient matrices;
            # do not subtract a component from a nonlinear minimum.
            hypot={}
            for name,cell in (("nucleo",areas==0),("transicion",areas==1),("ambas",active)):
                g=np.where(cell,np.minimum(G,(centre_gain+temp)*P),G)
                l=np.where(cell,np.minimum(lold,g*mass),L)
                hypot[name]=min(base,dual(g,output=l))
            rows[j]=dict(t=row["t"],radio=rad.tolist(),X=r.tolist(),salto=jump,
                        aplicada=base,bloques=min(base,actual),sin_incremento=hypot,regiones=regional)
            obs(state,best,rem,jump,op,row,cr,ok)
        kw["budget_observer"]=observe
        return solve0(*a,**kw)

    def finish(log,raw,kernels,banks,coef):
        initial=assemble0(log,raw,kernels,banks,coef)
        assert set(rows)==set(range(n))
        controls=np.asarray([earlier["emisiones"][j]["E1"][1] for j in range(n)])
        np.testing.assert_array_equal(controls,[rows[j]["aplicada"] for j in range(n)])
        jumps=np.asarray([rows[j]["salto"] for j in range(n)])
        np.testing.assert_array_equal(jumps,[v["salto"] for v in raw])
        E=np.asarray([v["E1"] for v in raw])
        old=np.asarray([v["caras"] for v in log])
        I,Z=np.asarray([v["trabajo"] for v in log]).T
        forces=np.asarray([v["F"] for v in log]); rem=np.asarray([v["no_lineal"] for v in log])
        last=log[-1]; ca,cq,cb=coef
        def work(f):
            p=audit.pad
            return np.minimum(forces+rem+f,p*(forces+p*np.hypot(I,Z+f)))
        work0=work(old)
        def point(face0):
            D=np.cumsum(d.h*(work0-work(face0)))
            ph=0.
            for a,v in zip(log,D):
                c,_,s=a["coef_fase"]
                ph=0. if a["rama_beta"]=="volumen" else s*(ph+d.h*c*v)
            return float(audit.pad*np.max(ca*(last["D"]-D[-1])+np.hypot(cq*last["Q"],cb*(last["beta"]-ph))))
        def simulate(emission):
            delta=controls-emission
            discounts=np.zeros(n)
            for j in range(n):
                hops=np.r_[np.cumprod(jumps[j:0:-1])[::-1],1.]
                discounts[j]=(hops*kernels[:j+1,1][::-1]) @ delta[:j+1]
            ev=np.minimum(old,gcap*np.maximum(E-dis-discounts,0.))
            return point(ev),float(discounts[-1])
        audit.same(simulate(controls)[0],parent["contrastes"]["matriz_meseta_completa"]["gamma_y_Gram"])
        result={}
        latest=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]*kernels[:n,1][::-1]
        for name in ("bloques","nucleo","transicion","ambas"):
            v=np.asarray([rows[j]["bloques"] if name=="bloques" else rows[j]["sin_incremento"][name] for j in range(n)])
            zs={}
            for h in (32,96,n):
                u=controls.copy();u[-h:]=v[-h:]
                p,e=simulate(u)
                zs[str(h)]=dict(cota=p,ahorro_E1=e,fraccion_resto=float(e/(latest[-h:]@controls[-h:])))
            result[name]=zs
        targets={str(h):ref.required(lambda f:simulate(np.r_[controls[:-h],(1-f)*controls[-h:]])[0],d.tube)
                 for h in (32,96,n)}
        regional=np.asarray([rows[j]["regiones"] for j in range(n)])
        report.update(control=simulate(controls)[0],nueva=result,objetivo_uniforme=targets,
                      cotas_regionales={str(h):np.tensordot(latest[-h:],regional[-h:],1).tolist() for h in (32,96,n)},
                      regional_orden=["centro_firmado","variacion_temporal","incremento_error","cota_conjunta"],
                      regiones=list(zones[:2]),E1_resto_control=float(latest@controls))
        return initial

    d.sources,d.Comparison.advance,ext.joint,cont.solve,audit.assemble=source,advance,joint,solve,finish
    try:control=face.study(step,march,table)
    finally:d.sources,d.Comparison.advance,ext.joint,cont.solve,audit.assemble=src0,adv0,joint0,solve0,assemble0
    assert json.loads(json.dumps(control,allow_nan=False))==parent
    return dict(prefijo=parent["prefijo"],rechazo=parent["rechazo"],filas=n,
        exterior_congelado=parent["exterior_congelado"],**report,traza=list(rows.values()))


if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
