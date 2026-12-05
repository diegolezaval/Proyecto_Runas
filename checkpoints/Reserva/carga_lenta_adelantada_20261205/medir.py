"""Vacuum calibration for a prelaunched slow component and frozen later carrier."""
import ctypes as ct,hashlib,json,subprocess,sys,time
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.integrate import cumulative_trapezoid
from numpy.lib.format import open_memmap
import diseno as d
here=Path(__file__).resolve().parent
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pad(y):
    return np.pad(np.array([y.real,y.imag,np.zeros(y.shape,dtype=np.float64)]),((0,0),(1,1)))
def smooth(x):
    z=np.clip(x,0.,1.)
    a=np.exp(-1/np.maximum(z,1e-15));b=np.exp(-1/np.maximum(1-z,1e-15))
    return a/(a+b)
def carrier(ens,g,z):
    A=d.A0*np.exp(z[0]);nu=d.NU0*np.exp(z[1]);C=d.C0+z[2]
    k=np.sqrt(nu**2-g.theta[0]); kr=np.sqrt(d.NU0**2-g.theta[0]); B,Bp=ens.envelope(g.r-C)
    u=A*np.exp(1j*(k*(g.r-60.)-kr*(d.C0-60.)))/g.r
    return pad(u*B),pad(u*(1j*nu*B+k/nu*Bp))
def flux(z,h):
    q=z[:,:,0]+1j*z[:,:,1];v=z[:,:,3]+1j*z[:,:,4]; x=z[:,:,2];w=z[:,:,5]
    c=4*np.pi*60**2/h
    return c*np.c_[((v[:,0]+v[:,1]).conj()*(q[:,1]-q[:,0])).real+.5*(w[:,0]+w[:,1])*(x[:,1]-x[:,0]),
                         2*(q[:,0].conj()*q[:,1]).imag]
def main():
    root,cal,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=False)
    S=root/'checkpoints/Reserva/paso2_20261117';sys.path.insert(0,str(S));import ensayo
    g=ensayo.Grid(.025) if ensayo.RADIUS==576 else None
    if g is None:ensayo.RADIUS=576;g=ensayo.Grid(.025)
    runstart=time.monotonic()
    model=json.loads((S/'MANIFIESTO.json').read_text())
    assert sha(S/'radial.c')==model['archivos']['radial.c']['sha256']
    hist=json.loads((here/'CRIBADO.json').read_text())
    vacuum_j=np.asarray(json.loads(cal.read_text())['jacobiano'])[:,:3]
    pred=np.array(hist['ventanas']['500']);pre=np.r_[pred[:2],(pred[2]-d.TARGET[2]*pred[0])/d.TARGET[0]]
    z=np.linalg.solve(vacuum_j,-pre)
    off=np.array([-300,-200,-140,-90,-50,-21,-1,0,13,37,72,108,155,230,321],dtype=np.int32)
    ix=np.ascontiguousarray(2400+off+1,dtype=np.int32);f=[int(np.where(off==i)[0][0]) for i in (-1,0)]
    keep=[-384,-1,0,90,105,120,125,140,156,180,240,260,280,300]
    info=dict(h=.025,dt=.001,R=576,pre=d.PRE,focus=d.FOCUS,corte=d.CUT,phase=d.PHASE,offsets=off.tolist(),
        radios=g.r[ix-1].tolist(),theta=g.theta.tolist(),model_sha=sha(S/'radial.c'),jacobian_sha=sha(cal),calibration=[])
    tf=(d.PRE+np.arange(-d.PRE*1000+1)*.001)
    y=d.sample(g.r,d.PRE)*smooth((g.r-60.)/5.)*smooth((540.-g.r)/20.)
    q0,v0=map(pad,y)
    with TemporaryDirectory() as td:
        so=Path(td)/'m.so'
        subprocess.run(['cc','-O3','-march=native','-ffp-contract=off','-I',str(S),'-shared','-fPIC',
                        str(here/'nativo.c'),'-lm','-o',str(so)],check=True)
        lib=ct.CDLL(str(so));A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
        IV=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        lib.nativo.argtypes=[ct.c_int]*3+[IV,ct.c_double]+[A]*6;lib.nativo.restype=None
        def st(q,v,s):
            lib.nativo(g.n,len(s),len(ix),ix,.001,g.lo,g.hi,g.theta,q,v,s)
        pretrace=open_memmap(out/'pre.npy',mode='w+',dtype='<f8',shape=(len(tf),len(ix),6));q,v=q0.copy(),v0.copy()
        pretrace[0]=np.c_[q[:,ix].T,v[:,ix].T]
        for j in range(-d.PRE):st(q,v,pretrace[1000*j+1:1000*(j+1)+1])
        pretrace.flush()
        np.savez(out/'antes_portadora.npz',q=q,v=v)
        preE=cumulative_trapezoid(flux(pretrace[:,f,:],.025)*np.array([1.,1.]),dx=.001,axis=0,initial=0.)
        preM=float(np.trapezoid(tf*flux(pretrace[:,f,:],.025)[:,0],dx=.001))
        offset=np.r_[preE[-1],preM]; cpre=q.copy(),v.copy()
        info['lenta_prelaunch_y_entrada_hasta_0']=dict(inicial=g.measure(q0,v0,np.ones(g.n))[:6],entrada=offset.tolist(),
            antes_portadora=g.measure(q,v,np.ones(g.n))[:6],huella=sha(out/'pre.npy'))
        print('Prelanzamiento completo',offset,time.monotonic()-runstart,flush=True)
        # Up to three calibration measurements, each with the same pregenerated slow state; no
        # restarting the long prelaunch. Stop when the initial direct-window budget is within
        # half the declared limits after adding the tiny linear tail estimate.
        residuo=np.array(hist['ventanas']['500'])-hist['ventanas'][str(d.CUT)]
        T=np.arange(300001)*.001
        final=None
        for j in range(3):
            st0=time.monotonic()
            x,y=carrier(ensayo,g,z);q,v=cpre[0]+x,cpre[1]+y
            A1=np.array(g.measure(q,v,np.ones(g.n))[:6])
            base=np.array(g.measure(*cpre,np.ones(g.n))[:6])
            fname=out/f'pos{j}.npy'
            vtrace=open_memmap(fname,mode='w+',dtype='<f8',shape=(300001,len(ix),6))
            vtrace[0]=np.c_[q[:,ix].T,v[:,ix].T]; stock={}
            for tau in range(126):
                if tau:st(q,v,vtrace[(tau-1)*1000+1:tau*1000+1])
                if tau in keep:stock[str(tau)]=g.measure(q,v,np.ones(g.n))[:6]
            m=flux(vtrace[:125001,f,:],.025)
            budget=np.trapezoid(np.c_[m,T[:125001]*m[:,0]],dx=.001,axis=0)+offset
            corr=budget+residuo
            actual=np.r_[corr[:2],corr[2]/corr[0]]
            delta=actual-d.TARGET
            rec=dict(iteracion=j,z=z.tolist(),parametros=[d.A0*np.exp(z[0]),d.NU0*np.exp(z[1]),d.C0+z[2]],
                delta_inventario_insercion=(A1-base).tolist(),presupuesto_firmado_125=budget.tolist(),
                agregado_cola_lineal_momento=residuo.tolist(),presupuesto_preliminar=actual.tolist(),error_preliminar=delta.tolist(),
                segundos=time.monotonic()-st0)
            info['calibration'].append(rec)
            print('Calibración',j,rec['parametros'],'error',delta,flush=True)
            (out/'ADQUISICION.json').write_text(json.dumps(info,indent=2,sort_keys=True)+'\n')
            if np.all(abs(delta)<=np.array([1e-8,1e-8,1e-5])) or j==2:
                for tau in range(126,301):
                    st(q,v,vtrace[(tau-1)*1000+1:tau*1000+1])
                    if tau in keep:stock[str(tau)]=g.measure(q,v,np.ones(g.n))[:6]
                vtrace.flush()
                final=dict(archivo=fname.name,huella=sha(fname),inventario=stock,preliminar_igual=bool(np.all(abs(delta)<=np.array([1e-8,1e-8,1e-5]))))
                np.savez(out/'final_vacio.npz',q=q,v=v)
                break
            del vtrace
            z-=np.linalg.solve(vacuum_j,delta)
        info['final']=final;info['segundos_total']=time.monotonic()-runstart
        (out/'ADQUISICION.json').write_text(json.dumps(info,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
