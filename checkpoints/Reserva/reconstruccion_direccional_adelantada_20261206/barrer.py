import ctypes as ct, hashlib, json, subprocess, sys, time
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
src=root/'origen/checkpoints/Reserva/paso2_20261117'
ant=root/'origen/checkpoints/Reserva/carga_lenta_adelantada_20261205'
sys.path[:0]=[str(src),str(ant)]
import ensayo, medir, diseno
from scipy.integrate import trapezoid
ensayo.RADIUS=576
h=.025;dt=.001;g=ensayo.Grid(h);n=g.n; l=11200; m=l+27200
scale=np.sqrt(g.w/h)
D=np.full(m,2/h**2);C=np.full(m,1/h**2)
i=np.arange(1280,n)
D[l+i]=g.lo[i]+g.hi[i]
j=i[:-1]
C[l+j]=.5*(g.hi[j]*scale[j]/scale[j+1]+g.lo[j+1]*scale[j+1]/scale[j])
def compile_lib():
    so=root/'duhamel.so'
    subprocess.run(['cc','-O3','-march=native','-ffp-contract=off','-shared','-fPIC','-I',str(src),str(root/'fuente.c'),'-o',str(so)],check=True)
    fn=ct.CDLL(str(so)).run
    A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    fn.argtypes=[ct.c_int]*4+[ct.c_double]+[A]*12
    fn.restype=ct.c_int
    return fn
def fp(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def integra(q):
    c=4*np.pi*60**2/h
    return c*np.stack((np.sum((q[...,6:12:2]+q[...,7:12:2])*(q[...,1:6:2]-q[...,:6:2])*[1,1,.5],axis=-1),2*(q[...,0]*q[...,3]-q[...,2]*q[...,1])),axis=-1)
def diagnostic(t,z):
    F=integra(z); A=F[:,0]; full=F[:,1]
    qerr=z[:,0]-z[:,1]
    O=integra(z[:,0,None]-z[:,2:]); I=F[:,2:]
    X=A[:,None,:]-O-I
    def summ(f,a,b):
        t0=t[a:b+1]
        z=f[a:b+1];tt=t0.reshape((-1,)+(1,)*(z.ndim-2))
        zz=np.concatenate([z,(tt*z[...,0])[...,None]],axis=-1)
        return dict(firmado=trapezoid(zz,dx=dt,axis=0).tolist(),L1=trapezoid(abs(zz),dx=dt,axis=0).tolist())
    out={}
    for u,v in [(int(t[0]),105),(int(t[0]),156),(int(t[0]),240),(125,156),(125,240),(156,240)]:
        if u<t[0] or v>t[-1]+1e-7:continue
        a,b=[round((x-t[0])/dt) for x in (u,v)]
        out[f'{u}_{v}']=dict(entrada=summ(I,a,b),salida=summ(O,a,b),cruce=summ(X,a,b),fisico=summ(A,a,b),
            contraste_cortes=summ(I-I[:,1:2],a,b),reconstruccion=summ(full-A,a,b),
            max_campos_velocidades_error=np.max(abs(qerr[a:b+1]),axis=0).tolist())
    return out
def manufactured():
    out={}
    H=h;D0=720.; NN=round(D0/H);x=np.arange(NN)*H-D0/2
    K=2*np.pi*np.fft.fftfreq(NN,H)
    for label,ka in [('lenta',.41909),('portadora',3.04006),('chi',30.)]:
        m2=g.theta[1 if label=='chi' else 0]
        w=2/dt*np.arcsin(.5*dt*np.sqrt(m2+(2/H*np.sin(K*H/2))**2))
        for sign in [-1,1]:
            spec=np.exp(-.5*((K-sign*ka)/(.035 if label=='lenta' else .12))**2+1j*K*sign*35)
            # exp(iΩt+ikx): positive k moves inward. Starts x=sign*35.
            spec=spec*np.exp(-1j*K*sign*35)
            T=np.arange(0,180,.2); j=np.arange(-1,1); P=np.exp(1j*K[:,None]*(j+.5)*H)
            # Native centered velocity and exact discrete frequency per mode.
            use=np.flatnonzero(abs(spec)>1e-14);k=K[use];ww=w[use]
            Q=np.exp(1j*T[:,None]*ww)@(P[use]*spec[use,None]/NN)
            V=np.exp(1j*T[:,None]*ww)@(P[use]*spec[use,None]*(1j*np.sin(ww[:,None]*dt)/dt)/NN)
            f=((V[:,0]+V[:,1]).conj()*(Q[:,1]-Q[:,0])).real
            signed=np.trapezoid(f,x=T);total=np.trapezoid(abs(f),x=T)
            assert sign*signed/total>.99999,(label,sign,signed,total)
            out[f'{label}_{sign}']=dict(porcion_sentido_registrado=sign*signed/total)
    return out
def main(out):
    out.mkdir(exist_ok=False); report=dict(h=h,dt=dt,R=576,cortes_fuente=[58,60,62],prolongacion=[-280,680])
    report['controles_direccion_dispersion_Verlet']=manufactured()
    (out/'CONTROLES.json').write_text(json.dumps(report,indent=2)+'\n')
    f=compile_lib()
    for name,t0 in [('original',0),('adelantada',-384)]:
        tic=time.monotonic()
        if name=='original':
            B,Bp=ensayo.envelope(g.r-120);k=np.sqrt(3.2**2-1);u=.010*np.exp(1j*k*(g.r-120))/g.r
            q,v=map(medir.pad,(u*B,u*(1j*3.2*B+k/3.2*Bp)))
        else:
            q,v=map(medir.pad,diseno.sample(g.r,-384)*medir.smooth((g.r-60)/5)*medir.smooth((540-g.r)/20))
        p=np.zeros((4,3,m));w=np.zeros_like(p)
        def add(u,b):
            for k,start in enumerate([0,2320,2400,2480]):u[k,:,l+start:l+n]+=b[:,start+1:-1]*scale[start:]
        add(p,q);add(w,v)
        snapshots={}
        def snap(q,v):
            y=np.r_[q[:,2400:2402].ravel(),v[:,2400:2402].ravel()]
            a=np.concatenate((p[:,:,l+2399:l+2401]/scale[2399:2401],w[:,:,l+2399:l+2401]/scale[2399:2401]),axis=1).reshape(4,12)
            return np.vstack([y,a])
        trace=np.lib.format.open_memmap(out/(name+'.npy'),mode='w+',dtype='<f8',shape=((240-t0)*1000+1,5,12))
        trace[0]=snap(q,v); stats=np.zeros((240-t0,12))
        for k,s in enumerate(range(t0,240)):
            if name=='adelantada' and s==0:
                z=np.array([-.00012151656454642134,9.68321755476696e-05,.002557765422762784])
                x,y=medir.carrier(ensayo,g,z);q+=x;v+=y;add(p,x);add(w,y)
                assert np.array_equal(trace[k*1000],snap(q,v))
            if s in (0,105,125,156):snapshots[s]=g.measure(q,v,np.ones(n))[:6]
            assert f(n,m,l,1000,dt,g.lo,g.hi,g.theta,D,C,scale,q,v,p,w,trace[k*1000+1:(k+1)*1000+1],stats[k])==0
            if (s+1)%30==0:print(name,s+1,round(time.monotonic()-tic,1),flush=True)
        trace.flush(); snapshots[240]=g.measure(q,v,np.ones(n))[:6]
        np.savetxt(out/(name+'_fuentes.csv'),np.c_[np.arange(t0+1,241),stats],delimiter=',',fmt='%.16g',
            header='tau,NL_abs_Re,NL_abs_Im,NL_abs_chi,banda_Re,banda_Im,banda_chi,ext_Re,ext_Im,ext_chi,def_Re,def_Im,def_chi')
        t=t0+dt*np.arange(len(trace))
        report[name]=dict(t0=t0,ventanas=diagnostic(t,trace),estados=snapshots,sha=fp(out/(name+'.npy')))
        (out/'RESULTADO.json').write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')
        print(name,'segundos',round(time.monotonic()-tic,2),flush=True)
if __name__=='__main__':
    main(Path(sys.argv[1]))
