import json,time,sys
from pathlib import Path
import numpy as np
from control_previo import make
from lector import spectrum,live
from controles import flux
from lector_reloj import fsum
ti=time.monotonic()
allc={}
for null in (False,True):
    t,past,obs,profiles,truth=make(null)
    pred,chi,pl=spectrum(past,profiles)
    i=np.searchsorted(np.rint(t*1000),231000,side='right')
    a,err=live(past,pred,obs[:i]); b,err1=live(past,pred,obs)
    def score(x):return fsum(flux(x[:,:2],x[:,2:4],x[:,4:6].real,x[:,6:8].real),t[:len(x)],t[0],t[len(x)-1])['firmado']
    scores={'231':score(a),'240':score(b)}
    # Avoid a tautological prefix test: a synthetic field innovation strictly after the cut.
    altered=obs.copy()
    altered[i+5,1]+=1.e-7
    alt,d=live(past,pred,altered)
    diff=abs(np.array([scores[c] for c in ('231','240')])-np.array([truth[c] for c in ('231','240')]))
    allc['nulo' if null else 'mixto']=dict(verdad=truth,estimado=scores,error=diff.tolist(),
        q_v_prefijo_idéntico=bool(np.array_equal(a,b[:i])),extender_prefijo_idéntico=bool(np.array_equal(a,alt[:i])),
        perturbacion_resp_max=d,error_corte_repetido=float(max(abs(np.asarray(score(b[:i]))-np.asarray(score(a))))),
        particular_chi_vmax=float(np.max(abs(chi[:len(t),2:4]))),
        error_chi_q_v_max=float(np.max(abs(obs[:,4:8].real-chi[:len(t)]))),memoria=pl,
        score_max_delta_forzado_por_futuro=max(abs(np.array(score(alt[:i]))-np.array(score(a)))))
lim=np.array([3.275e-9,4.30e-9,1.69e-6])
ok=all(np.all(np.asarray(a['error'])<=lim) and a['q_v_prefijo_idéntico'] and a['extender_prefijo_idéntico'] and a['perturbacion_resp_max'][0]>0 for a in allc.values())
Path(sys.argv[1]).write_text(json.dumps(dict(controles=allc,pasa=bool(ok),margenes=lim.tolist(),segundos=time.monotonic()-ti),indent=2,sort_keys=True,allow_nan=False)+'\n')
