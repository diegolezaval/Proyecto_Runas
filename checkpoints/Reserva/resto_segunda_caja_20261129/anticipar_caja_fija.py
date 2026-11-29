"""Earlier first pass: propagate history at archived radii before adapting them."""
import numpy as np
import cribar_segunda_caja as s
m,p,d,cont=s.m,s.p,s.d,s.cont

def study(step,march,table):
    start0=m.START
    old=cont.solve
    selected={r["j"]:f for r,f in zip(s.BASE["presupuestos"],s.BASE["filas"],strict=True)}
    def solve(*args,**kw):
        policy=kw["radii_policy"]
        start,test=policy.start,policy.test
        def fixed_start(j,ladder,idx,log):
            idx=start(j,ladder,idx,log)
            if j<m.ext.FIRST:return idx
            q=selected[j] if j>=start0 else p.BASE["filas"][j]
            i=np.searchsorted(ladder,q["radios"])
            np.testing.assert_array_equal(ladder[i],q["radios"])
            return i
        def fixed_test(j,ladder,idx,entry,pt,cr,**ka):
            ok,i=test(j,ladder,idx,entry,pt,cr,**ka)
            return (True,idx) if j>=m.ext.FIRST else (ok,i)
        policy.start,policy.test=fixed_start,fixed_test
        kw["limit"]=s.N
        try:return old(*args,**kw)
        finally:policy.start,policy.test=start,test
    m.START,cont.solve=m.ext.FIRST,solve
    try: out=m.study(step,march,table)
    finally:m.START,cont.solve=start0,old
    for row in out["filas"]:
        j=round(row["t"]/d.h)-1
        q=selected[j] if j>=start0 else p.BASE["filas"][j]
        assert row["radios"]==q["radios"]
    return out

if __name__=="__main__":
    cont.main(study,s.HERE/"anticipacion_fija.json")
