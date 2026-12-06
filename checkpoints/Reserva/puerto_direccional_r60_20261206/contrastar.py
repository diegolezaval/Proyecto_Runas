"""Controlled signed differences using the same two pulse histories."""
import json,sys
from pathlib import Path
import numpy as np
from controles import M0
P=Path(sys.argv[1]); names=[('original',0),('original',1),('adelantada',0),('adelantada',1)]
D={(n,i):json.loads((P/f'{n}_{i}.json').read_text()) for n,i in names}
cuts={k:sorted(z) for k,z in D.items()}
out={}
for window in ('historia','125.000_240','156.000_240'):
    rows=[]
    def vec(z,k,q='firmado'):return np.array(z[k][q])
    for E in ('entrada_libre','entrada_incl_fuente_propagante'):
        for a,na in enumerate(cuts[names[0]]):
            for b,nb in enumerate(cuts[names[2]]):
                wa,wb=('0.001_240','-383.999_240') if window=='historia' else (window,window)
                x,y=(D['original',i][na][wa] for i in (0,1)); p,q=(D['adelantada',i][nb][wb] for i in (0,1));
                x0,y0,p0,q0=[vec(z,E) for z in [x,y,p,q]]
                r1=x0-y0;r2=p0-q0;rs=q0-y0;rd=r2-r1
                assert np.max(abs(rs+rd-(p0-x0)))<1e-13
                rows.append(dict(definicion=E,original=na,adelantada=nb,
                                 solo_sumar_una_vez=(rs+rd).tolist(),sin_retorno=rs.tolist(),orig_reponer=r1.tolist(),adel_reponer=r2.tolist(),
                                 diferencia_del_retorno=rd.tolist(),cruce_abs_max=np.max([vec(k,'cruce','L1') for k in [x,y,p,q]],axis=0).tolist(),
                       residuo_total_abs_max=np.max([vec(k,'residuo_flujo','L1') for k in [x,y,p,q]],axis=0).tolist(),
                       trabajos_y_carga_del_retorno=[vec(k,'trabajo_y_carga_g').tolist() for k in [x,p]],
                       absorcion_flujo_total=[vec(k,'flujo_borde56').tolist() for k in [y,q]]))
    out[window]=rows
print(json.dumps(out,sort_keys=True,indent=2,allow_nan=False))
