"""Sexta energía con peso radial, sin retroalimentar la trayectoria de control."""
import gzip,hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import splu

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"resto_bloques_20261129"
sys.path.insert(0,str(PRIOR))
import marchar_bloques as blocks

q=blocks.q
d,ext,cont=q.d,q.ext,q.cont
sl=d.bands[4]
intervals=(168.,176.,184.)
decays=(.25,.50)
multipliers=(.25,1.,4.,16.)
pad=1+8e-11
base_receipt=json.loads((PRIOR/"RECUPERACION.json").read_text())

def packet(name):
    b=gzip.decompress(b"".join((PRIOR/n).read_bytes() for n in base_receipt["partes"][name]))
    assert hashlib.sha256(b).hexdigest()==base_receipt["sha256"][name+".json"]
    return b

def geometry():
    shapes,rates=d.geometry()
    models=[]
    r=d.g.r
    for stop in intervals:
        for decay in decays:
            distance=np.maximum.reduce([r[sl.start]-r,r-stop,0*r])
            k=np.exp(-decay*distance)
            edge=d.loc.face[:-1]*np.diff(k)**2/(k[:-1]+k[1:])
            rate=.5*np.sqrt(max((np.r_[edge,0]+np.r_[0,edge])/(d.g.w*k)))*pad
            models.append((stop,decay,k,np.sqrt(k),float(rate)))
    return shapes,rates,models

def conversion(k,co,alpha):
    """Same verified FV restriction and local floor, with three positive energies."""
    lo=sl.start-320
    cut=slice(lo,sl.stop)
    kernel=np.asarray(k[cut],np.longdouble)
    mass=np.asarray(d.o.W[cut],np.longdouble)
    f=4*np.longdouble(np.pi)*d.loc.face[cut]*np.r_[(kernel[1:]+kernel[:-1])/2,kernel[-1]]
    left=np.r_[0,f[:-1]]
    diag=mass*kernel*(.17-1e-10)
    diag[320:]=mass[320:]*kernel[320:]*np.longdouble(.189)
    reserve=1e-8*mass*kernel
    H=diag+f+left
    safe=H-reserve
    v=safe.copy()
    L=np.zeros_like(v)
    for i in range(1,len(v)):
        L[i]=-f[i-1]/v[i-1]
        v[i]+=L[i]*f[i-1]
    assert min(v)>0
    off=abs(L[1:]*v[:-1]+f[:-1])
    residual=abs(v+np.r_[0,L[1:]**2*v[:-1]]-safe)+np.r_[0,off]+np.r_[off,0]
    margin=min(reserve-residual-128*np.finfo(float).eps*(H+f+left))
    assert margin>0
    up=lambda a:np.nextafter(a,np.longdouble(np.inf))
    inv=up(1/v)
    for i in range(len(inv)-2,-1,-1):
        inv[i]=up(inv[i]+up(up(L[i+1]**2)*inv[i+1]))
    cof=np.asarray(np.sqrt(inv),float)*(1+1e-12)
    if alpha==1.:
        b=np.asarray(mass,float)
        ff=np.asarray(f,float)
        B=diags([-np.sqrt(ff/b),np.sqrt(ff[:-1]/b[1:])],[0,1],shape=(len(b),len(b)))
        K=(B.T@B+diags(np.asarray(diag/mass,float))).tocsc()
        i=np.array([320,639,1000,len(b)-1])
        rhs=np.zeros((len(b),len(i)));rhs[i,np.arange(len(i))]=1.
        direct=np.sqrt(splu(K).solve(rhs)[i,np.arange(len(i))]/b[i])
        assert np.all(direct<=cof[i])
        np.testing.assert_allclose(direct,cof[i],rtol=1e-7)
    return cof[320:]*co,float(margin)

def study(step,march,table):
    native=json.loads(packet("marcha"))
    base=native["marcha"]["ensayo"]["resultado"]
    n=round(base["ultima"]["t"]/d.h)
    oldshape,rates,models=geometry()
    W=oldshape**2
    caps=np.stack([a[3] for a in models])
    V,S,ev,_=d.floor_operator()
    assert not np.any(S[d.bands[2].start:])
    gains=ev.max(axis=1)
    masks=np.array([[np.max(f[b]) for b in d.bands] for f in caps])
    ratios=caps/oldshape[4]
    assert np.all(np.isfinite(ratios))
    ratios_all=np.max(ratios,axis=1)*pad
    ratios_shift=np.max(ratios[:,gains>0],axis=1)*pad
    history={}
    joint0,adv0,solve0=ext.joint,d.Comparison.advance,cont.solve
    mem={}
    def joint(w,pair,x):
        mem["latest"]=pair
        return joint0(w,pair,x)
    def advance(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
        mem.pop("latest",None)
        adv0(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=shift_cap,feedback_cap=feedback_cap)
        mem.update(j=len(self.rows)-1,rem=remainder,pos=np.sqrt(self.op**2+op_extra)*row["pos"],
                   vel=row["vel"],jump=jump)
    def solve(*args,**kw):
        obs0,pt0=kw["budget_observer"],kw["point_refiner"]
        def point(j,rad,entry,cur,state,pt):
            got=pt0(j,rad,entry,cur,state,pt)
            if j==n-1:mem["entrada"]=entry.tolist()
            return got
        def observe(state,best,rem,jump,op,row,cr,ok):
            obs0(state,best,rem,jump,op,row,cr,ok)
            j=len(state.rows)-1
            r=state.rows[-1]
            assert mem["j"]==j and mem["jump"]==jump
            x=np.array(r["volumen"])
            F=np.linalg.norm(caps*best,axis=1)*pad
            fb=np.minimum(r["fuerza_resto"][4]*ratios_all,np.linalg.norm(masks*(np.asarray(mem["rem"])*x),axis=1)*pad)
            if "latest" in mem:
                g,L=mem["latest"]
                u=np.divide(L*L,g*g,out=np.zeros_like(g),where=g>0)
                for k,a in enumerate(models):
                    dual,_=ext.dual(W,x*x,a[2]*g*g,u,4)
                    fb[k]=min(fb[k],dual)
            shifts=r["cota_Sx"][4]*ratios_shift
            history[j]=(np.array([F,fb,shifts]).T,mem["pos"],mem["vel"],jump)
        kw.update(budget_observer=observe,point_refiner=point)
        return solve0(*args,**kw)
    out_file=PRIOR/"resultado.json"
    ready=out_file.exists()
    if not ready:out_file.write_bytes(packet("resultado"))
    ext.joint,d.Comparison.advance,cont.solve=joint,advance,solve
    try:
        out=blocks.study(step,march,table)
    finally:
        ext.joint,d.Comparison.advance,cont.solve=joint0,adv0,solve0
        if not ready:out_file.unlink()
    assert json.loads(json.dumps(out,allow_nan=False))==native
    assert mem["entrada"]==base["filas"][-2]["punto"]
    assert list(history)==list(range(n))
    F,pos,vel,jumps=(np.array(v) for v in zip(*history.values()))
    mult=np.r_[np.cumprod(jumps[:0:-1])[::-1],1.]*pad
    x,e=[np.array(base["presupuestos"][-1][a]) for a in ("X","E")]
    forms=q.boxes.banks()[4]
    oldparams=np.array(q.v.old.rep.params[4],np.longdouble)
    norms=np.sqrt(e[4]**2+oldparams[:,1]*x[4]**2+oldparams[:,2]*e[3]**2)
    sh=forms*np.asarray(norms,float)[:,None]*(1+2e-12)
    old=np.min(sh,axis=0)
    i=int(old.argmax()); k=int(sh[:,i].argmin())
    assert old[i]==base["ultima"]["punto"][4]
    register=[]
    all_=old.copy()
    for m,(right,decay,w,_,rate) in enumerate(models):
        _,ek=d.causal.gains(rate,np.arange(n))
        applied=mult*ek[::-1]
        src=applied@F[:,m,:]
        defects=applied@np.array([pos,vel]).T
        E6=float(sum(src)+sum(defects))
        g=np.exp((rate-rates[4])*np.arange(n)*d.h)
        for j in (0,n//2,n-1):
            assert np.isfinite(g[j])
        for a in multipliers:
            for b in (0.,.25):
                ww=W[4]+b*W[3]+a*w
                z=np.sqrt(np.longdouble(e[4])**2+b*np.longdouble(e[3])**2+a*np.longdouble(E6)**2)
                c,margin=conversion(ww,float(z)*pad,a)
                c=np.minimum(c,old)
                all_=np.minimum(all_,c)
                reg=dict(tope=right,decaimiento=decay,coef_6=a,coef_vecina=b,
                         tasa=rate,E6=E6,solo_fuentes=src.tolist(),defectos=defects.tolist(),
                         cota=float(max(c)),punto_anterior=float(c[i]),margen=margin)
                register.append(reg)
    return dict(prefijo=base["prefijo"],rechazo=base["ultima"]["t"],
        radios=base["ultima"]["radios"],entrada=mem["entrada"],salto_max=float(max(jumps)),
        tasa_4=float(rates[4]),cota_control=float(old[i]),r_control=float(d.g.r[sl][i]),
        forma_control=oldparams[k].astype(float).tolist(),candidatos=register,
        cota_combinada=float(max(all_)),r_final=float(d.g.r[sl][all_.argmax()]),
        r_fuera=int(np.count_nonzero(all_>d.tube)),r_fuera_control=int(np.count_nonzero(old>d.tube)))

if __name__=="__main__":
    cont.main(study,HERE/"resultado.json")
