"""Read-only gate for two compensated shape directions and an independent perturbation."""
import json,sys,hashlib
from zipfile import ZipFile
from pathlib import Path
import numpy as np
p,out,root=map(lambda x:Path(x).resolve(),sys.argv[1:])
M=np.array([1.66414371e-6,1.84762579e-6])
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(name):
    return json.loads((p/(name+'.json')).read_text())
def load(name):
    info=J(name); path=p/(name+'.npz')
    assert sha(path)==info['sha_datos']
    return np.load(path),info
def avg(x,lo=200,hi=240):
    return np.trapezoid(x[lo:hi+1],axis=0)/(hi-lo)
def histories(A,B):
    delta=A-B
    f=delta[:,6:10].copy()
    f[:,::2]-=delta[:,10,None]
    I=(A[:,2:6]-A[0,2:6])-(B[:,2:6]-B[0,2:6])
    ar=[]
    for x in (A,B):
        res=(x[:,2:6]-x[0,2:6])+x[:,6:10]
        res[:,::2]-=x[:,10,None]
        ar.append(np.max(abs(res),axis=0))
    return f,-I,ar[0]+ar[1],I[:,2:]-I[:,:2]
def stat(f,I,cl,C):
    a=avg(f);h=[avg(f,200,220),avg(f,220,240)]
    U=np.maximum.reduce([abs(h[0]-a),abs(h[1]-a),np.max(abs(f-I),axis=0),cl,np.full(4,1e-10)])
    return dict(Y=a.tolist(),mitades=[k.tolist() for k in h],por_inventario=avg(I).tolist(),
      cierre_corona=np.max(abs(C-(f[:,:2]-f[:,2:])),axis=0).tolist(),
      corona=avg(C).tolist(),U_observado=U.tolist(),cierre_suma_por_rama=cl.tolist())
def family(A,B,gem):
    N=histories(A,B)
    return dict(cargada=stat(*N),gemela=stat(*gem),
      D=stat(N[0]-gem[0],N[1]-gem[1],N[2]+gem[2],N[3]-gem[3]),
      trabajo_cargada=[float(A[-1,10]),float(A[-1,11])])
N,n=load('NOMINAL');T,t=load('DIAGNOSTICO')
gem=histories(N['gem_on'],N['gem_off'])
r=family(N['on'],N['off'],gem);v=family(T['on'],T['off'],gem)
r['trabajo_gemela']=[float(N['gem_on'][-1,10]),float(N['gem_on'][-1,11])]
dt=N['don']-N['doff']
gf=dt[:,:,4:8].copy();gf[:,:,::2]-=dt[:,:,8,None]
ginv=dt[:,:,:4]-dt[0,:,:4]
g=avg(gf);g_inv=-avg(ginv)
gC=avg(ginv[:,:,2:]-ginv[:,:,:2])
gn=avg(N['don'][:,:,8]);wf=avg(N['doff'][:,:,8])
b=np.array(t['b'])
# Reading on/off and work derivative in the *same* coordinate basis of corrected incident budgets.
vals={}
for mode,f in [('cargada',g),('D',g)]:
    y=np.array(r[mode]['Y']); actual=np.array(v[mode]['Y'])
    pred=y+b@f
    bound=y+.10*abs(f).sum(axis=0)
    dev=actual-pred
    vals[mode]=dict(derivada=f.tolist(),nominal=y.tolist(),medido_diagnostico=actual.tolist(),
       avance_predicho=(b@f).tolist(),avance_medido=(actual-y).tolist(),residuo_diagnostico=dev.tolist(),
       superior_afin_componente_rectangulo=bound.tolist(),fraccion_de_minimos=(bound/np.tile(M,2)).tolist())
times=N['stock'][:,0].astype(int)
ii=np.searchsorted(times,[240,260,280,300])
jj=np.searchsorted(T['stock'][:,0],[240,260,280,300])
gd=N['dstock'][ii,:,:4]
tag=N['stock'][ii,3:7]; tv=T['stock'][jj,3:7]
predstock=tag+np.einsum('i,tik->tk',b,gd)
with np.errstate(divide='ignore',invalid='ignore'):
    errstock=tv-predstock
stock=dict(tau=[240,260,280,300],derivada=gd.tolist(),delta_diagnostico=(tv-tag).tolist(),
    error_diagnostico=errstock.tolist(),retencion_nominal=n['stock'],retencion_diagnostico=t['stock'],
    retencion_diagnostico_dt001=t['stock_dt001'])

# Match the published r40/r60 archives through the load and wait, not just the endpoint.
P=root/'checkpoints/Reserva'; S2=P/'paso2_20261117';S3=P/'paso3_20261118'
m2=json.loads((S2/'MANIFIESTO.json').read_text());m3=json.loads((S3/'MANIFIESTO_RETENCION.json').read_text())
def table(p,s):
    assert sha(p)==s
    return np.genfromtxt(p,delimiter=',',names=True)
a2=S2/'datos/fina_series.zip';assert sha(a2)==m2['archivos']['datos/fina_series.zip']['sha256']
with ZipFile(a2) as zf:
    with zf.open('gota_a010/serie.csv') as f:
        early=np.genfromtxt(f,delimiter=',',names=True)
    with zf.open('vacio_a010/serie.csv') as f:
        vac0=np.genfromtxt(f,delimiter=',',names=True)
last=vac0[vac0['tau']==105.][0];before=vac0[vac0['tau']==104.5][0]
stock['flujo_vacio_original_ultimo_medio_paso']=[float(last[k]-before[k]) for k in ('flujoE60','flujoQ60')]
key='datos/dt0005/gota_a010/serie.csv'
late=table(S3/key,m3[key]['sha256'])
chns=['flujoE40','flujoQ40','flujoE60','flujoQ60']
anchor=N['stock'][N['stock'][:,0]==240][0,7:11]
dif={}
for a0 in N['stock']:
    tt=a0[0]
    old0=early if tt<=240 else late
    row=old0[old0['tau']==tt][0]
    delta=a0[7:11]-(0 if tt<=240 else anchor)-[row[k] for k in chns]
    dif[str(int(tt))]=delta.tolist()
assert max(max(abs(x) for x in v) for v in dif.values())<2e-9
stock['delta_flujos_historicos']=dif
stock['exceso_no_estacionario_E_menos_09Q_tau300']={k:(float(a['saldos']['300'][0]-.9*a['saldos']['300'][1])) for k,a in [('nominal',n['stock']),('diagnostico',t['stock'])]}
key='datos/dt001/gemelo/serie.csv'
g0=table(S3/key,m3[key]['sha256'])
rough={int(x[0]):(x[3:5]-[g0[g0['tau']==x[0]][0][c] for c in ('E40','Q40')]).tolist() for x in T['stock_dt001']}
va,vb,vc=map(lambda tt:np.array(rough[tt]),[240,280,300])
rr=vc/va;dr=abs(vc-vb)/va
stock['retencion_diagnostico_dt001_gemela_dt001']=dict(saldos=rough,retencion=rr.tolist(),cambio_tardio=dr.tolist(),pasa=bool(np.all((rr>=.90)&(dr<.05))))
ell=vals['D']['superior_afin_componente_rectangulo']
chosen=None
if np.all(np.asarray(ell)>np.tile(M,2)) and np.all(np.asarray(vals['cargada']['superior_afin_componente_rectangulo'])[2:]>M):
    # Candidate gate demands more than marginal maxima; search for one common point.
    a=np.linspace(-.10,.10,101)
    par=np.stack(np.meshgrid(a,a),axis=-1).reshape(-1,2)
    P=par@g
    yd=np.array(r['D']['Y'])+P
    yc=np.array(r['cargada']['Y'])+P
    # Partial empirical screen; do not promote where the independent approximation
    # check would be extrapolated beyond the tested Euclidean radius.
    Un=np.asarray(r['D']['U_observado'])
    Uc=np.asarray(r['cargada']['U_observado'])
    ref=np.abs(vals['D']['residuo_diagnostico'])
    scores=np.min(np.c_[(yd-3*Un-ref)/np.tile(M,2),(yc[:,2:]-3*Uc[2:]-ref[2:])/M],axis=1)
    W=r['trabajo_cargada'][0]+par@gn
    legal=(np.linalg.norm(par,axis=1)<=np.linalg.norm(b)+1e-9)&(W<=1.7e-5)
    if np.any((scores>1.)&legal):
        k=int(np.argmax(np.where(legal,scores,-np.inf)))
        chosen=dict(b=par[k].tolist(),score=float(scores[k]))
out.mkdir(exist_ok=True,parents=True)
d=dict(orden_saldos=['E40','Q40','E60','Q60'],stock=stock,nominal=r,diagnostico=v,
    parametros_diagnostico=t['parametros'],calibracion=t['presupuestos'],superior_y_sensibilidad=vals,
    derivada_inventario=g_inv.tolist(),derivada_corona=gC.tolist(),derivada_trabajo=gn.tolist(),
    derivada_trabajo_apagado=wf.tolist(),concordancia_derivada_flujo_inventario=(g-g_inv).tolist(),
    mision_minimos=M.tolist(),candidato_modelo=chosen)
(out/'RESULTADO.json').write_text(json.dumps(d,indent=2,sort_keys=True,allow_nan=False)+'\n')
