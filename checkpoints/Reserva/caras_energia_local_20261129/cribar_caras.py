"""Transport a weighted comparison energy for the existing commutator support."""
from pathlib import Path
from types import SimpleNamespace
from importlib.util import module_from_spec,spec_from_file_location
import sys
import json
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"diagnostico_2925_20261129"))
import diagnosticar as ledger
m,d,q,audit=ledger.m,ledger.d,ledger.q,ledger.audit
proj=m.scan.prior.proj
core=m.scan.prior.core
cls=m.scan.prior.cls
P=1+5e-10
N=234
SPLITS=(10.,11.,11.5)
oldfile=HERE.parent/"contraste_local_2925_20261129"/"cribar.py"
spec=spec_from_file_location("dual_regional_archivo",oldfile)
regional=module_from_spec(spec)
spec.loader.exec_module(regional)
PROFILES=((.5,.5),(.35,.5),(.65,.5),(.8,.5),(.5,.35),(.5,.65))
WINDOWS=(32,55,96)


def rate(w):
    edge=d.loc.face[:-1]*np.diff(w)**2/(w[:-1]+w[1:])
    return float(.5*np.sqrt(max((np.r_[edge,0]+np.r_[0,edge])/(d.g.w*w))))


def prepare(control):
    W,base=d.geometry()
    old=W[1]
    signed=d.floor_operator()[1]
    support=np.flatnonzero(np.any(signed!=0,axis=(1,2)))
    r=d.g.r
    rcut=[int(np.searchsorted(r,x)) for x in SPLITS]
    cuts=np.r_[0,rcut,int(support[-1])+1]
    C,ids,_=audit.shape()
    assert np.all(old[ids]==1.) and ids[0] < ids[-1] and C.nnz>0
    start,stop=r[ids[[0,-1]]]
    g=[]
    for a,b in PROFILES:
        w=np.exp(-a*np.maximum(start-r,0)-b*np.maximum(r-stop,0))
        assert np.all(w[ids]==1.) and np.all(w<=1.)
        root=np.sqrt(w)
        ratio=root/old
        # For the Sx bound only, maxima can be restricted to nonzero
        # Sx cells. Monotone cumulative maxima avoid negative penalties.
        rho=[]
        for i,j in zip(cuts,cuts[1:]):
            keep=support[(support>=i)&(support<j)]
            assert len(keep)>0
            rho.append(float(max(ratio[keep])**2)*P)
        rho=np.maximum.accumulate(rho)
        rr=rate(w)*P
        g.append(dict(weight=w,f=root,lam=rr,ratio=float(max(ratio))*P,
                      mask=np.array([max(root[sl]) for sl in d.bands])*P,
                      rho=rho,kernel=d.causal.gains(rr,np.arange(N))[1]*P,
                      propia=d.causal.gains(rr,np.arange(N))[1],
                      plateau=ids[[0,-1]],tag=[a,b]))
    np.testing.assert_allclose(rate(old**2),base[1],rtol=4e-13)
    return W,rcut,int(support[-1])+1,g


def exact_regional(refiner, radii, current, cr, groups, certs, W, signed):
    # Same spatial relaxation and independent certificate as the archived
    # screen, but generate the projected certificates with live W.
    gain=refiner.gain[1]*(1+2e-10)
    masses=np.zeros_like(gain)
    safety=1+2e-10
    model=refiner.model
    for k,(diag,kap,phase) in enumerate([(model.diag,model.kr,model.ur),(model.local,model.k1,model.u1)]):
        sl=d.bands[k]
        scales=diag*cr["D"]+kap*cr["Q"]+phase*cr["beta"]
        box=np.broadcast_to(radii[k]*refiner.units,scales.shape).copy()
        ws=core.w[sl,None]
        box=np.minimum(box,np.divide(safety*scales,ws,out=box.copy(),where=ws>0))
        val=np.linalg.norm(np.einsum("nij,nj->ni",abs(signed[sl]),box*d.o.sw[sl,None]),axis=1)*safety
        c=refiner.shape[1,sl]*val*safety
        u=np.divide(c,gain[sl],out=np.zeros_like(c),where=gain[sl]>0)
        masses[sl]=(u*safety)**2
    c=gain**2
    R=np.zeros((len(groups),len(c)))
    for i,sl in enumerate(groups):
        R[i,sl]=c[sl]
    caps=np.array([proj.cap([g]*3,cr) for g in certs])
    b=np.r_[np.asarray(current["volumen"])**2,(caps*safety)**2]
    ans,margin=regional.certified(np.vstack([W,R]),b,c,masses,1,True)
    assert margin>=0
    return ans


def study(step,march,table):
    ctrl=m.scan.packet(ledger.HERE)
    exterior=m.scan.packet(HERE.parent/"contraste_local_2925_20261129")
    assert exterior["escenarios"]["32"]["exterior"]["cota"]<d.tube
    assert ctrl["filas"]==N and ctrl["prefijo"]==exterior["prefijo"]
    W,cuts,cend,bank=prepare(ctrl)
    nominal=core.w.copy()
    tail={}
    projected=[]
    reg={}
    signed=d.floor_operator()[1]
    caps0=cls.caps
    traces={};packed={};received={};old_fb={}
    def capture(self,j,radii,current,cr):
        ret=caps0(self,j,radii,current,cr)
        if ret is not None:
            if not tail:
                assert np.max(abs(core.w-nominal))>.001
                for k in cuts:
                    sl=slice(k,cend)
                    proxy=SimpleNamespace(o=d.o,floor_operator=d.floor_operator,
                                          geometry=d.geometry,bands=(sl,sl))
                    tail[k]=proj.setup(proxy,core)
                projected.extend(regional.subregions())
            received[j]=np.array([proj.cap(k,cr) for k in tail.values()])
            if j>=N-96:
                reg[j]=exact_regional(self,radii,current,cr,*projected,W**2,signed)
        return ret
    src0=d.sources
    active={}
    def src(*a,**kw):
        for row in src0(*a,**kw):
            j=round(row[2]["t"]/d.h)-1
            active["j"]=j
            yield row
    def observe(frame,event,value):
        if event!="return" or value is None:return
        if frame.f_code.co_filename==str(ledger.f) and frame.f_code.co_name=="point":
            v=frame.f_locals
            j=v["j"]
            assert j==active["j"]
            mem=v["mem"]
            cur=v["cur"]
            X=np.asarray(cur["volumen"])
            olds=(cur["fuerza_resto"][1],cur["cota_Sx"][1])
            data=[]
            for B in bank:
                F=float(np.linalg.norm(B["f"]*mem["best"]))*P
                plateau=B["plateau"]
                a,b=plateau
                a=int(a);b=int(b)
                yy=(B["f"]*mem["best"])**2
                outside=float(np.r_[yy[:a],yy[b+1:]].sum()/max(np.finfo(float).tiny,yy.sum()))
                fb0=min(olds[0]*B["ratio"],np.linalg.norm(B["mask"]*mem["rem"]*X)*P)
                pair=mem["pair"]
                if pair is not None:
                    g,l=pair
                    u=np.divide(l*l,g*g,out=np.zeros_like(g),where=g>0)
                    val,margin=m.ext.dual(W**2,X**2,B["weight"]*g*g,u,1)
                    assert margin>=0
                    fb=min(fb0,val)
                else:
                    fb=fb0
                rho=B["rho"]
                limits=np.minimum(olds[1],received.get(j,np.full(len(tail),olds[1])))
                sx=float(np.sqrt(rho[0]*olds[1]**2+np.diff(rho)@(limits**2)))*P
                data.append([F,fb,sx,float(mem["pos"]),float(mem["vel"]),outside,fb0])
            traces[j]=data
            old_fb[j]=olds
        if frame.f_code.co_filename==str(ledger.HERE/"diagnosticar.py") and frame.f_code.co_name=="assemble":
            packed.update(frame.f_locals)
    before=sys.getprofile()
    cls.caps= capture
    d.sources=src
    sys.setprofile(observe)
    try:
        old=ledger.study(step,march,table)
    finally:
        sys.setprofile(before)
        cls.caps=caps0
        d.sources=src0
    assert json.loads(json.dumps(old,allow_nan=False))==ctrl
    assert set(traces)==set(range(N))
    log,faces,inside,hops,raw=[packed[k] for k in ("log","faces","inside","hops","raw_all")]
    audit.same(np.asarray([old_fb[j] for j in range(N)]),raw[:,1,1:3])
    audit.same(inside(faces),old["control"]["punto"][0])
    trace=np.array([traces[j] for j in range(N)])
    W1=d.geometry()[1][1]
    results=[]
    for k,B in enumerate(bank):
        em=trace[:,k,:5]
        # An independent output cap cannot tighten the relative source
        # history unless the full energy propagation, including local faces
        # and weights, gives a genuine decrease. Keep original as minimum.
        T=np.zeros((N,5))
        for j in range(N):
            js=np.r_[np.cumprod(hops[j:0:-1])[::-1],1.]
            T[j]=(B["kernel"][:j+1][::-1]*js)@em[:j+1]
        face=np.asarray([row["gamma"] for row in log])*T.sum(axis=1)*P
        cases={}
        for width in WINDOWS:
            y=faces.copy()
            y[-width:]=np.minimum(y[-width:],face[-width:])
            cases[str(width)]=dict(nucleo=inside(y),filas_mejoradas=int(np.sum(y<faces)),
                           recorte_caras_fraccion=float(sum(faces-y)/sum(faces[-width:])),
                           pasa=bool(inside(y)<=d.tube))
        a,b=B["plateau"]
        results.append(dict(tasas_colas=B["tag"],tasa=float(B["lam"]),tasa_control=float(W1),
                 factor_extra_una_ventana=float(np.exp((B["lam"]-W1)*N*d.h)),
                 r_soporte=d.g.r[[a,b]].tolist(),envolventes=cases,
                 energia_final=T[-1].tolist(),cota_caras_final=float(face[-1]),
                 aporte_prescrita_fuera=float(np.average(trace[:,k,5],weights=em[:,0]*B["kernel"][::-1]*packed["jump"])),
                 filas=[[float(log[j]["t"]),float(faces[j]),float(face[j]),em[j].tolist(),T[j].tolist()]
                        for j in range(N)]))
    assert set(reg)==set(range(N-96,N))
    ratio=min(reg[j]/raw[j,1,2] for j in reg)
    regional_check=dict(filas=len(reg),mejor_cociente=float(ratio),
                        filas_con_ahorro=sum(bool(reg[j]<raw[j,1,2]) for j in reg),
                        techos=[float(reg[j]) for j in reg])
    return dict(proyeccion_regional_W_activa=regional_check,prefijo=ctrl["prefijo"],primera_rechazada=ctrl["rechazo"],control=ctrl["control"],
                exterior_reservado=exterior["escenarios"]["32"]["exterior"],repetidas=N,
                cortes_Sx=list(tail),perfiles=results)


if __name__=="__main__":
    m.cont.main(study,HERE/"resultado.json")
