"""Lee la espera sin evolucionar; forma y división entrenamiento/validación fijas."""
import hashlib,sys,json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.ndimage import uniform_filter1d
from io import BytesIO
root,raw,forma,zipr60,out=map(lambda x:Path(x).resolve(),sys.argv[1:])
out.mkdir(exist_ok=False,parents=True)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
meta=json.loads((raw/'ADQUISICION.json').read_text())
hsha=sha(forma)
assert hsha=='9e8b59b8a06192e4f061300f695798f065bb8cf64e403ccae33428ab75f58493'
r,w,hf,hz,fc,zc,fg,zg=np.load(forma,allow_pickle=False)
p40=r<40
t=np.arange(1201)*.05; tr=t<30; va=~tr
pulse_r=[14,16,18,20,22,26,32,40]
ix=[int(np.searchsorted(r,x)) for x in pulse_r]
def unpack(X,f,z):
    q=X[:,0,0]+1j*X[:,0,1]; v=X[:,1,0]+1j*X[:,1,1]
    Z=q[:,p40]@(w[p40]*f[p40]); V=v[:,p40]@(w[p40]*f[p40])
    a=np.angle(Z); adot=np.imag(V/Z); rot=np.exp(-1j*a)
    q=q*rot[:,None]; v=v*rot[:,None]
    P=np.stack([q-f,X[:,0,2]-z],axis=1)
    D=np.stack([v-1j*adot[:,None]*q,X[:,1,2]],axis=1)
    U=np.stack([P[:,0]@(2*w*hf),P[:,1]@(w*hz)],axis=1)
    dU=np.stack([D[:,0]@(2*w*hf),D[:,1]@(w*hz)],axis=1)
    Vp=np.stack([v@(2*w*hf),dU[:,1]],axis=1)
    return P,D,U,dU,Vp,a,adot
def rms(x):return float(np.sqrt(np.mean(np.abs(x)**2)))
def signal(U):return U.real.sum(axis=1)
def features(P,U):
    # The canonical displacement norm is not a physical energy.
    real=w*(2*P[:,0].real**2+P[:,1].real**2)
    whole=w*(2*abs(P[:,0])**2+P[:,1].real**2)
    def stats(y,mask):
        p=y[:,mask]; n=np.sum(p,axis=1); rr=r[mask]
        rad=p@rr/n
        return dict(radio_por_mitades=[float(rad[m].mean()) for m in (tr,va)],
                    radio_en_cortes=rad[::400].tolist(),
                    norma_rms=float(np.sqrt(n.mean())))
    ans={k:{'real':stats(real,m),'total':stats(whole,m)} for k,m in
      {'r12_22':(r>=12)&(r<22),'r0_32':r<32,'r0_40':p40,'r0_60':r<60,'corona':(r>=40)&(r<60)}.items()}
    local=(r>=12)&(r<22)
    for k,m in [('primera',tr),('segunda',va)]:
        ans[k]=dict(frac_forma_local=float(np.sum(signal(U)[m]**2)/np.sum(real[m][:,local])),
                    frac_local_real_r40=float(np.sum(real[m][:,local])/np.sum(real[m][:,p40])),
                    frac_local_total_r40=float(np.sum(whole[m][:,local])/np.sum(whole[m][:,p40])))
    return ans
def fit(x,v):
    obs=np.r_[x[tr],v[tr]]
    def design(w,t):
        c,s=np.cos(w*t),np.sin(w*t)
        return np.r_[np.c_[np.ones(len(t)),c,s],np.c_[np.zeros(len(t)),-w*s,w*c]]
    def solve(w):
        M=design(w,t[tr]); b=np.linalg.lstsq(M,obs,rcond=None)[0]
        return rms(M@b-obs),b
    ww=np.linspace(.01,2,9951); err=np.array([solve(w)[0] for w in ww])
    kmin=list(np.flatnonzero((err[1:-1]<=err[:-2])&(err[1:-1]<=err[2:]))+1)
    opts=[(err[0],ww[0]),(err[-1],ww[-1])]
    for k in kmin:
        o=minimize_scalar(lambda w:solve(w)[0],bounds=(ww[k-1],ww[k+1]),method='bounded',
          options={'xatol':2e-13})
        opts.append((o.fun,o.x))
    opts.sort(); _,om=opts[0]; _,b=solve(om)
    def check(mask):
        target=np.r_[x[mask],v[mask]]; zero=np.r_[np.full(mask.sum(),x[tr].mean()),np.zeros(mask.sum())]
        est=design(om,t[mask])@b; n=mask.sum()
        return dict(error_conjunto=rms(est-target)/rms(target-zero),
                    error_pos=rms(est[:n]-target[:n])/rms(target[:n]-zero[:n]),
                    error_vel=rms(est[n:]-target[n:])/rms(target[n:]),
                    rms_pos=rms(x[mask]),rms_vel=rms(v[mask]),
                    error_prediccion_constante_ratio=1.)
    period=2*np.pi/om
    return dict(omega=float(om),periodo=float(period),amplitud=float(np.hypot(*b[1:])),
      fase_cos_tau240=float(np.arctan2(-b[2],b[1])),desplazamiento=float(b[0]),
      candidatos_entrenamiento=[list(map(float,x)) for x in opts[:6]],ciclos_mitad=float(30/period),
      cuatro_periodos=float(4*period),extra_sobre_60=float(max(0.,4*period-60)),
      entrenamiento=check(tr),validacion=check(va))
def travel(P):
    # Smooth squared canonical displacement of the synchronized point probes; no timing interpolation.
    density=2*abs(P[:,0])**2+P[:,1].real**2
    e=uniform_filter1d(density[:,ix],size=41,axis=0,mode='nearest')
    ans=[]; center=e[:,2]
    for j,i in enumerate(ix):
        z=e[:,j]
        candidates=[]
        for lag in range(-200,201):
            a=abs(lag)
            L,R=(center[:len(t)-a],z[a:]) if lag>=0 else (center[a:],z[:len(t)-a])
            c=np.corrcoef(L,R)[0,1]
            if np.isfinite(c): candidates.append((c,lag))
        c,l=max(candidates)
        ans.append(dict(r=float(r[i]),tau_pico=float(240+t[np.argmax(z)]),
            retardo_correlacion_max=float(l*.05),corr_max=float(c),corr_cero=float(np.corrcoef(center,z)[0,1]),
            rms_canonico_mitades=[float(np.sqrt(density[m,i].mean())) for m in (tr,va)]))
    return ans
A={}; controls={}; P2=root/'checkpoints/Reserva/paso3_20261118'
archive=json.loads((P2/'MANIFIESTO_RETENCION.json').read_text())
with ZipFile(zipr60) as z:
    for case,tag,f,b in [('c','gota_a010',fc,zc),('g','gemelo',fg,zg)]:
        p=raw/(tag+'.npy'); assert sha(p)==meta['ramas'][tag]['sha256']
        X=np.load(p,mmap_mode='r',allow_pickle=False)
        assert X.shape==(1201,2,3,len(r)) and np.isfinite(X).all()
        hist=np.load(BytesIO(z.read({'c':'cargada','g':'gemela'}[case]+'.npy')),allow_pickle=False)
        M=X[:,:,:,-2:]-hist[np.arange(len(t))*100+240000]
        dt_diff=[]
        Y=unpack(X,f,b)
        for ti in [260,280,300]:
            rel=f'datos/dt001/{tag}/tau{ti}.npz'
            assert sha(P2/rel)==archive[rel]['sha256']
            with np.load(P2/rel,allow_pickle=False) as state:
                x=np.stack((state['q'],state['v']))[None,:,:,:len(r)]
            H=unpack(x,f,b)
            j=round((ti-240)/.05)
            dt_diff.append(dict(tau=ti,proy_delta=float(signal(Y[2])[j]-signal(H[2])[0]),
              v_proy_delta=float(signal(Y[3])[j]-signal(H[3])[0])))
        controls[case]=dict(caja_r60_max=np.max(abs(M),axis=(0,3)).tolist(),control_dt_cortes=dt_diff)
        A[case]=Y
C,G=A['c'],A['g']
A['D']=tuple(c-g for c,g in zip(C[:5],G[:5]))
results={}
for tag,arr in A.items():
    P,V,U,dU=arr[:4]
    x,dx=signal(U),signal(dU)
    results[tag]=dict(proyeccion=fit(x,dx),espacio=features(P,U),sondas=travel(P),
        rms_ac_phi_chi=[rms(U[:,k].real-U[:,k].real.mean()) for k in (0,1)],
        rms_proyeccion_phi_imag=rms(U[:,0].imag))
o=dict(cadencia=.05,dt=.0005,forma_sha=hsha,archivo_r60_sha=sha(zipr60),
    controles=controls,resultados=results,razon_cargada_gemela=dict(
      rms_pos_mitades=[rms(signal(C[2])[m])/rms(signal(G[2])[m]) for m in (tr,va)],
      rms_vel_mitades=[rms(signal(C[3])[m])/rms(signal(G[3])[m]) for m in (tr,va)]))
(out/'RESULTADO.json').write_text(json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+'\n')
for tag in ('c','g'):
    P,V,U,dU,Vp,a,da=A[tag]
    # Full diagnostic trace, not the raw state. Physical v is distinct from the coordinate derivative.
    y=np.c_[t+240,a,da,U[:,0].real,U[:,0].imag,U[:,1].real,dU[:,0].real,dU[:,0].imag,dU[:,1].real,
         Vp[:,0].real,Vp[:,0].imag]
    cols=['tau','alfa','alfa_punto','proj_RePhi','proj_ImPhi','proj_chi','d_proj_RePhi','d_proj_ImPhi',
      'd_proj_chi','proj_vel_fisica_RePhi','proj_vel_fisica_ImPhi']
    for i in [*ix,len(r)-2,len(r)-1]:
        y=np.c_[y,P[:,0,i].real,P[:,0,i].imag,P[:,1,i].real,V[:,0,i].real,V[:,0,i].imag,V[:,1,i].real]
        cols.extend(f'{key}_r{r[i]:.4f}' for key in ('a','b','c','da','db','dc'))
    np.savetxt(out/f'traza_{tag}.csv',y,delimiter=',',header=','.join(cols),comments='',fmt='%.17g')
    np.savetxt(out/f'proyeccion_{tag}_cada_1.csv',y[::20,:11],delimiter=',',header=','.join(cols[:11]),comments='',fmt='%.10g')
