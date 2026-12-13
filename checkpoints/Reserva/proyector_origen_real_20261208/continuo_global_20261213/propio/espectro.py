"""Reconstrucción paralela en frecuencia por bloques SIMD en un único hilo.
Cálculo del continuo. El acuerdo entre resoluciones no acota sus errores."""
import numpy as np,sys,os,hashlib,tempfile,subprocess,ctypes as ct,math,json
from pathlib import Path
from time import perf_counter
from scipy.fft import rfft
here=Path(__file__).resolve().parent
ld=np.longdouble;cd=np.clongdouble
pi=np.arccos(ld(-1)); h=ld('.001')
masses=[1,100]
tags=['original','adelantada']
def save(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n')
def data(p):return json.loads(Path(p).read_text())
def sha(p):
    with open(p,'rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()
path=Path('checkpoints/Reserva/proyector_origen_real_20261208')
k0=ld('1.00041675349113228307114600180664690936')
eps0=ld('1.95096858037809361146902099116838548e-12')
def avg(x):return (ld(x[0])+ld(x[1]))/2
def modeobs(repo,J):
    sys.path[:0]=[str(repo/path.parent/x) for x in ('proyector_espacial_20261207','calibracion_ciega_lector_20261207')]
    from modos import all_modes
    rows=all_modes()
    face=np.array([v['vec'][159:161] for v in rows],dtype=ld)
    j=np.arange(J+1);x=j.astype(ld)+ld('.5')
    obs=np.zeros((J+1,2),ld)
    obs[2399,0]=1/x[2399]
    obs[2400,1]=1/x[2400]
    ext=[]
    for i,m in enumerate(rows):
        rho,n=map(ld,(m['rho'],m['norm']))
        L,R=map(ld,m['tip']);v=m['vec'].astype(ld)
        a=L*v[0]/(ld('2240.5')*n);b=R*v[-1]/(ld('2479.5')*n)
        val=np.empty(J+1,ld)
        val[:2240]=a*rho**(2240-j[:2240])
        val[2240:2480]=v*m['weights']/n/x[2240:2480]
        val[:2480]-=a*rho**(2241+j[:2480])
        val[2480:]=(b*rho-a*rho**4721)*rho**(j[2480:]-2480)
        obs-=val[:,None]*face[i]
        ext.append((rho,-val[-1]*face[i]))
    return face,obs,ext
def projector(repo,raw,J):
    face,obs,ext=modeobs(repo,J)
    rhs=np.zeros((J+1,12),ld);history=[]
    ref=data(repo/path/'residuos_abiertos_20261208/RESULTADO.json')['huellas_input']
    for t,name in enumerate(tags):
        d=raw/name
        for fname in ['tau600.npz','cara_r60.npy','proyeccion_aux.npy']+(['empalme.npz'] if t else []):
            assert sha(d/fname)==ref[name+'/'+fname]
        with np.load(d/'tau600.npz') as f:
            q,v=[f[x][:,1:] for x in ('q','v')]
        x=np.arange(q.shape[1],dtype=ld)+.5
        assert len(x)<=J
        rhs[:len(x),6*t:6*t+6]=np.vstack([q,v]).T*((x+1/(12*x))/1600)[:,None]
        y=np.load(d/'cara_r60.npy')
        assert np.array_equal(q[:,2399:2401].T,y[-1])
        u=np.load(d/'proyeccion_aux.npy')
        if t:
            with np.load(d/'empalme.npz') as f:
                assert np.array_equal(f['pre'][6:12],u[384000])
                u[384000]+=f['salto_q'].T.ravel()
        history.append(y.astype(ld)-np.einsum('tmj,mi->tij',u.reshape(-1,2,3),face,optimize=False))
    return obs,ext,rhs,history
def library(tmp,J,obs,rhs):
    out=Path(tmp)/'rapido.so'
    subprocess.run(['gcc','-O3','-march=native','-mprefer-vector-width=512','-fPIC','-shared','-ffp-contract=off',here/'rapido.c','-lm','-o',out],check=True)
    f=ct.CDLL(str(out)); A=np.ctypeslib.ndpointer(flags='C_CONTIGUOUS')
    for fun,n in ((f.many,2),(f.plus,3),(f.few,3),(f.setup,2)):
        fun.argtypes=[ct.c_int]+[A]*n;fun.restype=None
    f.setup(J,obs,rhs);f.highprep()
    return f
def triples(lib,p,method=1):
    e=4*np.sin(p/2)**2
    if method==2:
        s=np.where(p<pi/2,1,-1).astype('i')
        y=np.where(s>0,e,4*np.cos(p/2)**2)
        ans=np.empty((len(y),3,14),ld)
        lib.few(len(y),y,s,ans);return ans
    n=(len(p)+31)//32*32
    ec=np.zeros(n,'d');ec[:len(p)]=e
    a=np.empty((n,3,14))
    if method:
        lo=ec*0;lo[:len(p)]=e-ec[:len(p)]
        lib.plus(n,ec,lo,a)
    else:lib.many(n,ec,a)
    return a[:len(p)]
def test():
    repo,raw=map(Path,sys.argv[1:3])
    J=64000
    obs,ext,rhs,hist=projector(repo,raw,J)
    with tempfile.TemporaryDirectory() as tmp:
        lib=library(tmp,J,obs,rhs)
        p=np.linspace(ld('.005'),pi-ld('.00002'),1024)
        for k in (0,1,2):
            t=perf_counter();n=1024 if k<2 else 4
            a=triples(lib,p[:n],k);print(k, (perf_counter()-t)/n,a[0,0,:4],flush=True)
def cheb(x,n):
    z=np.cos(pi*np.arange(n+1,dtype=ld)/n)
    a=(-1)**np.arange(n+1)*ld(1);a[[0,-1]]*=.5
    d=x[:,None]-z
    active=abs(d)<1e-23
    y=a/np.where(active,1,d)
    y=np.where(active.any(axis=1)[:,None],active,y)
    return y/y.sum(axis=1)[:,None]
def zed(p):return np.cos(p)+1j*np.sin(p)
def ratio(p,r):
    d=np.sin(p)
    x=1-r+2*r*np.sin(p/2)**2 if r>0 else 1+r-2*r*np.cos(p/2)**2
    return r*zed(p)/(x-1j*r*d)
def ray(lib,J,ext,p,d):
    c=np.empty((len(p),4),cd)
    fun=lib.lap;fun.restype=None
    fun.argtypes=[ct.c_int]*2+[np.ctypeslib.ndpointer(flags='C_CONTIGUOUS')]*3
    fun(len(p),d,np.ascontiguousarray(p,ld),np.array([s[0] for s in ext],ld),c)
    a=1+1/(4*ld(J+1)**2-1)
    v=a*abs(c[:,3])**2*c[:,0].imag/np.sin(p)
    assert np.isfinite(c).all()
    return c,float(abs(v-1).max())
def tabulate(lib,J,ext,p,n,d):
    out=np.empty((len(p),4),cd);maxv=0;ns=0
    for high in [False,True]:
        active=(p>=pi/2)==high
        w=pi-p if high else p
        if not active.any():continue
        left=ld(w[active].min())*(1-ld('1e-8'))
        assert left>0
        nn=int(np.ceil(np.log((pi/2)/left)/np.log(ld('1.92'))))
        edges=np.geomspace(left,pi/2,nn+1,dtype=ld)
        a=(edges[1:]+edges[:-1])/2;b=(edges[1:]-edges[:-1])/2
        pn=(a[:,None]+b[:,None]*np.cos(pi*np.arange(n+1,dtype=ld)/n)).ravel()
        if high:pn=pi-pn
        ans,defect=ray(lib,J,ext,pn,d)
        maxv=max(maxv,defect);ns+=len(pn)
        ans[:,0]-=zed(pn)
        for j,(r,_) in enumerate(ext):ans[:,1+j]/=ratio(pn,r)
        ans=ans.reshape(nn,n+1,4)
        ids=np.clip(np.searchsorted(edges,w)-1,0,nn-1)
        for i in range(nn):
            k=np.flatnonzero(active&(ids==i))
            for u in range(0,len(k),4096):
                j=k[u:u+4096]
                out[j]=cheb((w[j]-a[i])/b[i],n)@ans[i]
    out[:,0]+=zed(p)
    for j,(r,_) in enumerate(ext):out[:,1+j]*=ratio(p,r)
    a=1+1/(4*ld(J+1)**2-1)
    v=a*abs(out[:,3])**2*out[:,0].imag/np.sin(p)
    before=float(abs(v-1).max())
    # En el eje real el Wronskiano fija la parte imaginaria de la razón.
    out[:,0].imag=np.sin(p)/(a*abs(out[:,3])**2)
    return out,dict(nodos_salida=ns,corriente_antes=maxv,corriente_interpolada=before)
def radial(lib,p,J,obs,ext,order,depth,method):
    bc,v=tabulate(lib,J,ext,p,order,depth)
    print('salida',v,flush=True)
    s=1+1/(4*ld(J)**2-1);f=1+1/(4*ld(J+1)**2-1)
    x=ld(J)+ld('.5')
    e=4*np.sin(p/2)**2
    end=2+.5/(x*x)-e*(1+1/(12*x*x))-f*bc[:,0]
    H=bc[:,1:3]@np.array([z[1] for z in ext],ld)
    out=np.empty((len(p),2,12),cd)
    def produce(r,j):
        # u_j es real. Las columnas particulares se corrigen en la única fila exterior.
        g=end[j,None]*r[:,:,0]-s*r[:,:,1]
        m=(H[j]+obs[J]-g[:,1:])/g[:,:1]
        out[j]=r[:,1:,2:]+m[:,:,None]*r[:,0,None,2:]
    edge=ld('.00065')
    for high in (0,1):
        z=pi-p if high else p
        ix=np.flatnonzero(z<edge)
        if len(ix):
            n=88
            w=edge*(1+np.cos(pi*np.arange(n+1,dtype=ld)/n))/2
            r=triples(lib,pi-w if high else w,2)
            produce((cheb(z[ix]*2/edge-1,n)@r.reshape(n+1,-1)).reshape(-1,3,14),ix)
    ids=np.flatnonzero((p>=edge)&(pi-p>=edge))
    start=perf_counter()
    for l in range(0,len(ids),8192):
        j=ids[l:l+8192]
        r=triples(lib,p[j],method)
        produce(r.astype(ld),j)
        if l%32768==0:print('interior',l+len(j),round(perf_counter()-start,2),flush=True)
    assert np.isfinite(out).all()
    return out,v
def mesh(deg,step,p0,k0,pilot=False):
    # Geometría local de los bordes, paso controlado en el arco de fase rápida.
    bands=[]
    def cut(a,b,d):
        if b<=a:return
        n=max(1,int(np.ceil((b-a)/d)))
        x=np.linspace(a,b,n+1,dtype=ld)
        bands.extend(zip(x[:-1],x[1:]))
    def layer(lo,hi,flip):
        x=np.geomspace(ld(lo),ld(hi),int(np.ceil(np.log(ld(hi)/ld(lo))/.61))+1,dtype=ld)
        if flip:x=pi-x[::-1]
        bands.extend(zip(x[:-1],x[1:]))
    if not pilot:layer(p0,'.00065',False)
    a=ld('.01') if pilot else ld('.00065')
    for b in map(ld,['.01','.05','.13','.20','.5','2.5']):
        if b>a:cut(a,b,step)
        a=b
        if pilot and b==ld('.05'):break
    if not pilot:
        cut(a,pi-ld('.00065'),step)
        for l,r in [('.00005','.00065'),('.000025','.00005'),(k0,'.000025')]:
            layer(l,r,True)
    x=np.array(bands,ld)
    c=x.mean(axis=1);w=(x[:,1]-x[:,0])/2
    assert np.max(abs(x[1:,0]-x[:-1,1]))<1e-18 and np.min(w)>0
    q=np.cos(pi*np.arange(deg+1,dtype=ld)/deg)
    p=c[:,None]-w[:,None]*q
    p[:,0]=x[:,0];p[:,-1]=x[:,1]
    return p

