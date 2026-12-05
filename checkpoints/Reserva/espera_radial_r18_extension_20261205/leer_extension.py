"""Validación temporal y espacial fija de la extensión. No evoluciona."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.optimize import minimize_scalar
from base import sha,BR,unpack,FORMA_SHA
old,new,form,legacy,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
assert sha(form)==FORMA_SHA and sha(legacy)=='f1b6b74c91663dbbe5eb0e51b884992dea3c6dd4e8fb93d76cd30f486c193a17'
meta=(json.loads((old/'ADQUISICION.json').read_text()),json.loads((new/'ADQUISICION.json').read_text()))
prev=json.loads(legacy.read_text())
r,w,hf,hz,fc,zc,fg,zg=np.load(form,allow_pickle=False)
t=np.arange(5141)*.05; split=2570
Train=np.arange(len(t))<split; Valid=~Train; old_train=t<30
local=(r>=12)&(r<22)
sensors=np.searchsorted(r,[14,16,18,20,22,26,32,40,59.98,60.])
weights=np.r_[2*w[local],w[local]]
keys='c g D'.split()
d={k:dict(x=[],v=[],p=[],d=[],u=[],du=[],norm=[],cent=[],probes=[],alpha=[]) for k in keys}
X={}
for code,name,tag in BR:
    p,q=old/(tag+'.npy'),new/(name+'.npy')
    assert sha(p)==meta[0]['ramas'][tag]['sha256'] and sha(q)==meta[1]['ramas'][name]['sha256_traza']
    X[code]=[np.load(f,mmap_mode='r',allow_pickle=False) for f in [p,q]]
for a0,b0,block in [(0,1200,0),(1200,len(t),1)]:
    for a in range(a0,b0,128):
        b=min(a+128,b0)
        ee=[]
        for j,(k,_,_) in enumerate(BR):
            eq=[(fc,zc),(fg,zg)][j]
            ee.append(unpack(X[k][block][a-a0:b-a0],r,w,hf,hz,*eq))
        P,V,U,DU,*_=zip(*ee)
        ee.append(tuple(x[0]-x[1] for x in [P,V,U,DU])+(None,None))
        for k,(p,v,u,du,phase,dp) in zip(keys,ee):
            store=d[k]
            store['x'].append(u.real.sum(axis=1)); store['v'].append(du.real.sum(axis=1))
            store['u'].append(u); store['du'].append(du)
            store['p'].append(np.c_[p[:,0,local].real,p[:,1,local].real])
            store['d'].append(np.c_[v[:,0,local].real,v[:,1,local].real])
            rho=(2*abs(p[:,0])**2+p[:,1].real**2)*w
            m=r<60
            store['norm'].append(rho[:,m].sum(axis=1))
            store['cent'].append((rho[:,m]@r[m])/rho[:,m].sum(axis=1))
            store['probes'].append(np.concatenate([p[:,:,sensors],v[:,:,sensors]],axis=1))
            if phase is not None: store['alpha'].append(np.c_[phase,dp])
for z in d.values():
    for k,l in z.items():
        if l:z[k]=np.concatenate(l,axis=0)
def design(om,s):
    c,sn=np.cos(om*s),np.sin(om*s); nul=np.zeros_like(s)
    return np.r_[np.c_[np.ones_like(s),c,sn],np.c_[nul,-om*sn,om*c]]
def rms(x):return float(np.sqrt(np.mean(abs(x)**2)))
def obs(z,m):return np.r_[z['x'][m],z['v'][m]]
def readfit(z,om,b,mean,m):
    val=obs(z,m); n=m.sum()
    const=np.r_[np.full(n,mean),np.zeros(n)]
    dif=design(om,t[m])@b-val
    return dict(error_conjunto=rms(dif)/rms(val-const),pos=rms(dif[:n])/rms(val[:n]-const[:n]),
      vel=rms(dif[n:])/rms(val[n:]),rms_pos=rms(val[:n]),rms_vel=rms(val[n:]))
def radiation(z):
    probes=z['probes']
    env=uniform_filter1d(2*abs(probes[:,0])**2+probes[:,1].real**2,size=41,axis=0,mode='nearest')
    sols=[]
    for start in (Train,Valid):
        y=env[start]; time=t[start]+240
        by=[]
        for i in range(len(sensors)):
            records=[]
            for lag in range(-200,201):
                n=abs(lag)
                a,b=(y[:len(y)-n,2],y[n:,i]) if lag>=0 else (y[n:,2],y[:len(y)-n,i])
                cc=np.corrcoef(a,b)[0,1]
                if np.isfinite(cc):records.append((float(cc),lag*.05))
            c,lag=max(records)
            by.append(dict(r=float(r[sensors[i]]),pico=float(time[np.argmax(y[:,i])]),retardo=lag,corr=c))
        sols.append(by)
    return sols
def one(z,key):
    tt=t[Train]; yy=obs(z,Train)
    def cost(om):
        M=design(om,tt); b=np.linalg.lstsq(M,yy,rcond=None)[0]
        return rms(M@b-yy),b
    omgrid=np.linspace(.01,2,9951); errors=np.array([cost(o)[0] for o in omgrid])
    mins=np.flatnonzero((errors[1:-1]<=errors[:-2])&(errors[1:-1]<=errors[2:]))+1
    opts=[(errors[0],omgrid[0]),(errors[-1],omgrid[-1])]
    for i in mins:
        opt=minimize_scalar(lambda om:cost(om)[0],bounds=(omgrid[i-1],omgrid[i+1]),method='bounded',
          options={'xatol':2e-13})
        opts.append((opt.fun,opt.x))
    opts.sort(); _,om=opts[0]; _,b=cost(om)
    mean=float(z['x'][Train].mean())
    # Diagnostic: extract quadratures independently at fixed frequency but never use them to predict validation.
    H=[]
    for m in [Train,Valid]:
        B=np.linalg.lstsq(design(om,t[m]),np.r_[z['p'][m],z['d'][m]],rcond=None)[0]
        H.append(B[1]-1j*B[2])
    hm=[h*np.sqrt(weights) for h in H]
    ip=np.vdot(hm[0],hm[1]); coh=abs(ip)/(np.linalg.norm(hm[0])*np.linalg.norm(hm[1])); ph=float(np.angle(ip))
    nus=[float(np.linalg.norm(h)) for h in hm]
    ce=[float((abs(h)**2)@np.tile(r[local],2)/(abs(h)**2).sum()) for h in hm]
    legacyfit=prev['resultados'][key]['proyeccion']
    lo=legacyfit['omega']; la=legacyfit['amplitud']; lp=legacyfit['fase_cos_tau240']
    lb=np.array([legacyfit['desplazamiento'],la*np.cos(lp),-la*np.sin(lp)])
    lm=float(z['x'][old_train].mean())
    lv0=readfit(z,lo,lb,lm,(t>=30)&(t<=60))
    assert abs(lv0['error_conjunto']-legacyfit['validacion']['error_conjunto'])<2e-7
    check=readfit(z,om,b,mean,Valid)
    cyc=128.5*om/(2*np.pi)
    return dict(fit=dict(omega=float(om),periodo=float(2*np.pi/om),fase_tau240=float(np.arctan2(-b[2],b[1])),
      amplitud=float(np.hypot(*b[1:])),offset=float(b[0]),ciclos_mitad=float(cyc),
      candidatos_entrenamiento=[list(map(float,row)) for row in opts[:6]],entrenamiento=readfit(z,om,b,mean,Train),validacion=check),
      forma=dict(solapamiento=float(coh),delta_fase=float(ph),normas_cuadratura=nus,centros_fijos_al_omega=ce),
      centro_residuo_r60=[float(z['cent'][m].mean()) for m in [Train,Valid]],
      centro_r60_en_cortes=z['cent'][[0,1200,2570,5140]].tolist(),sondas=radiation(z),
      original=dict(omega=lo,amplitud=la,fase_tau240=lp,offset=float(lb[0]),reproduce_validacion_270_300=lv0,
                    validacion_extendida=readfit(z,lo,lb,lm,Valid)),
      criterios=dict(ciclos=bool(cyc>=2.),validacion=bool(check['error_conjunto']<=.25),
                     forma=bool(coh>=.9),fase_radial=bool(abs(ph)<=np.pi/6)))
D={k:one(z,k) for k,z in d.items()}
out.mkdir(exist_ok=False,parents=True)
result=dict(corte=368.5,filas_total=len(t),filas_entrenamiento=split,filas_validacion=len(t)-split,
  forma_sha=FORMA_SHA,cadencia=.05,adquisicion_sha=sha(new/'ADQUISICION.json'),
  resultados=D,criterio_principal_cumplido=all(D['D']['criterios'].values()))
(out/'RESULTADO.json').write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
cols='tau,proy_RePhi,proy_ImPhi,proy_chi,der_RePhi,der_ImPhi,der_chi,alfa,alfa_punto'
for k in ['c','g']:
    z=d[k]; U=z['u']; v=z['du']
    M=np.c_[t+240,U[:,0].real,U[:,0].imag,U[:,1].real,v[:,0].real,v[:,0].imag,v[:,1].real,z['alpha']]
    np.savetxt(out/f'proyeccion_{k}_cada_1.csv',M[::20],delimiter=',',comments='',header=cols,fmt='%.10g')
    for j,i in enumerate(sensors):
        y=z['probes'][:,:,j]
        line=np.c_[t+240,y[:,0].real,y[:,0].imag,y[:,1].real,y[:,2].real,y[:,2].imag,y[:,3].real]
        np.savetxt(out/f'sonda_{k}_r{r[i]:.4f}.csv',line,delimiter=',',comments='',
          header='tau,RePhi,ImPhi,chi,dRePhi,dImPhi,dchi',fmt='%.17g')
