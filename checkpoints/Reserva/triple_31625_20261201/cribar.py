"""Replay the first triple rejection. No candidate modifies the march."""
from pathlib import Path
import hashlib, json
HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"doble_315_20261130"/"cribar.py"
BASE="ad4c1010ce136005059d020d82033e98afacb375b312caf2aabfbcc3c997d3d8"
PRIOR_SHA="e365158e267343ea135a22b06e70059d6b2c249a7340324fa9236e542bd251cc"
J=252
exterior={}
def replace(t,a,b):
    assert t.count(a)==1,a
    return t.replace(a,b)

def screen_exterior(m,d,frame,result):
    import numpy as np
    loc=frame.f_locals
    if loc["j"]!=J:return
    z=loc["z"]; r=d.g.r; q=m.variant.q; P=m.variant.P
    rx=r[d.bands[4]]
    w4=d.geometry()[0][4]**2
    stop,decay,*_=m._triple_E6
    w6=next(a[2] for a in q.geometry()[2] if a[:2]==(stop,decay))
    w7=np.exp(-.25*np.maximum.reduce([r[q.sl.start]-r,r-208.,0*r]))
    e4=np.longdouble(z["E"][4]);e6,e7=map(np.longdouble,z["mem"]["energias"])
    e8=np.longdouble(z["mem"]["far31"]["energia"])
    w8=np.exp(-.15*np.maximum.reduce([206.-r,r-250.,0*r]))
    def runs(grid,limit):
        idx=np.flatnonzero(grid>limit)
        groups=np.split(idx,1+np.flatnonzero(np.diff(idx)>1))
        return [[float(rx[g[0]]),float(rx[g[-1]]),int(len(g))] for g in groups if len(g)]
    def stats(v,limit):
        idx=int(v.argmax())
        return dict(cota=float(v[idx]),r=float(rx[idx]),bloques=runs(v,limit))
    limit=1e-4
    exterior.update(energias=[float(e) for e in (e4,e6,e7,e8)],original=stats(result,limit),
                    anterior=stats(loc["prior"],limit),meseta=stats(loc["v0"],limit),E6=stats(loc["v6"],limit))
    forms=[]
    weights=(w4,w6,w7,w8);energies=(e4,e6,e7,e8)
    choices={(0,0,1,0)}
    for i in (0,1,3):
        for alpha in (.125,.25,.5,1.,2.,4.,8.,16.,32.,64.,256.,1024.,4096.,16384.):
            c=[0.]*4;c[i]=1.;c[2]=alpha;choices.add(tuple(c))
    for alpha in (1.,16.,256.):
        for beta in (1.,16.,256.):
            choices.add((1.,alpha,beta,0.))
            choices.add((0.,1.,alpha,beta))
    best=result.copy()
    for c in sorted(choices):
        w=sum(a*x for a,x in zip(c,weights) if a)
        cf,margin=q.conversion(w,1.,1.)
        assert margin>0 and np.all(np.isfinite(cf))
        v=cf*(float(np.sqrt(sum(np.longdouble(a)*e**2 for a,e in zip(c,energies))))*P)
        bound=np.minimum(result,v)
        forms.append(dict(coef_E4_E6_E7_E8=list(c),margen_FV=float(margin),**stats(bound,limit)))
        best=np.minimum(best,v)
    exterior.update(formas=forms,envolvente=stats(best,limit))
    assert np.all(best<=result)

def build():
    s=PRIOR.read_text()
    assert hashlib.sha256(s.encode()).hexdigest()==PRIOR_SHA
    s=replace(s,'doble_causal_31375_20261130','doble_causal_315_20261130')
    s=replace(s,'87058ac3845af6a939aa6ce48bd4db7378891aa502637b64464f3e0746cfb236',BASE)
    s=replace(s,"'J=251'","'J=252'")
    s=replace(s,"'c[\"prefijo\"]==31.375'","'c[\"prefijo\"]==31.5'")
    s=replace(s,"    text=replace(text,'(241,","    text=replace(text,'c[\"rechazo\"][\"bandas\"]==[0,3]','c[\"rechazo\"][\"bandas\"]==[0,3,4]')\n    text=replace(text,'(241,")
    s=replace(s,'raw["alpha_E2"]==256. and raw["margen_FV_E2"]==margin256',
              'raw["alpha_E2"]==1024. and raw["margen_FV_E2"]==margin1024')
    s=replace(s,"        '    assert raw", "        '    c1024,margin1024=coeff(3,80,0.,1024.)\\n'\n        '    assert raw")
    s=replace(s,"[env_old,old_form,grid8,grid256]", "[env_old,old_form,grid8,grid256,c1024*float(np.sqrt(E3**2+1024*np.longdouble(E2)**2))*middle.P]")
    s=replace(s,"(1.,8.,256.):continue","(1.,8.,256.,1024.):continue")
    s=replace(s,"min(margin0,margin8,margin256)","min(margin0,margin8,margin256,margin1024)")
    s=replace(s,"(229,217,185)","(209,185)")
    a="        if event!=\"return\""
    s=replace(s,a,'        if event=="return" and frame.f_code.co_name=="combine" and "far31" in frame.f_locals.get("mem",{}):\n'
                   '            screen_exterior(m,m._triple_d,frame,result)\n'+a)
    ns=dict(__name__="derivacion_triple",__file__=__file__,screen_exterior=screen_exterior)
    exec(compile(s,str(PRIOR),"exec"),ns)
    return ns["build"]()

def study(step,march,table):
    import numpy as np
    ns=build()
    m,d=ns["m"],ns["d"]
    m._triple_d=d
    old=ns["base"]
    m._triple_E6=old.baseline.packet(HERE.parent/"fv_collar_31_20261130",
                             "83290f9b6c0996a541a8764055b9ee7c9ca56d512053ee12c267dd538b32709a")["parametros_E6"]
    res=ns["study"](step,march,table)
    f=res["fila"]
    assert exterior["original"]["cota"]==f["punto"][4]
    assert res["filas_verificadas"]==J+1 and res["prefijo"]==31.5
    rn=min(res["nucleo"],key=lambda z:z["cota"])
    rm=min(res["formas_medias"],key=lambda z:z["cota"])
    v=np.array(f["punto"])
    v[[0,3,4]]=rn["cota"],rm["cota"],exterior["envolvente"]["cota"]
    gaps=f["radios"]-np.maximum(f["entrada"],v)
    res.update(exterior=exterior,triple=dict(punto=v.tolist(),margenes=gaps.tolist(),pasa=bool(min(gaps)>=0),
            nuclear=rn,intermedia=rm))
    assert res["primera"] is None and res["margen_025"] is None
    print("cribado triple",res["triple"],flush=True)
    return res

if __name__=="__main__":
    m=build()["m"]
    m.m.cont.main(study,HERE/"resultado.json")
