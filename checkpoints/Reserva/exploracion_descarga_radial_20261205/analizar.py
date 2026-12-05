"""Reconstruct the archived control, identify local responses and select at most one common waveform."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
root,data,out=map(lambda p:Path(p).resolve(),sys.argv[1:4])
M=root/'checkpoints/Reserva/mision_paquete_negativo_20261125'
L=M.parent/'mision_extraccion_radial_20261124'
H={p:s for s,p in (line.split(maxsplit=1) for line in (M/'SHA256SUMS').read_text().splitlines())}
T=np.array([1.66414371e-6,1.84762579e-6])
CASES=('cargada','gemela')
COLS=('E40','Q40','E60','Q60')
F=('FE40','FQ40','FE60','FQ60')
N=['Y_E40','Y_Q40','Y_E60','Y_Q60','W','W_pos','W_pos_por_celda']
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
    assert sha(p)==h,p
    z=np.genfromtxt(p,delimiter=',',names=True)[:241]
    assert np.array_equal(z['s'],np.arange(241)),p
    return z
def cols(x,keys):return np.column_stack([x[k] for k in keys])
def avg(x,lo=200,hi=240):
    z=x[lo:hi+1]
    return (z[1:-1].sum(axis=0)+.5*(z[0]+z[-1]))/(hi-lo)
def histories(y,z):
    W=y['W']-z['W']; wy=cols(y,F); wz=cols(z,F)
    J=cols(y,COLS); K=cols(z,COLS)
    dy=J-J[0]; dz=K-K[0]
    WW=np.c_[W,W*0,W,W*0]
    r1=y['W']; r0=z['W']
    W1=np.c_[r1,r1*0,r1,r1*0]; W0=np.c_[r0,r0*0,r0,r0*0]
    R=wy-wz-WW
    B=dz-dy
    cerr=np.max(abs(dy+wy-W1),axis=0)+np.max(abs(dz+wz-W0),axis=0)
    return R,B,cerr,dy[:,2:]-dy[:,:2]-(dz[:,2:]-dz[:,:2])
def stats(r,b,cl,cor):
    y=avg(r); u1=abs(avg(r,200,220)-y);u2=abs(avg(r,220,240)-y)
    e=np.max(abs(r-b),axis=0)
    U=np.maximum.reduce([u1,u2,e,cl,np.full(4,1e-10)])
    return dict(media=y.tolist(),mitades=[avg(r,200,220).tolist(),avg(r,220,240).tolist()],
      U_observado=U.tolist(),inferido_por_inventario=avg(b).tolist(),inicio_s240=r[-1].tolist(),
      cierre_suma=cl.tolist(),max_flujo_vs_inv=e.tolist(),corona=avg(cor).tolist(),
      cierre_corona_max=np.max(abs(cor-(r[:,:2]-r[:,2:])),axis=0).tolist())
def pair(y,z):
    ans={}
    for c in CASES:ans[c]=stats(*histories(y[c],z[c]))
    A,B=[histories(y[c],z[c]) for c in CASES]
    ans['D']=stats(A[0]-B[0],A[1]-B[1],A[2]+B[2],A[3]-B[3])
    return ans
def legacy():
    eng=json.loads((L/'datos/EJECUCION.json').read_text())
    hs={z['ruta']:z['sha256_serie'] for z in eng['series']}
    y,z=[{c:load(L/f'datos/principal/{c}/{mode}/serie.csv',hs[f'principal/{c}/{mode}']) for c in CASES}
      for mode in ('encendida','apagada')]
    a=pair(y,z)
    ctrl=json.loads((L/'RESULTADO.json').read_text())
    for c in ('cargada','gemela','D'):
        for i,(rad,key) in enumerate([('40','E'),('40','Q'),('60','E'),('60','Q')]):
            assert abs(a[c]['media'][i]-ctrl['lecturas'][rad][key][c]['media'])<1e-14
    for c in CASES:a[c]['trabajo_firmado']=float(y[c]['W'][-1])
    return a
def measure(run):
    p=data/run
    rec=json.loads((p/'RECIBO.json').read_text())
    z={}; y={}
    dt=rec['cargada']['dt']
    for c in CASES:
        ctrl=f'datos/{"temporal" if dt==.001 else "principal"}/{c}_sin/serie.csv'
        assert rec[c]['sha_apagada']==H[ctrl]
        z[c]=load(M/ctrl,H[ctrl]);y[c]=load(p/f'{c}.csv',rec[c]['sha_serie'])
        assert sha(p/f'{c}_caras.npy')==rec[c]['sha_caras']
    a=pair(y,z);vec=[]
    for c in CASES:
        W=[float(y[c][key][-1]) for key in ('W','Wpos','Wpos_celdas')]
        a[c]['trabajo_firmado_y_positivo']=W
        vec.append(a[c]['media']+W)
    return rec['cargada']['x'],np.asarray(vec),a
runs=[f'd{i}{s}' for i in range(4) for s in 'pm']
read=[measure(k) for k in runs]
X=np.array([x[0] for x in read]);Y=np.array([x[1] for x in read])
def mat(X):
    a,b=X.T
    return np.column_stack((a,b,a*a,a*b,b*b))
Z=mat(X)
C=np.linalg.lstsq(Z,Y.reshape(8,-1),rcond=None)[0].reshape(5,2,len(N))
P=Z@C.reshape(5,-1)
err=(P-Y.reshape(8,-1)).reshape(Y.shape)
LO=[]
for i in range(4):
    testing=(np.arange(8)//2)==i
    rank=int(np.linalg.matrix_rank(Z[~testing]))
    if rank==5:
        Hc=np.linalg.lstsq(Z[~testing],Y.reshape(8,-1)[~testing],rcond=None)[0]
        err_i=(Z[testing]@Hc-Y.reshape(8,-1)[testing]).reshape(2,2,len(N))
        LO.append(dict(direccion=i,rango=rank,max_abs=np.max(abs(err_i),axis=0).tolist(),
          max_abs_D=np.max(abs(err_i[:,0]-err_i[:,1]),axis=0).tolist()))
    else:
        _,_,null=np.linalg.svd(Z[~testing],full_matrices=True)
        LO.append(dict(direccion=i,rango=rank,nulidad=null[rank:].tolist()))
pp=Y[::2];mm=Y[1::2]
slope=(pp-mm)/.5
even=(pp+mm)/.125
cross=[(even[2]-(even[0]+even[1])*.5)*2,((even[0]+even[1])*.5-even[3])*2]
u=np.arange(-100,101,dtype=float)*.005
xy=np.stack(np.meshgrid(u,u),axis=-1).reshape(-1,2)
norm=np.linalg.norm(xy,axis=1)
xy=xy[norm<=.5000000001];norm=np.linalg.norm(xy,axis=1)
YY=(mat(xy)@C.reshape(5,-1)).reshape(-1,2,len(N))
Delta=YY[:,0]-YY[:,1]
metrics=np.c_[YY[:,0,2:4]/T,Delta[:,2:4]/T]
score=metrics.min(axis=1)
work=np.all((YY[:,:,4]<=1.7e-5)&(YY[:,:,5]<=3.4e-5),axis=1)
ad=(Delta[:,:2]>0).all(axis=1)&work
def best(mask):
    ix=np.flatnonzero(mask)
    if not len(ix):return None
    k=ix[np.lexsort((xy[ix,1],xy[ix,0],norm[ix],-score[ix]))[0]]
    return dict(x=xy[k].tolist(),puntuacion=float(score[k]),cargada=YY[k,0].tolist(),
                gemela=YY[k,1].tolist(),D=Delta[k].tolist(),normalizados=metrics[k].tolist())
b=best(ad)
sel=dict(candidato=b if b is not None and b['puntuacion']>0 else None,
    max_con_restriccion_nuclear=b,max_con_tope_trabajo=best(work),muestras_grilla=len(xy),
    maximos_marginales_en_grilla_bajo_trabajo=np.max(np.c_[YY[:,0,:4],Delta[:,:4]][work],axis=0).tolist(),
    minimos_marginales_en_grilla_bajo_trabajo=np.min(np.c_[YY[:,0,:4],Delta[:,:4]][work],axis=0).tolist(),
    cantidad_signos_principales=int(np.count_nonzero((score>0)&ad)))
out.mkdir(exist_ok=True,parents=True)
def emit(name,obj):
    (out/name).write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
emit('SELECCION.json',sel)
fin=None; dt=None; gate=False
if (data/'finita'/'RECIBO.json').exists():
    xf,vf,fin=measure('finita')
    assert xf==sel['candidato']['x']
    full=sel['candidato']
    fin['desacuerdo_vs_ajuste']=(vf-np.asarray([full[c] for c in CASES])).tolist()
    fin['desacuerdo_D_vs_ajuste']=((vf[0]-vf[1])-np.asarray(full['D'])).tolist()
    # Total differential shell balance closes; r40 must itself support the mission differential without relying on shell loss.
    n=np.asarray(fin['D']['media']); un=np.asarray(fin['D']['U_observado'])
    shell=np.asarray(fin['D']['corona']); cier=np.asarray(fin['D']['cierre_corona_max'])
    fin['paso_nuclear_con_U_observado']=bool(np.all(n[:2]-3*un[:2]>T) and np.all(shell>=-3*cier))
    gate=bool(np.all(n[2:]>T) and np.all(np.asarray(fin['cargada']['media'][2:])>T) and fin['paso_nuclear_con_U_observado'])
if (data/'paso'/'RECIBO.json').exists():
    _,_,dt=measure('paso')
    for c in (*CASES,'D'):
        dif=abs(np.asarray(fin[c]['media'])-np.asarray(dt[c]['media']))
        U=np.maximum.reduce([dif,np.asarray(fin[c]['U_observado']),np.asarray(dt[c]['U_observado'])])
        dt[c]['U_observado_mas_dt']=U.tolist()
        dt[c]['inferior_menos_3U_observado']=(np.asarray(dt[c]['media'])-3*U).tolist()
emit('RESULTADO.json',dict(columnas=N,variables=['x1','x2','x1^2','x1*x2','x2^2'],
    bases_norm=.25,lecturas={k:{'x':x,'resumen':r} for k,(x,v,r) in zip(runs,read)},
    coeficientes={c:C[:,i].tolist() for i,c in enumerate(CASES)},coeficientes_D=(C[:,0]-C[:,1]).tolist(),
    central_pendiente=slope.tolist(),cuadratico_par=even.tolist(),cruce_por_dos_diagonales=np.asarray(cross).tolist(),
    ajuste_max_residuo=np.max(abs(err),axis=0).tolist(),
    ajuste_max_residuo_D=np.max(abs(err[:,0]-err[:,1]),axis=0).tolist(),omitir_direccion=LO,
    historico_control_R384=legacy(),seleccion=sel,finita=fin,activa_control_paso=gate,control_paso=dt))
