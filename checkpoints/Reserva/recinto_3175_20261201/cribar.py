"""One noncircular whole-slab D/Q/beta pass for Sx, on the archived selector."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import hashlib,json
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"sx_testigo_3175_20261201"
SHA="280816ea78816d6863b181af5ec2f4a4db8b88a455267172bff81a91f91daca5"
OVER=HERE.parent/"solapamiento_3175_20261201"
OSHA="ab58544335b9c6e2b1119c4047dbe526885fcb72491b50e5ce5cffaed8ba6f96"
J=253; P=1+5e-12
sp=spec_from_file_location("primal_archivado",BASE/"cribar.py")
prev=module_from_spec(sp);sp.loader.exec_module(prev)

def work(step,march,table):
    archive=prev.prior.packet(BASE,SHA)
    overlap=prev.prior.packet(OVER,OSHA)
    extra={}
    def modify(f,old_src,transport,cap,caps):
        frames=f["frames"]; tr=f["tr"]; K=f["K"]; radios=f["radios"];entry=f["entry"]
        hs=.125
        assert len(frames)==len(tr)==254 and len(old_src)==91
        delta=np.zeros((3,len(tr)))
        stages={}
        for j,fb_cert in old_src.items():
            row=frames[j]; incoming=np.array(row["entrada"])
            final=np.array([row[k] for k in ("D","Q","beta")])
            preliminary=np.array(caps[j])
            # Each term is a uniform derivative bound from unchanged envelopes of the
            # original trial. The D inequality therefore covers every truncation.
            deriv=(final[0]-incoming[0])/hs
            assert deriv>=0
            assert all(row[k]>=0 for k in ("F","I","Z","caras","NL","trabajo","pos","beta_cap"))
            # Phase keeps both positive integral paths and the uniform volume reset.
            b0,g0,b1,g1=row["fase"]
            cur=min(row["beta_cap"],incoming[2]+hs*(b0*final[0]+g0*final[1]+row["pos"]),
                    (incoming[2]+hs*(b1*final[0]+g1*final[1]+row["pos"]))*(1+1e-12))
            assert np.isclose(cur,final[2],rtol=3e-12,atol=1e-30)
            for theta in (0.,.125,.25,.5,.75,.875,1.):
                b=min(row["beta_cap"],incoming[2]+hs*theta*(b0*final[0]+g0*final[1]+row["pos"]),
                      (incoming[2]+hs*theta*(b1*final[0]+g1*final[1]+row["pos"]))*(1+1e-12))
                assert b<=cur*(1+1e-12) and incoming[0]+hs*theta*deriv<=final[0]*P
            # No stage yields its own input. Compute from the full original-control
            # time window, then compare via the minimum with the original source.
            full=np.maximum(incoming,final)*P
            norm,witness=cap(*full)
            assert norm>=witness
            F,fb,sx,pos,vel=map(np.longdouble,tr[j]["fuentes"])
            new=min(sx,np.longdouble(norm)*P)
            restricted=min(fb,np.longdouble(fb_cert["cota"]))
            def joint(s):
                return np.sqrt(fb**2+s**2+2*s*restricted)*P
            delta[0,j]=max(0.,fb+sx-joint(sx))
            delta[1,j]=max(0.,sx-new)
            delta[2,j]=max(0.,fb+sx-joint(new))
            assert delta[2,j]>=delta[0,j]-1e-24 and delta[2,j]>=delta[1,j]-1e-20
            stages[j]=dict(entrada=incoming.tolist(),preliminar=preliminary.tolist(),final=final.tolist(),
             recinto=full.tolist(),tasa_D=float(deriv),fuente_Sx_anterior=float(sx),fuente_Sx_nueva=float(new),
             FB_en_soporte=float(restricted),recorte_Sx=float(1-new/sx) if sx else 0.)
        wins=[]
        for w in (16,32,64,96):
            use=np.arange(J+1)>=J+1-w
            dd=[K@np.where(use,t,0.) for t in delta]
            o,n,c=map(transport,dd)
            expect=overlap["nucleo"][(16,32,64,96).index(w)]["cota"]
            assert np.isclose(o,expect,rtol=3e-12,atol=0)
            p=np.array(f["point"])
            p[0]=c;p[3]=prev.prior.packet(prev.prior.MED,prev.prior.MSHA)["resultado"]["punto"][3]
            margin=radios-np.maximum(p,entry)
            wins.append(dict(ventana=w,control=o,solo_Sx=n,con_solapamiento=c,recorte_E_final=[float(x[-1]) for x in dd],
                n_Sx=int(np.count_nonzero(delta[1,use])),punto=p.tolist(),margen=margin.tolist(),pasa=bool(np.all(margin>=0.))))
        extra.update(emisiones=stages,escenarios=wins)
    s=(BASE/"cribar.py").read_text()
    s=prev.prior.prior.replace(s,'        bound=transport(K@delta)','        inspect_tube(f,old_src,transport,state["cap"],caps)\n        bound=transport(K@delta)')
    ns=dict(vars(prev),__name__="tubo_no_circular",inspect_tube=modify)
    exec(compile(s,str(BASE/"cribar.py"),"exec"),ns)
    rep=ns["work"](step,march,table)
    raw=(json.dumps(rep,separators=(",",":"),allow_nan=False)+"\n").encode()
    assert hashlib.sha256(raw).hexdigest()==SHA
    assert rep["filas"]==254 and rep["prefijo"]==31.625
    print("Recinto",extra["escenarios"],flush=True)
    return dict(control_sha256=SHA,solapamiento_sha256=OSHA,prefijo=rep["prefijo"],filas=rep["filas"],**extra)

if __name__=="__main__":
    prev.prior.prior.load().m.m.cont.main(work,HERE/"resultado.json")
