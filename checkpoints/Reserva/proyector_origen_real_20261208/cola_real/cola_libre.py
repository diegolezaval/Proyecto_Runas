import ctypes as ct, json, hashlib, sys,subprocess
from pathlib import Path
import numpy as np
from scipy.linalg import eigh_tridiagonal
from par import weights,H,DT,SZ
from modos import all_modes
from calibracion import factors
ROOT=Path(sys.argv[1]).resolve();OUT=Path(sys.argv[2]); C=Path(sys.argv[3])
NSTEP=400000
M=all_modes(); PF=np.stack([x['vec'][159:161] for x in M])
V=2400
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def setup():
    so=OUT/'libre.so'
    subprocess.run(['cc','-O3','-march=native','-ffp-contract=off','-shared','-fPIC',str(C),'-o',str(so)],check=True)
    lib=ct.CDLL(str(so)); A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');I=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    lib.avanzar.argtypes=[ct.c_int]*4+[I,ct.c_double]+[A]*14+[ct.c_int]*2
    lib.avanzar.restype=ct.c_int
    lib.toma.argtypes=[ct.c_int]*3+[I]+[A]*11+[ct.c_int]
    return lib
def spec(q,v,wi):
    l,r,w,wg,p0,p1,c0,c1=wi; nn=q.shape[1]-1
    out={'masa_borde_regular_q':(q[:,1:]@w[:nn]).tolist(),'masa_borde_regular_v':(v[:,1:]@w[:nn]).tolist(),
         'masa_borde_Green_q':(q[:,1:]@wg[:nn]).tolist(),'masa_borde_Green_v':(v[:,1:]@wg[:nn]).tolist(),'alto':{},'cajas':{}}
    # Pair against normalized l2 coordinates. Include filter halo to avoid creating a reflected edge.
    n=nn+36; root=np.sqrt(w[:n]); diag=l[:n]+r[:n]
    off=-np.sqrt(r[:n-1]*l[1:n]); norm=6400.
    def apply(x):
        y=x*diag; y[:,:-1]+=off*x[:,1:];y[:,1:]+=off*x[:,:-1];return y/norm
    x=np.zeros((6,n));x[:3,:nn]=q[:,1:]*root[:nn];x[3:,:nn]=v[:,1:]*root[:nn]
    B=float(max(diag+np.r_[0,abs(off)]+np.r_[abs(off),0])/norm)
    errs=np.zeros(6)
    for k in range(1,33):
        # Rough roundoff allowance for a 3-entry row, plus coefficient/sqrt formation.
        errs=B*errs+16*np.finfo(float).eps*B*np.linalg.norm(x,axis=1)
        x=apply(x)
        if k in (8,16,32):out['alto'][str(k)]={'norma':np.linalg.norm(x,axis=1).tolist(),'allow_float_conservador':errs.tolist()}
    for R in (160,320):
        L=round(R/H)
        ls, U=eigh_tridiagonal(diag[:L],off[:L-1],select='i',select_range=(L-5,L-1),lapack_driver='stebz')
        results=[]
        for la,z in zip(ls,U.T):
            if la<=6400:continue
            # Decomposition in the finite radial diagnostic box only.
            raw=z/root[:L]
            face=raw[V-1:V+1]
            aux=np.array([p0[:L]@raw,p1[:L]@raw])
            residual=face-aux@PF
            amp=np.c_[q[:,1:L+1]@ (z*root[:L]),v[:,1:L+1]@ (z*root[:L])]
            row=dict(lambda_=float(la),residuo_prolongacion=float(abs(off[L-1]*z[-1])),
                    pesos_cara=face.tolist(),proy_aux=aux.tolist(),q_v=amp.tolist(),lectura=[])
            for mass in (1,100):
                th=2*np.arcsin(DT/2*np.sqrt(mass**2+la))
                # Retarded limit from two radii, nonzero offsets only as conditioning check.
                vals=[]
                for a in (1e-9,1e-10):
                    k1,k2,_=factors(np.array([np.exp(-a-1j*th)]),mass)
                    outamp=(residual[1]-k2[0]*residual[0])/(1-k1[0]*k2[0])
                    vals.append([float(abs(k1[0]*outamp)),float(abs(outamp))])
                row['lectura'].append(vals)
            results.append(row)
        out['cajas'][str(R)]=results
    return out
def run(lib,name):
    p=ROOT/f'abierto_{name}'; rec=json.loads((p/'COMPLETO.json').read_text())
    r=p/'tau600.npz';assert sha(r)==rec['sha256'][r.name]
    a=np.load(r);assert int(a['tau'])==600;top=int(a['top'])
    n=top+NSTEP+8; q=np.zeros((3,n+2));v=q.copy();ac=q.copy()
    init=np.asarray(a['q']); vel=np.asarray(a['v'])
    q[:,:top+1]=init;v[:,:top+1]=vel
    params=np.array([1.,10000.,0.,0.,0.])
    l,r,*wi=weights(n,True); probes=np.array([2400,2401],np.int32)
    spectral=spec(init,vel,(l,r,*wi))
    (OUT/f'{name}_bordes.json').write_text(json.dumps(spectral,indent=2,sort_keys=True)+'\n')
    t=np.empty((NSTEP+1,2,6));y=np.empty((NSTEP+1,SZ))
    lib.toma(n,top,2,probes,params,q,v,*wi,t[0],y[0],1)
    for k in range(0,NSTEP,1000):
        top=lib.avanzar(n,top,1000,2,probes,DT,l,r,params,q,v,ac,*wi,t[k+1:k+1001],y[k+1:k+1001],1,0)
        assert top<=n-4
        if (k+1000)%100000==0:print(name,600+(k+1000)//1000,flush=True)
    np.savez(OUT/f'{name}_libre.npz',sondas=t,proy=y[:,6:12].copy())
if __name__=='__main__':
    OUT.mkdir(exist_ok=True);lib=setup()
    for name in ('original','adelantada'):run(lib,name)
