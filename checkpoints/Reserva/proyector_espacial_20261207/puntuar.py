"""Open reserved fields only after observer output is written."""
import json
from pathlib import Path
import numpy as np
from calibracion import t,dt,face,integ
MARGEN=np.array([3.275e-9,4.30e-9,1.69e-6])
R=Path('datos')
def one(n):
    with np.load(R/f'lectura_{n}.npz') as d:k={x:d[x] for x in d.files}
    with np.load(R/f'oraculo_{n}.npz') as d:o={x:d[x] for x in d.files}
    e=len(k['p_0']);c=len(k['pa_0'])
    def get(d,k,lim=e):return [d[f'{k}_{i}'][:lim] for i in (0,1)]
    def add(a,b):return [q+r for q,r in zip(a,b)]
    def f(a):return face(*a)
    def flux_pair(a,b):
      q,z=a;p,s=b
      def d1(v):return v[1:-1,1]-v[1:-1,0]
      def vs(v):return (v[2:]-v[:-2]).sum(1)/(2*dt)
      E=(vs(q).conj()*d1(p)+vs(p).conj()*d1(q)).real+.5*(vs(z)*d1(s)+vs(s)*d1(z)).real
      Q=2*(q[1:-1,0].conj()*p[1:-1,1]+p[1:-1,0].conj()*q[1:-1,1]).imag
      return (4*np.pi*60**2/.025)*np.c_[E,Q]
    q=get(o,'qdirect');s=get(o,'qf');b=get(o,'bound_truth');out=get(o,'ret')
    with np.load(R/f'visible_{n}.npz') as d:total=get(d,'q')
    # The truth bound vector carries the forced-bound part. Use total inward
    # Green in the four-way physical balance with the homogeneous bound state.
    bh=[v-w for v,w in zip(total,add(out,add(q,s)))]
    comps=[q,s,out,bh]
    fs=[f(a) for a in comps];X=[flux_pair(comps[i],comps[j]) for i,j in ((0,1),(0,2),(0,3),(1,2),(1,3),(2,3))]
    balance=float(np.max(abs(f(total)-(sum(fs)+sum(X)))))
    pe=max(float(np.max(abs(a-b))) for a,b in zip(get(k,'b'),get(o,'bound_truth')))
    pred=get(k,'p')
    r={'balance_flujo_max':balance,'error_max_estado_ligado_cara':pe,'cortes':{}}
    for cut in (231,240):
        I=lambda z:integ(z,t[:e],(0,cut))
        exact=I(f(get(o,'in_truth'))); cont=I(f(get(o,'cont_truth'))); calc=I(f(pred))
        delta=calc-exact
        r['cortes'][str(cut)]=dict(lectura=calc.tolist(),oraculo_Green_completo=exact.tolist(),
              oraculo_continuo=cont.tolist(),sesgo_EQM=delta.tolist(),sesgo_continuo=(calc-cont).tolist(),
              cruces_EQM=[I(a).tolist() for a in X],oraculo_fuente_sola=I(fs[1]).tolist(),
              pasa=bool(np.all(abs(delta)<=MARGEN) and np.all(abs(calc-cont)<=MARGEN)))
    pi=lambda a:integ(f(a),t[:c],(0,231))
    z=get(k,'p',c);pa=get(k,'pa',c);pp=get(k,'pp',c)
    r['prefijo']={'delta_cortar_flujo':abs(pi(z)-pi(pa)).tolist(),
                  'delta_perturbar_flujo':abs(pi(z)-pi(pp)).tolist(),
                  'delta_cortar_campo':max(float(np.max(abs(a-b))) for a,b in zip(z,pa)),
                  'delta_perturbar_campo':max(float(np.max(abs(a-b))) for a,b in zip(z,pp)),
                  'estados_modales_identicos_antes_del_corte':all(np.array_equal(a,b) and np.array_equal(a,j) for a,b,j in zip(get(k,'b',c),get(k,'ba',c),get(k,'bp',c)))}
    return r
if __name__=='__main__':print(json.dumps({n:one(n) for n in ('A','B')},indent=2,sort_keys=True,allow_nan=False))
