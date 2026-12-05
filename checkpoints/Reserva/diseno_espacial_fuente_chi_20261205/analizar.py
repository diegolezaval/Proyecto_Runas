"""Volume-weighted sensitivities and upper screens for the linearized design only."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
root, prior, data, out=map(lambda q:Path(q).resolve(),sys.argv[1:])
meta=json.loads((data/'ADQUISICION.json').read_text())
assert set(meta)=={'cargada','gemela'} and all(x['cotejo_adjunto'] for x in meta.values())
P=root/'checkpoints/Reserva'; D=P/'mision_paquete_negativo_20261125'
h={r:s for s,r in (line.split(maxsplit=1) for line in (D/'SHA256SUMS').read_text().splitlines())}
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def avg(x):return np.trapezoid(x[200:],axis=0)/40
r=(np.arange(1600)+.5)*.025
ed=np.arange(1601)*.025
w=np.diff(ed**3)/3
p0=np.where(r<6,np.cos(np.pi*r/12)**4,0.)
rho=float(np.linalg.norm(np.sqrt(w)*p0))
which=('cargada','gemela')
oldfile=prior/'RESULTADO.json'
arch=json.loads(oldfile.read_text())
y40=[]; dy=[]; W=[]; G=[]; Y=[]
for c in which:
    a=meta[c]; nom=data/c/'nominal.npy'; gra=data/c/'gradiente.npy'; tangent=data/c/'tangente.npy'
    assert sha(nom)==a['sha_nominal'] and sha(gra)==a['sha_gradiente'] and sha(tangent)==a['sha_tangente']
    R=np.load(nom);K=np.load(gra); TV=np.load(tangent)
    G.append(K)
    p=f'datos/temporal/{c}_sin/serie.csv'
    rc=D/p; assert sha(rc)==h[p]==a['sha_apagada']
    tab=np.genfromtxt(rc,names=True,delimiter=',')[:241]
    assert np.array_equal(tab['s'],np.arange(241))
    y=R[:,6:10]-np.column_stack([tab[k] for k in ('FE40','FQ40','FE60','FQ60')])
    y[:,::2]-=R[:,10,None]
    Y.append(avg(y))
    W.append(avg(R[:,10]))
    deriv=avg(TV)
    dy.append(deriv)
    cov=a['gradiente_contraido']
    x=np.array(arch['coeficientes'][c])
    expected=.5*(x[1,:]+x[4,:])
    expected_raw=expected[:4].copy(); expected_raw[::2]+=expected[4]
    check=np.r_[expected_raw,expected[4]]
    a['derivada_desde_barrido_temporal']=check.tolist()
    a['desacuerdo_con_barrido_temporal']=abs(deriv-check).tolist()
    np.testing.assert_allclose(avg(y),arch['finita'][c]['media'],rtol=0,atol=1e-11)
G=np.asarray(G); Y=np.asarray(Y); W=np.asarray(W)
K=G[:,:4,:].copy()
K[:,::2,:]-=G[:,4:5,:]
d=K[0]-K[1]; crown=d[:2]-d[2:]
y=Y[0]-Y[1]; cs=y[:2]-y[2:]
# For any covector a, c=a/sqrt(w) is its dual representation in Euclidean volume coordinates.
def one(g,y0):
    c=g/np.sqrt(w)
    norm=float(np.linalg.norm(c))
    w0=rho*norm
    cur=float(g@p0)
    factors=[]
    for lo,hi in zip([0,6,12,24],[6,12,24,40]):
        m=(r>=lo)&(r<hi)
        v=float(np.linalg.norm(c[m]))
        factors.append(dict(r=[lo,hi],norma_dual=v,fraccion_norma_cuadrada=(v/norm)**2 if norm else 0.,
                            contraccion_con_p0=float(g[m]@p0[m])))
    # Certified only for the linear objective: two outer relaxations, independent of work and clipping.
    upper=float(y0-cur+min(w0, np.sum(abs(g))))
    return dict(nominal=float(y0),norma_dual=norm,delta_local_abs_max=.25*w0,
                contraccion_p0=cur,superior_local=float(y0+.25*w0),
                superior_igual_intensidad=upper,superior_solo_Cauchy=float(y0-cur+w0),
                bandas=factors)
Q={}
for i,c in enumerate(which):
    Q[c]={k:one(g,v) for k,g,v in zip(['YE40','YQ40','YE60','YQ60','W'],[*K[i],G[i,4]],np.r_[Y[i],W[i]])}
Q['D']={k:one(g,v) for k,g,v in zip(['E40','Q40','E60','Q60','E_corona','Q_corona'],[*d,*crown],np.r_[y,cs])}
Q['flujo_bruto']={c:{k:one(G[i,j],Y[i,j]+(W[i] if j%2==0 else 0.)) for j,k in enumerate(['FE40','FQ40','FE60','FQ60'])} for i,c in enumerate(which)}

# Native archived half-scale shot: this tests amplitude curvature along p0 only.
half=np.array([arch['lecturas']['d1p']['resumen'][c]['media'] for c in which])
pred_half=Y-.5*np.asarray([k@p0 for k in K])
control_escala={c:dict(medido=half[i].tolist(),pronostico_afin=pred_half[i].tolist(),
                      residual=(half[i]-pred_half[i]).tolist()) for i,c in enumerate(which)}
control_escala['D']=dict(medido=(half[0]-half[1]).tolist(),pronostico_afin=(pred_half[0]-pred_half[1]).tolist(),
                       residual=((half[0]-half[1])-(pred_half[0]-pred_half[1])).tolist())

M={'E40':1.66414371e-6,'Q40':1.84762579e-6,'E60':1.66414371e-6,'Q60':1.84762579e-6}
for k,m in M.items():
    Q['D'][k]['fraccion_superior_igual_intensidad']=Q['D'][k]['superior_igual_intensidad']/m
    Q['D'][k]['fraccion_superior_local']=Q['D'][k]['superior_local']/m

# Optional narrower outer relaxation of the linearized problem, keeping signed
# work within the same 5% in each donor. Every dual trial is a valid linear bound.
Hwork=G[:,4,:]
Hw=Hwork/np.sqrt(w)
Wtol=.05*abs(W)
def work_relax(g,y0):
    def upper(mu):
        b=g-mu@Hwork
        u=rho*np.linalg.norm(b/np.sqrt(w))
        return float(y0-b@p0+min(u,np.sum(abs(b)))+Wtol@abs(mu))
    opt=minimize(upper,np.zeros(2),method='Powell',options={'xtol':1e-10,'ftol':1e-13,'maxiter':80})
    mu=opt.x if upper(opt.x)<upper(np.zeros(2)) else np.zeros(2)
    return dict(superior_modelo=upper(mu),multiplicadores=mu.tolist(),max_cambio_trabajo=Wtol.tolist())
for k,g,v in zip(M,d,y):
    Q['D'][k]['relajacion_trabajo_por_rama']=work_relax(g,v)
summary=dict(observables_brutos=['FE40','FQ40','FE60','FQ60','W'],norma_FV_original=rho,
    caps_trabajo=dict(tolerancia_rel_W_por_rama=.05,W_firmado=1.7e-5,W_positivo=3.4e-5),
    perturbacion_local_rel=.25,lecturas=Q,controles=meta,control_curvatura_media_escala=control_escala,referencia_temporal_sha=sha(oldfile),
    objetivo=M,criterios_que_excluye_relajacion_lineal=[k for k in M if Q['D'][k]['superior_igual_intensidad']<=M[k]],
    alcance='Sensibilidad diferencial local: no es una cota de la respuesta no lineal ni del error de propagación.')
out.mkdir(exist_ok=True,parents=True)
(out/'RESULTADO.json').write_text(json.dumps(summary,indent=2,sort_keys=True,allow_nan=False)+'\n')
# Binned radial integrals and metric-normalized dual norms, not raw state.
groups=np.r_[G[0],G[1],K[0],K[1],d,crown]
names=[f'{prefix}_{v}' for prefix,seq in
    [('cbruto',['FE40','FQ40','FE60','FQ60','W']),('gbruto',['FE40','FQ40','FE60','FQ60','W']),
     ('c',['YE40','YQ40','YE60','YQ60']),('g',['YE40','YQ40','YE60','YQ60']),
     ('D',['E40','Q40','E60','Q60','Ec','Qc'])] for v in seq]
rows=[]
for i in range(40):
    m=(r>=i)&(r<i+1.)
    rows.append([i,i+1,*groups[:,m].sum(axis=1),*np.sqrt((groups[:,m]**2)@(1/w[m]))])
np.savetxt(out/'SENSIBILIDAD_POR_RADIO.csv',rows,delimiter=',',
    header=','.join(['r0','r1',*[v+'_integral' for v in names],*[v+'_norma_dual' for v in names]]),
    comments='',fmt='%.16g')
