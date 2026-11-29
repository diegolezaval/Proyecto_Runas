"""Marcha causal del cambio en ambas bandas, solo tras un cribado favorable."""
import json
import numpy as np
import cribar_bloques as q

def study(step,march,table):
    s=json.loads((q.here/"resultado.json").read_text())
    winning=next((int(n) for n,val in s["cribado_bloques"].items()
                  if max(val["punto"])<=q.d.tube),None)
    assert winning is not None
    ext,d=q.ext,q.d
    j0=q.N-winning
    adv,sp,jt=d.Comparison.advance,q.boxes.split,ext.joint
    mem={}
    gains={}
    def advance(self,*a,**kw):
        mem["j"]=len(self.rows)
        return adv(self,*a,**kw)
    def split(m,box,tube,units):
        val=sp(m,box,tube,units)
        if mem["j"]>=j0:
            gains[mem["j"]]=(q.bloques.gain(ext,m.centre,m.width,tube,units),tube.copy())
        return val
    count={}
    def dual(w,pair,x):
        a,b=jt(w,pair,x)
        j=mem.get("j")
        if j not in gains:return a,b
        g,tube=gains[j]
        G,L=(p.copy() for p in pair)
        z=slice(d.bands[3].start,None)
        G[z]=np.minimum(G[z],g[z])
        L[z]=np.minimum(L[z],G[z]*d.o.sw[z]*tube[z]*(1+5e-11))
        out,margin=jt(w,(G,L),x)
        c=np.minimum(a,out)
        count[j]=dict(antes=a[3:].tolist(),despues=c[3:].tolist(),margen=margin)
        return c,min(b,margin)
    pack=q.ref/"resultado.json"
    ready=pack.exists()
    if not ready:pack.write_bytes(q.packet("resultado"))
    d.Comparison.advance,q.boxes.split,ext.joint=advance,split,dual
    try:
        run=q.runner.study(step,march,table)
    finally:
        d.Comparison.advance,q.boxes.split,ext.joint=adv,sp,jt
        if not ready:pack.unlink()
    replay=run["ensayo"]["resultado"]
    old={r["t"]:r for r in q.base["filas"] if r["t"]<=j0*d.h}
    new={r["t"]:r for r in replay["filas"] if r["t"]<=j0*d.h}
    assert old==new and count
    return dict(marcha=run,base=q.base["prefijo"],activacion=(j0+1)*d.h,
                ventanas=winning,techo=count)

if __name__=="__main__":
    q.cont.main(study,q.here/"marcha.json")
