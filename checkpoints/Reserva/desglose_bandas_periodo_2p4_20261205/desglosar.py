"""Postprocesado del adjunto guardado; no integra M2."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
root=Path(sys.argv[1])
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
cov=root/'datos/COVECTORES.npz'
receipt=json.loads((root/'RECIBO.json').read_text())
pub=json.loads((root/'lectura/RESULTADO.json').read_text())
assert sha(cov)==receipt['insumo_local']==pub['sha_covectores']
assert sha(root/'lectura/RESULTADO.json')==receipt['cotejo_byte_a_byte']['RESULTADO.json']
arch=np.load(cov,allow_pickle=False)
e=.025*np.arange(20481)
r=.5*(e[:-1]+e[1:])
kmod=2*np.pi/2.4
m2=float(arch['m2'])
def prepare(A,nu,c):
    u=r-c;k=np.sqrt(nu*nu-m2)
    s=abs(u)<24.
    z=np.pi*u/48.
    B=np.where(s,np.cos(z)**4,0.)
    Bp=np.where(s,-np.pi/12*np.sin(z)*np.cos(z)**3,0.)
    P=A*np.exp(1j*k*u)/r
    return s,k,B,Bp,P
def field(P,k,nu,b,bp):
    return np.array([P*b,P*(1j*nu*b+(k/nu)*bp)])
s0,k0,b0,b0p,P0=prepare(.010,3.2,120.)
A,nu,c=.0099976581551,3.19748124607,119.994582657
s,k,b,bp,P=prepare(A,nu,c)
assert np.array_equal(s,s0) and np.array_equal(r[s],arch['r'])
orig=field(P0,k0,3.2,b0,b0p)
central=field(P,k,nu,b,bp)
z=kmod*(r-120.)+2.85739
slow,fast=[field(P,k,nu,b*y,y*(bp+1j*j*kmod*b))
    for j in [-1,1] for y in [.025*np.exp(1j*j*z)]]
direct=field(P,k,nu,b*(1+.05*np.cos(z)),bp*(1+.05*np.cos(z))-b*.05*kmod*np.sin(z))-orig
decomp=[central-orig,slow,fast]
assert np.max(abs(np.sum(decomp,axis=0)-direct))<2e-19
assert not np.any(direct[:,~s])
def pull(d):
    q,v=d[:,s]
    a,b=np.stack((q.real,q.imag)),np.stack((v.real,v.imag))
    return np.einsum('ocn,cn->o',arch['ca'],a)+np.einsum('ocn,cn->o',arch['cv'],b)
nom=np.asarray(pub['base']['D'])
joint=nom+pull(direct)
vals=[pull(d) for d in decomp]
summed=nom+np.sum(vals,axis=0)
noSlow=joint-vals[1]
assert np.max(abs(summed-joint))<4e-19
previous=np.array([1.88129920e-6,2.08811150e-6,1.68432293e-6,1.90187886e-6])
assert np.max(abs(previous-joint))<6e-15
mins=np.array(pub['cribado']['r60_minimo'])
res=dict(orden=['E40','Q40','E60','Q60'],nominal=nom.tolist(),
    ajuste_portadora=vals[0].tolist(),banda_lenta=vals[1].tolist(),banda_rapida=vals[2].tolist(),
    prediccion_completa=joint.tolist(),sin_banda_lenta=noSlow.tolist(),
    margen_sin_lenta_r60=(noSlow[2:]-mins).tolist(),minimos_r60=mins.tolist(),
    numero_de_onda=dict(portadora=k,lenta=k-kmod,rapida=k+kmod),
    error_cierre_datos_ini=float(np.max(abs(np.sum(decomp,axis=0)-direct))),
    error_cierre_adjunto=float(np.max(abs(summed-joint))),
    error_frente_a_redondeo_informado=float(np.max(abs(previous-joint))),
    huella_covectores=sha(cov),estado_frontera='cerrada como indeterminada',evoluciones_M2=0)
print(json.dumps(res,sort_keys=True,indent=2))
