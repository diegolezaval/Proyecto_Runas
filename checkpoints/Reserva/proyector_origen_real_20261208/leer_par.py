"""Clean-read entry point. No integrations of M2 or estimator retuning."""
import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np
from scipy.fft import fft,ifft,next_fast_len
from calibracion import factors,face,integ,m0 as center
from lector_proyectado import integrate
from modos import all_modes
M=all_modes();V=np.stack([b['vec'][159:161] for b in M])
DT=.001
BLOCKS=[(600,700),(700,800),(800,900)]
CUTS=[105,125,156,240,300,540,600,700,800,900]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def modal(s,q,p,v,m,splice,post,dq,dv):
    out=[];defects=[]
    for j,b in enumerate(M):
        mu=b['aux'][str(m)]['mu']
        if splice>=0:
            z=integrate(s[:splice+1,j],q[0,j],v[j],mu)
            ve=(z[-1]-z[-2])/DT+.5*DT*(s[splice,j]-mu*z[-1])
            ss=s[splice:,j].copy();ss[0]=post[j]
            x=np.r_[z[:-1],integrate(ss,z[-1]+dq[j],ve+dv[j],mu)]
        else:x=integrate(s[:,j],q[0,j],v[j],mu)
        actual=x.copy()
        if splice>=0:actual[splice]-=dq[j]
        defects.append(float(np.max(abs(actual-q[:,j]))))
        out.append(x)
    return np.column_stack(out)@V,defects

def calcroot(q,m,Le,order):
    # The complex radius must be kept in the comparison. Two radii give only
    # a numerical consistency check, not a directional/physical uncertainty.
    alpha=order/Le
    z=np.exp(-alpha-2j*np.pi*np.arange(Le)/Le)
    a,b,_=factors(z,m)
    g=np.exp(-alpha*np.arange(len(q)));zz=fft(q*g[:,None],n=Le,axis=0,workers=1)
    rr=(zz[:,1]-b*zz[:,0])/(1-a*b)
    p=ifft(np.c_[a*rr,rr],axis=0,workers=1)[:len(q)]/g[:,None]
    return p if m==1 else p.real

def f_native(f):
    ph=f[:,:,0]+1j*f[:,:,1];v=f[:,:,3]+1j*f[:,:,4]
    x=f[:,:,2];y=f[:,:,5];c=4*np.pi*60**2/.025
    return c*np.c_[((v[:,0]+v[:,1]).conj()*(ph[:,1]-ph[:,0])).real+.5*(y[:,0]+y[:,1])*(x[:,1]-x[:,0]),
                   2*(ph[:,0].conj()*ph[:,1]).imag]
def obs(x):return [*x,float(center+x[2]/x[0]) if x[0]>0 else None]
def one(path,legacy):
    rec=json.loads((path/'COMPLETO.json').read_text());t0=rec['inicio'];n=rec['serie_filas']
    for k,v in rec['sha256'].items():assert sha(path/k)==v,k
    tr=np.load(path/'sondas.npy',mmap_mode='r');f=np.load(path/'proyeccion_y_cola.npy',mmap_mode='r')
    assert len(tr)==len(f)==n
    start=np.load(path/'inicio.npz');t=t0+DT*np.arange(n)
    if t0<0:
        jump=np.load(path/'empalme.npz');splice=round(-t0/DT);post=jump['pos'][:6];dq=jump['salto_q'];dv=jump['salto_v']
    else:splice=-1;post=np.zeros(6);dq=np.zeros((3,2));dv=dq.copy()
    result={};lag={}
    probes=np.asarray(tr[:,[6,7]])
    result['velocidad_reconstruida_max']=np.max(abs((probes[2:,:,:3]-probes[:-2,:,:3])/(2*DT)-probes[1:-1,:,3:]),axis=(0,1)).tolist()
    le=next_fast_len(int(2.45*n));pres=[]
    for order in (18,21):
        series=[]
        for i,m in enumerate((1,100)):
            y=f[:,6:12].reshape(n,2,3);s=f[:,:6].reshape(n,2,3)
            if m==1:
                cv=lambda x:x[...,0]+1j*x[...,1]
                c1,ds=modal(cv(s),cv(y),0,cv(start['modal_velocity'].T),m,splice,cv(post.reshape(2,3)),cv(dq.T),cv(dv.T))
                q=probes[:,:,0]+1j*probes[:,:,1]
            else:
                c1,ds=modal(s[...,2],y[...,2],0,start['modal_velocity'][2],m,splice,post.reshape(2,3)[:,2],dq[2],dv[2])
                q=probes[:,:,2]
            result[f'defecto_modal_q_{m}']=ds
            series.append(calcroot(q-c1,m,le,order))
        F=face(*series);pres.append(F)
        result[str(order)]={str(T):obs(integ(F,t,(t0,T))) for T in CUTS if T<900}
        # End sample at τ900 uses backward availability; report exactly which native measure
        # was read (there is no τ900+dt field with which to center the incoming velocity).
        result[str(order)]['900-0.001']=obs(integ(F,t,(t0,899.999)))
        if order==21:
            result['bloques_reservados']={}
            for lo,hi in BLOCKS:
                hi=min(hi,899.999)
                result['bloques_reservados'][f'{lo}_{hi}']={'EQM':integ(F,t,(lo,hi)).tolist(),'L1_EQM':integ(abs(F),t,(lo,hi)).tolist()}
    result['sensibilidad_numerica_ramo']=np.max(np.abs(np.array(list(result['18'].values()),float)-np.array(list(result['21'].values()),float)),axis=0).tolist()
    if legacy:
        # Published R1024 removed the launch row; .npy version and array format are part of the hash.
        import tempfile
        from numpy.lib.format import open_memmap
        with tempfile.TemporaryDirectory(dir=path) as tmp:
            out=Path(tmp)/'data.npy'
            mm=open_memmap(out,mode='w+',dtype='<f8',shape=tr[1:].shape)
            for a in range(0,len(mm),65536):mm[a:a+65536]=tr[a+1:min(len(mm),a+65536)+1]
            mm.flush()
            result['traza_formato_historico_sha256']=sha(out)
            result['traza_historica_identica']=result['traza_formato_historico_sha256']==legacy
    result['correccion_fin']='La lectura direccional termina en 899.999; el par guarda q/v completos hasta 900.'
    result['medicion_flujo_total_900']=np.trapezoid(f_native(probes),dx=DT,axis=0).tolist()
    return result

def main():
    a=argparse.ArgumentParser();a.add_argument('par',type=Path);a.add_argument('--historico',type=Path);p=a.parse_args()
    H={}
    if p.historico:
        for z in json.loads(p.historico.read_text())['recibos_vacio']:H[z['name']]=z['sha256'][z['name']+'.npy']
    res={}
    for box in ('abierto','R1024'):
        r={name:one(p.par/f'{box}_{name}',H.get(name) if box=='R1024' else None) for name in ('original','adelantada')}
        r['contrastes']={T:(np.array(a)-r['original']['21'][T]).tolist() for T,a in r['adelantada']['21'].items()}
        res[box]=r
    ago=res['abierto']['contrastes']['900-0.001'];old=res['R1024']['contrastes']['900-0.001']
    res['margen_antes_de_colas_y_cota_fisica']=(np.array([2e-8,2e-8,2e-5])-abs(np.array(ago)[[0,1,3]])).tolist()
    res['contraste_de_R1024']=(np.array(ago)-old).tolist()
    # No tail pass from finite archive or calibration proxies.
    res['dictamen']='indeterminado hasta acotar el resto físico y su primer momento'
    print(json.dumps(res,indent=2,sort_keys=True,allow_nan=False))
if __name__=='__main__':main()
