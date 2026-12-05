"""Cuatro cortes guardados y cambios de perfil por carga. No evoluciona M2."""
import sys,json,hashlib
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.sparse import bmat,diags
from scipy.sparse.linalg import spsolve
root=Path(sys.argv[1]).resolve()
s2=root/'checkpoints/Reserva/paso2_20261117'; s3=root/'checkpoints/Reserva/paso3_20261118'
sys.path[:0]=[str(s2),str(root/'herramientas')]
from modelo_m2 import BENCHMARK as model
import ensayo
ensayo.RADIUS=256
g=ensayo.Grid(.025); fine=ensayo.Grid(.0125)
r=g.r; tags={'c':'gota_a010','g':'gemelo'}
zones={'nucleo':r<40,'corona':(r>=40)&(r<60),'nucleo20':r<20}
tau=(240,260,280,300)
initman=json.loads((s2/'MANIFIESTO.json').read_text())['archivos']
retman=json.loads((s3/'MANIFIESTO_RETENCION.json').read_text())
hashes={}
def load(t,tag,dt='dt0005'):
    if t==240:
        rel=f'datos/{tag}.npz'; p=s2/rel; sha=initman[rel]['sha256']
    else:
        rel=f'datos/{dt}/{tag}/tau{t}.npz'; p=s3/rel; sha=retman[rel]['sha256']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
    hashes[str(p.relative_to(root))]=sha
    with np.load(p,allow_pickle=False) as z:
        assert float(z['tau'])==t and float(z['dx'])==.025
        assert float(z['dt'])==(.001 if t==240 or dt=='dt001' else .0005)
        q,v=z['q'],z['v']
    assert q.shape==v.shape==(3,g.n) and np.isfinite(q).all() and np.isfinite(v).all()
    return q[0]+1j*q[1],v[0]+1j*v[1],q[2],v[2]
def clockstate(x,ref,rad=40):
    ix=r<rad
    theta=np.angle(np.sum(g.w[ix]*ref[ix]*x[0][ix]))
    z=np.exp(-1j*theta)
    return np.stack((x[0]*z,x[1]*z,x[2],x[3])),float(theta)
def charge(x,m):
    return float(8*np.pi*np.sum(g.w[m]*np.imag(np.conj(x[0][m])*x[1][m])))
profile_path=root/'validacion/P06/rama/perfil_w0.90000.csv'
raw=np.loadtxt(profile_path,delimiter=',',skiprows=1)
hashes[str(profile_path.relative_to(root))]=hashlib.sha256(profile_path.read_bytes()).hexdigest()
def eqsys(grid,w,F):
    f,z=F;af,az=model.forces(f,z,w)
    b=model.amplitude_jacobian(f,z,w)
    J=bmat([[grid.A+diags(b[0,0]),diags(b[0,1])],
            [diags(b[1,0]),grid.A+diags(b[1,1])]],format='csc')
    return np.r_[grid.A@f+af,grid.A@z+az],J
@lru_cache(maxsize=None)
def stationary(grid,w):
    rr=np.minimum(grid.r,raw[-1,0]); F=np.array([CubicHermiteSpline(raw[:,0],raw[:,i],raw[:,i+1])(rr) for i in (1,3)])
    F[:,grid.r>=raw[-1,0]]=0
    for _ in range(12):
        res,J=eqsys(grid,w,F)
        if np.max(abs(res))<5e-12: break
        F-=spsolve(J,res).reshape(F.shape)
    else: raise RuntimeError('equilibrium did not converge')
    f,z=F
    d=spsolve(J,np.r_[2*w*f,np.zeros(len(f))]).reshape(F.shape)
    return F,d,float(np.max(abs(res)))
def stock(grid,w,F,d,rad):
    inside=grid.r<rad; f=F[0,inside]; fw=d[0,inside]; W=grid.w[inside]
    return 8*np.pi*w*np.dot(W,f*f),8*np.pi*np.dot(W,f*f+2*w*f*fw)
def get(grid,q,rad):
    w=.9
    for _ in range(8):
        F,d,res=stationary(grid,w)
        a,b=stock(grid,w,F,d,rad)
        if abs(a-q)<1e-8:break
        w+=(q-a)/b
    else:raise RuntimeError((q,rad,a-q))
    f,z=F
    return w,F,d,np.array([f,1j*w*f,z,np.zeros(len(f))]),res,b
def metrics(A,zone):
    Z=A[:,zone]; W=g.w[zone]
    return dict(max=abs(Z).max(axis=1).tolist(),rms=np.sqrt((abs(Z)**2)@W/W.sum()).tolist(),
                R_L2=np.sqrt((abs(Z)**2)@W).tolist())
def summary(R):
    return {name:metrics(R,m) for name,m in zones.items()}
def parameter_set(t,rad,dt='dt0005',align=40):
    obs={d:load(t,tag,dt) for d,tag in tags.items()}; Q={d:charge(x,r<rad) for d,x in obs.items()}
    eq={d:get(g,Q[d],rad) for d in tags}
    aligned={d:clockstate(obs[d],eq[d][1][0],align) for d in tags}
    X={d:aligned[d][0] for d in tags}
    measured=X['c']-X['g']; predicted=eq['c'][3]-eq['g'][3]
    errors={d:X[d]-eq[d][3] for d in tags}
    compact={d:np.stack([errors[d][0],X[d][1]-1j*eq[d][0]*X[d][0],errors[d][2],errors[d][3]]) for d in tags}
    return Q,eq,aligned,measured,predicted,errors,compact
records={}; blocks={}; flow_fit={}; maxrad=60
for t in tau:
    Q,eq,A,O,B,errors,comp=parameter_set(t,40)
    rg=r<40
    w,F,d,_,_,J=eq['g']
    dw=(Q['c']-Q['g'])/J
    tangent=dw*np.array([d[0],1j*(F[0]+w*d[0]),d[1],np.zeros(g.n)])
    dr=parameter_set(t,60,align=40)
    al=parameter_set(t,40,align=30)
    T=parameter_set(t,40,dt='dt001') if t>240 else None
    wf,Ff,df,_,_,Jf=get(fine,Q['g'],40)
    dwf=(Q['c']-Q['g'])/Jf
    f0=dwf*np.array([df[0],1j*(Ff[0]+wf*df[0]),df[1],np.zeros(fine.n)])
    refined=np.array([np.interp(r,fine.r,a.real)+1j*np.interp(r,fine.r,a.imag) for a in f0])
    pth=np.array([eq[d][0] for d in tags])
    R=O-B; blocks[t]=comp
    records[t]=dict(Q_r40=Q,Q_r60=dr[0],omega=pth.tolist(),delta_omega=pth[0]-pth[1],
        theta={d:A[d][1] for d in tags},
        observado=summary(O),predicho=summary(B),residuo=summary(R),
        componente_imaginaria_residuo=summary(R.imag),componente_real_residuo=summary(R.real),
        absoluto_individual={d:summary(x) for d,x in errors.items()},
        corrotante_individual={d:summary(x) for d,x in comp.items()},
        corrotante_diferencia=summary(comp['c']-comp['g']),
        dependencias=dict(lineal_vs_finito=summary(tangent-B),rama_fina_vs_principal=summary(refined-tangent),
                           carga_r40_r60=summary(dr[4]-B),fase_r30_r40=summary(al[3]-O),
                           temporal_observado=summary(T[3]-O) if T else None,temporal_residuo=summary(T[3]-T[4]-R) if T else None),
        Q_predicho_por_regiones={d:[8*np.pi*eq[d][0]*np.dot(g.w[z],eq[d][1][0,z]**2) for z in (r<40,(r>=40)&(r<60))] for d in tags},
        chi_modelo_res_max=max(eq[d][4] for d in tags))
    amp=abs(A['c'][0][0])-abs(A['g'][0][0])-B[0].real
    records[t]['residuo_invariante_de_fase_modulo_Phi']={
      name:float(np.sqrt(np.dot(g.w[m],amp[m]**2)/g.w[m].sum())) for name,m in zones.items()}
    def currents(x):
        q,v,z,vz=x
        jj=[]
        for rad,i in ((40,g.core),(60,g.port)):
            L,R=i-1,i; k=4*np.pi*rad*rad/g.dx
            E=-k*(np.real(np.conj(v[L]+v[R])*(q[R]-q[L]))+.5*(vz[L].real+vz[R].real)*(z[R]-z[L]).real)
            Q=-2*k*np.imag(np.conj(q[L])*q[R])
            jj.append([float(E),float(Q)])
        return np.array(jj)
    records[t]['flujos_instantaneos_firmados_r40_r60_E_Q']={
      name:currents(A[name][0]).tolist() for name in tags}
    records[t]['flujos_instantaneos_diferencia_r40_r60_E_Q']=(currents(A['c'][0])-currents(A['g'][0])).tolist()
    v=O[1]; pv=B[1]
    fit=abs(np.vdot(B[0,rg]*g.w[rg],O[0,rg])) / (np.linalg.norm(B[0,rg]*np.sqrt(g.w[rg]))*np.linalg.norm(O[0,rg]*np.sqrt(g.w[rg])))
    records[t]['correlacion_absoluta_forma_Phi_core']=float(fit)
# Diagnose a stationary spatial shape and what fraction of its norm is in the core.
# With only four samples, these are coherence diagnostics, not a frequency or eigenmode.
diag={}
for k in ('c','g','D'):
    X=np.stack([blocks[t][k] if k!='D' else blocks[t]['c']-blocks[t]['g'] for t in tau])
    diag[k]={}
    for z,m in zones.items():
        row=X[:,:,m]*np.sqrt(g.w[m])
        x=np.c_[row[:,0].real,row[:,2].real]
        v=np.c_[row[:,1].real,row[:,3].real]
        xx=x-x.mean(axis=0)
        _,s,h=np.linalg.svd(xx,full_matrices=False)
        coeff=xx@h[0]; vp=v@h[0]
        diag[k][z]=dict(posiciones_proyeccion=coeff.tolist(),velocidades_proyeccion=vp.tolist(),
            fraccion_variacion_forma_svd=float(s[0]**2/np.sum(s**2)),
            media_rms_real=np.sqrt(np.mean(np.sum(x*x,axis=1))/g.w[m].sum()).item())
# Compare two simple hypotheses without treating a four-cut fit as a certified mode.
for tag in ('c','g','D'):
    for zn in zones:
        a=diag[tag][zn]
        y=np.array(a['posiciones_proyeccion'])
        v=np.array(a['velocidades_proyeccion'])
        ts=np.arange(4)*20.
        yv=np.r_[y,20*v]
        def mat(w):
            return np.block([[np.ones((4,1)),np.cos(w*ts)[:,None],np.sin(w*ts)[:,None]],
             [np.zeros((4,1)),-20*w*np.sin(w*ts)[:,None],20*w*np.cos(w*ts)[:,None]]])
        def err(w):
            M=mat(w)
            return np.linalg.norm(M@np.linalg.lstsq(M,yv,rcond=None)[0]-yv)/np.linalg.norm(yv)
        def sweep(lo,hi):
            om=np.linspace(lo,hi,1200); err0=np.array([err(w) for w in om]); k=np.argmin(err0)
            return [float(om[k]),float(err0[k])]
        a['ajuste_hipotesis_armonico_constante_con_velocidades']={
          'bajo_Nyquist':sweep(.01,np.pi/20-.001),'sobre_Nyquist_control_alias':sweep(np.pi/20+.001,.5)}
        X=np.stack([blocks[t][tag] if tag!='D' else blocks[t]['c']-blocks[t]['g'] for t in tau])
        rm=zones[zn]
        row=X[:,:,rm]*np.sqrt(g.w[rm]); y2=np.c_[row[:,0].real,row[:,2].real]
        y2a=y2-y2[:3].mean(axis=0)
        H=np.linalg.svd(y2a[:3],full_matrices=False)[2][0]
        a['frac_varianza_corte_300_en_eje_aprendido_240_260_280']=float((y2a[3]@H)**2/(y2a[3]@y2a[3]))
        pos=r[rm]; Hp=H[:len(pos)]**2+H[len(pos):]**2
        a['radio_RMS_forma_aprendida']=float(np.sqrt(np.dot(Hp,pos**2)))
        a['fraccion_forma_aprendida_r_menor_12']=float(Hp[pos<12].sum())
d_box=json.loads((root/'checkpoints/Reserva/traza_historica_r60_20261202/RESULTADO.json').read_text())
errs={}
for t in tau:
    vv=[next(y for y in x['estado'] if y['tau']==t) for x in d_box['ramas'].values()]
    errs[t]={k:float(max(np.asarray(y[k]).max() for y in vv)) for k in ('abs_q','abs_v')}
out=dict(cols=['Phi','Phi_punto','chi','chi_punto'], malla=[256,.025],ventana=list(tau),
         notas='La diferencia de paso sólo controla la evolución post 240. No existe cota de propagación espacial completa de las formas archivadas.',
         insumos=hashes,registros=records,coherencia=diag,control_previo_R256_vs_R512=errs,nyquist_rad=np.pi/20,ancho_angular_ventana=2*np.pi/60)
Path(sys.argv[2]).write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
