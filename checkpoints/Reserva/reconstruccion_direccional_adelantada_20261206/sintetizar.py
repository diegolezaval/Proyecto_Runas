"""Compare existing output with immutable historical receipts; no evolution."""
import json,sys
from pathlib import Path
import numpy as np
from barrer import integra,dt
d=Path(sys.argv[1]); report=json.loads((d/'RESULTADO.json').read_text())
ref=json.loads(Path(__file__).with_name('ARCHIVO_COMPARADO.json').read_text())
r0,r1=(report[k] for k in ('original','adelantada'))
advantage={}; receipts={}
for name,r,hist in [('original',r0,{str(row[0]):row[1:] for row in ref['R0']}),('adelantada',r1,ref['RA'])]:
    err={k:np.subtract(v,hist[k]).tolist() for k,v in r['estados'].items() if k in hist}
    receipts[name]=dict(error_inventarios=err,maximo_abs_inventarios=float(np.max(abs(np.array(list(err.values()))))))
for window in ['125_156','125_240','156_240']:
    a,b=(r['ventanas'][window] for r in (r0,r1)); v={}
    for tag in ['entrada','salida','cruce']:
       v[tag]={'diferencia_firmada':np.subtract(b[tag]['firmado'],a[tag]['firmado']).tolist(),
          'original_firmado':a[tag]['firmado'],'original_L1':a[tag]['L1'],'adelantada_firmado':b[tag]['firmado'],'adelantada_L1':b[tag]['L1']}
    v['max_error_reconstruccion_L1']=np.max([a['reconstruccion']['L1'],b['reconstruccion']['L1']],axis=0).tolist()
    v['max_reasignacion_corte_L1']={k:np.max(z['contraste_cortes']['L1'],axis=0).tolist() for k,z in [('original',a),('adelantada',b)]}
    aT,bT=map(int,window.split('_'))
    def pull(name,start):
        z=np.load(d/(name+'.npy'),mmap_mode='r')[(aT-start)*1000:(bT-start)*1000+1]
        zj=z[:,0,None]-z[:,2:]
        return [integra(z[:,0,None])-integra(zj)-integra(z[:,2:]),integra(z[:,2:])]
    x,i=pull('original',0);y,j=pull('adelantada',-384)
    ts=(aT+np.arange(len(x))*dt)[:,None]
    def norm(a):
        return np.trapezoid(abs(np.concatenate([a,(ts*a[:,:,0])[...,None]],axis=2)),dx=dt,axis=0).tolist()
    v['diferencia_cruce_L1']=norm(y-x)
    v['diferencia_entrada_L1']=norm(j-i)
    v['diferencia_reasignacion_corte_L1']=norm((j-i)-(j-i)[:,1:2])
    advantage[window]=v
budgets={}
for end in (105,156,240):
    a,b=(np.array(r['ventanas'][f"{r['t0']}_{end}"]['entrada']['firmado']) for r in (r0,r1))
    a[:,2]/=a[:,0]; b[:,2]/=b[:,0]
    budgets[str(end)]=(b-a).tolist()
print(json.dumps(dict(cortes=[58,60,62],inventarios=receipts,ventanas=advantage,presupuestos_truncados=budgets),indent=2,sort_keys=True))
