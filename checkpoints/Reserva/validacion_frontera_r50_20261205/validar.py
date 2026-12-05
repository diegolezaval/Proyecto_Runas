"""Etapa previa, sin evolución M2: referencia espectral discreta y archivo R576."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.fft import fft,fftfreq
from scipy.integrate import cumulative_simpson,simpson
base,out=map(Path,sys.argv[1:])
h=.025;dt=.001;N=65536; kk=2*np.pi*fftfreq(N,d=h);dk=kk[1]
w2=1+(2*np.sin(kk*h/2)/h)**2
theta=2*np.arcsin(dt*np.sqrt(w2)/2)
sigma=np.sqrt(w2*(1-dt*dt*w2/4))
rr=.5*h*(2*np.arange(N)+1)
TOL_E=2e-8
prior=base/'lectura/RESULTADO.json'; rec=base/'RECIBO.json'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert json.loads(rec.read_text())['reproducido']['RESULTADO.json']==sha(prior)
a=json.loads(prior.read_text())
def packet(mod):
    amp,nu,c=(.0099976581551,3.19748124607,119.994582657) if mod else (.010,3.2,120.)
    s=rr-c;mask=abs(s)<24.;angle=np.pi*s/48
    B=np.where(mask,np.cos(angle)**4,0.);Bp=np.where(mask,-np.pi/12*np.sin(angle)*np.cos(angle)**3,0.)
    if mod:
        f=.05*np.cos(2*np.pi*(rr-120.)/2.4+2.85739)
        df=-.05*(2*np.pi/2.4)*np.sin(2*np.pi*(rr-120.)/2.4+2.85739)
        Bp=Bp*(1+f)+B*df; B=B*(1+f)
    k=np.sqrt(nu*nu-1.); carrier=amp*np.exp(1j*k*s)
    return carrier*B,carrier*(1j*nu*B+k/nu*Bp)
def freq_motion(q,v,step=.05,end=800,band=18.):
    idx=abs(kk)<=band; k=kk[idx]; mode=theta[idx]/dt; sig=sigma[idx]
    Q=fft(q)[idx]/N; V=fft(v)[idx]/N
    positions=np.array([2399,2400])*h
    d=np.exp(1j*k[:,None]*positions)/rr[[2399,2400]]
    W=np.c_[Q[:,None]*d,V[:,None]*d,V[:,None]*d/sig[:,None],-sig[:,None]*Q[:,None]*d]
    ts=np.arange(round(end/step)+1)*step
    z=np.empty((len(ts),4),complex)
    for i in range(0,len(ts),160):
        p=ts[i:i+160,None]*mode[None,:]
        aa=np.cos(p)@W[:,:4];bb=np.sin(p)@W[:,4:]
        z[i:i+len(aa)]=aa+bb
    l,r,vl,vr=z.T; c=4*np.pi*60**2/h
    E=c*((vl+vr).conj()*(r-l)).real; Q=2*c*(l.conj()*r).imag
    cumul=cumulative_simpson(np.c_[E,Q,ts*E],dx=step,axis=0,initial=0.)
    lr=rr[[2399,2400]]
    ul,ur=lr[0]*l,lr[1]*r
    uvl,uvr=lr[0]*vl,lr[1]*vr
    Ef=(4*np.pi/h)*((uvl+uvr).conj()*(ur-ul)).real
    Qf=(8*np.pi/h)*(ul.conj()*ur).imag
    flat=cumulative_simpson(np.c_[Ef,Qf,ts*Ef],dx=step,axis=0,initial=0.)
    sel=[90,105,120,240,300,600,800,1000,1200]
    return tuple({str(s):w[round(s/step)].tolist() for s in sel if s<=end} for w in (cumul,flat))
def spectral(q,v):
    z=fft(q)*h; dz=fft(v)*h
    k=np.arange(N//2)*dk
    s=sigma[:len(k)]
    mirror=(-np.arange(len(k)))%N
    pos=(z[:len(k)]+dz[:len(k)]/(1j*s))*.5
    neg=(z[mirror]-dz[mirror]/(1j*s))*.5
    en=4*s*s*(abs(pos)**2+abs(neg)**2); Q=4*s*(abs(pos)**2-abs(neg)**2)
    return k,en,Q
def reflection(k,anchor,m=1.):
    """Outgoing radial FV mode, inward at anchor; match a plane lead at 50."""
    enum=int(round(anchor/h)); W=(2*np.sin(k*h/2)/h)**2; z=np.exp(-1j*k*h)
    def r(j):return (j+.5)*h
    g0,g1=r(enum-1),r(enum)
    last=np.exp(1j*k*(g0-50.))/g0; right=np.exp(1j*k*(g1-50.))/g1
    for j in range(enum-1,1999,-1):
        rad=r(j); cc0=(rad-.5*h)**2/h; cc1=(rad+.5*h)**2/h
        vol=h*(rad*rad+h*h/12.)
        prev=((cc0+cc1-W*vol)*last-cc1*right)/cc0
        right,last=last,prev
    # last q at 49.9875, right q at 50.0125. Transparent branch acts on u=rq.
    left=last*r(1999);right=right*r(2000)
    return -(left-z*right)/(left.conj()-z*right.conj())
def reflected(k,en,anchor):
    cutoff=(k>0)&(k<=24.)
    R=abs(reflection(k[cutoff],anchor))
    assert max(R)<=1.0001
    # Below first bin and beyond k=24 cannot assume the sampled R; charge
    # their linear surrogate energy to perfect reflection conservatively.
    inc0=.5*(en[0]+en[1])*dk
    ench=np.trapezoid(en[k>24],dx=dk)
    finite=np.trapezoid(en[cutoff]*R*R,dx=dk)
    mix=np.trapezoid(en[cutoff]*(2*R+R*R),dx=dk)
    slow=(k[cutoff]>=.2)&(k[cutoff]<=.65)
    return dict(ancla=anchor,reflejada_resuelta=finite,fuera_banda=ench,
        primera_banda_proxy=inc0,reflejada_proxy=finite+ench+inc0,
        interferencia_espectral_proxy=mix+3*(ench+inc0),
        max_amplitud_banda_lenta=float(R[slow].max()),
        max_amplitud_portadora=float(R[(k[cutoff]>=2.8)&(k[cutoff]<=3.3)].max()))
def calc(name,mod):
    z,w=packet(mod);k,en,charge=spectral(z,w)
    total=np.array([simpson(en,x=k),simpson(charge,x=k)])
    allT,flat=freq_motion(z,w,.05,1200,18.)
    short,_=freq_motion(z,w,.025,120,24.)
    orig=a['ramas'][name]['neto']
    lab=a['primario'];d=a['ramas'][name]['diagnosticos'][lab]
    cmp={}
    for s in ['90','105','120']:
        q=np.array(allT[s]); v=np.array(orig[s])
        cmp[s]=dict(archivo=v.tolist(),lineal=q.tolist(),diferencia=(q-v).tolist(),
                    diferencia_centroide=float(q[2]/q[0]-v[2]/v[0]),
                    cuadratura=(np.array(short[s])-q).tolist())
    cut=k<=.105
    tail=total-np.array(flat['800'])[:2]
    change=np.array(allT['1200'])-allT['800']
    # Physical overlap observable is flux bilinear term, not a causal
    # bound on nonlinear scattering with versus without the central return.
    inter={s:d['cruce'][s] for s in ('105','140','156','180','200','240','300','600','800')}
    return dict(prefijo=cmp,libre_cortes=allT,libre_plano_cortes=flat,lineal_total=total.tolist(),
        cola_lineal_plana_restante_800=tail.tolist(),cambio_flujo_radial_800_1200=change.tolist(),
        energia_lineal_k_le_0105=float(simpson(en[cut],x=k[cut])),
        reflexion_espectral=[reflected(k,en,R) for R in (70.,90.,110.)],
        interferencia_observada=inter,
        flujo_no_asignado_L1=d['l1_no_reconstruido'],
        incertidumbre_causal_interaccion_retorno=None)
data=dict(h=h,dt=dt,frontera=50.,paso_muestras_analitico=.05,sha_entrada_previa=sha(prior),
    ramas={n:calc(n,b) for n,b in (('original',False),('recalibrado',True))})
data['diferencia_lineal_total']=(np.array(data['ramas']['recalibrado']['lineal_total'])-data['ramas']['original']['lineal_total']).tolist()
data['umbral_E_desacuerdo_esperado']=2.37e-7
data['decision']='detenido antes del par: no hay cota causal del efecto de retirar el retorno ni de la cola M2 posterior a 800'
out.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
