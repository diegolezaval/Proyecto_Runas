"""Frozen E4 sensitivity at the new first rejected interval."""
import json
import gzip
import numpy as np
import medir_cajas_locales as p

path=p.HERE/"causal.json"
if path.exists(): full=json.loads(path.read_text())
else:
    with gzip.open(path.with_suffix(".json.gz"),"rt") as stream:
        full=json.load(stream)
h=full["presupuestos"]
last=h[-1]
x,e=np.asarray(last["X"]),np.asarray(last["E"])
b=p.banks()
params=np.asarray(p.v.old.rep.params[4],np.longdouble)
x4,e3,e4=map(np.longdouble,(x[4],e[3],e[4]))
m=b[4]*np.asarray(np.sqrt(e4**2+params[:,1]*x4**2+params[:,2]*e3**2),float)[:,None]*(1+2e-12)
env=m.min(axis=0); i=env.argmax()
assert env[i]==full["ultima"]["punto"][4]
lo,hi=0.,e[4]
for _ in range(53):
    mid=(lo+hi)/2
    ep=e.copy(); ep[-1]-=mid
    if max(p.env(b,4,x,ep))>p.d.tube:lo=mid
    else:hi=mid
hist=h[-32:]
f=np.asarray([r["salto"] for r in hist])
f=np.r_[np.cumprod(f[1:][::-1])[::-1],1.]
w,r=p.d.geometry()
_,_,s,q=p.d.floor_operator()
E=p.d.Comparison("firmado",w,r,s,q).E[:32,4][::-1]
rest=np.array([r["aplicada"][4] for r in hist])
recent=f@(E*rest)
print(json.dumps(dict(t=last["t"],maximo=float(env[i]),r=float(p.d.g.r[p.d.bands[4]][i]),
    forma=params[m[:,i].argmin()].astype(float).tolist(),delta_E4=float(hi),resto_E4_reciente=float(recent),
    fraccion=float(hi/recent)),separators=(",",":")))
