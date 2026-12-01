"""Intersect the signed-output Gram bound with the archived physical cell box."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import gzip,hashlib,json
import numpy as np
from scipy.linalg import cholesky,eigh

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"sx_gram_31625_20261201"
SHA="c0d2c97b7123ce22c4ecdadcafee788501302da6ff31e609379a829ec00893df"
SCRIPT="eb26985cfe52aa4f349f5c4fddfc9ed17e882b00e5db54fdd91214dba5666bb9"
J=252

def load():
    sp=spec_from_file_location("gram_publicado",PREV/"cribar.py")
    mod=module_from_spec(sp);sp.loader.exec_module(mod);return mod

def replace(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

def build_bank(A,B,mus,arr,dual,box,vals):
    D,Q,beta=vals
    i=int(np.argmin(mus*D*D+arr[:,0,0]*Q*Q+arr[:,1,0]*beta*beta))
    mu=mus[i]
    def mer(g,limit,shift):
        H,c,*_=g
        z=np.linalg.solve(mu*np.eye(len(H))-H,mu*shift*c)
        return abs(z)/np.maximum(limit,1e-250)
    ratios=[mer(A,box[0],Q),mer(B,box[1],beta)]
    bank=[]
    metadata=[]
    eps=np.finfo(float).eps
    # A mask is a deterministic candidate based on the first replayed box only.
    # Every subsequent call uses the actual current box in the added term.
    for threshold in (.75,1.0,1.25,1.5,2.0):
        hit=[x>threshold for x in ratios]
        if not any(np.any(x) for x in hit):continue
        for strength in (.25,.65,1.):
            weights=[strength*x for x in hit]
            fac=[np.sqrt(1-w) for w in weights]
            forms=[]
            for v,g in zip(fac,(A,B)):
                H,c,old_peak,*_=g
                H2=(v[:,None]*H)*v[None,:]
                H2=(H2+H2.T)*.5
                H2.flat[::len(H2)+1]+=2048*eps*max(1.,np.linalg.norm(H))
                peak=float(eigh(H2,subset_by_index=[len(H2)-1,len(H2)-1],eigvals_only=True)[0])
                lift=max(1e-9,abs(peak)*1e-8); top=peak+lift
                L=cholesky(top*np.eye(len(H2))-H2,lower=True)
                err=np.linalg.norm(L@L.T+H2-top*np.eye(len(H2)))
                assert err<lift/4
                bound=top+4*err+2048*eps*max(1.,np.linalg.norm(H2))
                forms.append((H2,v*c,bound))
            grid=max(x[2] for x in forms)*(1.+np.geomspace(.0005,50.,21))
            terms=np.array([[dual(x,mu)[0] for x in forms] for mu in grid])
            bank.append((grid,terms,weights))
            metadata.append(dict(umbral=threshold,peso=strength,n=[int(np.sum(w>0)) for w in weights],lambda_max=[x[2] for x in forms]))
    return bank,metadata,[dict(maximo=float(np.max(x)),fuera=int(np.sum(x>1))) for x in ratios]

def work(step,march,table):
    m=load()
    p=PREV/"cribar.py"; t=p.read_text()
    assert hashlib.sha256(t.encode()).hexdigest()==SCRIPT
    t=replace(t,'def assemble(d,face,root):','def assemble(d,face,root):')
    anchor='    return cap,dict(N=len(s),'
    t=replace(t,anchor,
      '''    def caixa(refiner,radii,cr):
        model=refiner.model
        b=np.zeros((len(o.sw),3))
        for k,(diag,kap,phase) in enumerate(((model.diag,model.kr,model.ur),(model.local,model.k1,model.u1))):
            sl=d.bands[k]
            cut=diag*cr["D"]+kap*cr["Q"]+phase*cr["beta"]
            old=np.broadcast_to(radii[k]*refiner.units,cut.shape).copy()
            cw=core.w[sl,None]
            b[sl]=np.minimum(old,np.divide((1+2e-9)*cut,cw,out=old.copy(),where=cw>0.))
        assert s[-1]<d.bands[1].stop
        # This is the same canonical box as the published Sx refiner.
        a=b[s]*o.sw[s,None]*root[s,None]
        out=np.einsum("nij,nj->ni",np.abs(S[s]),a)*(1+2e-9)
        assert np.all(out>=0.) and np.all(np.isfinite(out))
        return out
    bank=[]; info={}
    def hybrid(box,D,Q,Beta):
        parts=(np.r_[box[:,0],box[:,2]],box[:,1])
        if not info:
            x,meta,ratios=build_bank(A,B,mus,arr,dual,parts,(D,Q,Beta))
            bank.extend(x);info.update(perfiles=meta,testigo_estimado=ratios)
        values=[]
        crx=max(cross_a,cross_p)*D/np.sqrt(o.gap)+cross_a*np.linalg.norm(o.kap)*Q+cross_p*np.linalg.norm(core.u)*Beta
        for grid,coef,w in bank:
            model=np.sqrt(np.min(grid*D*D+coef[:,0]*Q*Q+coef[:,1]*Beta*Beta))*(1+2e-10)+crx
            boxed=w[0]@(parts[0]**2)+w[1]@(parts[1]**2)
            values.append(float(np.sqrt(model*model+boxed)*(1+2e-9)))
        return float(np.linalg.norm(box)*(1+2e-9)),values,info
    capture_box(caixa,hybrid)
'''+anchor)
    t=replace(t,'                np.testing.assert_array_equal(trial["w"],face.core.w)',
      '                np.testing.assert_array_equal(trial["w"],face.core.w)\n'
      '                trial["box"]=current_box["box"](self,radii,cr)')
    t=replace(t,'                direct[j]=dict(anterior=old,candidata=new,prueba=test*face.P,D=D,Q=Q,beta=B)',
      '                direct[j]=dict(anterior=old,candidata=new,prueba=test*face.P,D=D,Q=Q,beta=B)\n'
      '                b,v,meta=current_box["hybrid"](trial["box"],D,Q,B)\n'
      '                certified(j, b*face.P,[q*face.P for q in v],meta,old,new)')
    t=replace(t,'    print("Gram firmado",info,"ensayos",opts,flush=True)',
      '    frozen_result(frozen,base,middle,outer,radios,entry,direct)\n'
      '    print("Gram firmado",info,"ensayos",opts,flush=True)')
    current_box={}; trace={}; meta_out={}; extra={}
    def capture_box(fn,hyb):
        current_box.update(box=fn,hybrid=hyb)
    def certified(j,b,v,meta,old,new):
        trace[j]=dict(caja=float(b),perfiles=v,control_original=old,control_gram=new)
        meta_out.update(meta)
    def frozen_result(f,base,mm,xx,radios,entry,orig):
        assert list(trace)==list(range(157,253))
        K,E,caps=(f[k] for k in ("K","energy","caps"))
        cost=f["cost"];start=f["onset"];gamma=f["gamma"];pad=f["face"].P
        S=np.asarray([q["fuentes"][2] for q in f["tr"]])
        for j,q in trace.items():
            f["a"].same(q["control_original"],S[j])
        opts=[]
        for fb in (209,185):
            _,db=f["head_at"](fb)
            for mode in ("gram","caja","hibrido"):
                for window in (32,64,96):
                    dr=np.zeros(J+1)
                    for j,q in trace.items():
                        if j<J+1-window:continue
                        v=min(S[j],q["control_gram"])
                        if mode!="gram":v=min(v,q["caja"])
                        if mode=="hibrido":v=min(v,*q["perfiles"]) if q["perfiles"] else v
                        dr[j]=max(0.,S[j]-v)
                    ds=K@dr
                    assert np.all(E-db-ds>=0.)
                    b=np.minimum(caps[start:],(E-db-ds)[start:]*gamma*pad)
                    y=f["faces"].copy();y[start:]=b
                    z=base.copy();z[[0,3,4]]=cost(y),mm["cota"],xx["cota"]
                    margin=radios-np.maximum(z,entry)
                    den=float(K[-1,J+1-window:]@S[J+1-window:])
                    opts.append(dict(fb=fb,forma=mode,ventana=window,n=int(np.count_nonzero(dr)),
                        recorte=float(ds[-1]/den),punto=z.tolist(),margen=margin.tolist(),pasa=bool(np.all(margin>=0.))))
        extra.update(escenarios=opts)
    ns=dict(vars(m),__name__="caja_y_gram",__file__=str(HERE/"cribar.py"),
            build_bank=build_bank,current_box=current_box,capture_box=capture_box,certified=certified,frozen_result=frozen_result)
    # HERE must remain the directory of the reproducible input.
    t=replace(t,'HERE=Path(__file__).resolve().parent','HERE=Path(__file__).resolve().parent')
    exec(compile(t,str(p),"exec"),ns)
    r=ns["study"](step,march,table)
    raw=(json.dumps(r,separators=(",",":"),allow_nan=False)+"\n").encode()
    assert hashlib.sha256(raw).hexdigest()==SHA
    return dict(base_sha256=SHA,filas=r["filas"],prefijo=r["prefijo"],selector=r["selector"],
                certificacion=meta_out,emisiones=trace,**extra)

if __name__=="__main__":
    load().orig_build()["m"].m.cont.main(work,HERE/"resultado.json")
