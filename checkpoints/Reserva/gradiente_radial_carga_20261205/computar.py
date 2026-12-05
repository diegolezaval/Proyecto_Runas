"""One nominal forward/replay adjoint chain, no finite form."""
import sys,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
root,oldsource,prior,forma,espacial,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
old_argv=sys.argv
sys.argv=[oldsource/'medir.py',root,prior,out]
mod=importlib.util.module_from_spec(importlib.util.spec_from_loader('forma',loader=None))
mod.__file__=str(oldsource/'medir.py')
prefix=(oldsource/'medir.py').read_text().split('output.mkdir(exist_ok=resuming,parents=True)')[0]
exec(compile(prefix,mod.__file__,'exec'),mod.__dict__)
sys.argv=old_argv
import json, ctypes as ct, subprocess, time
from tempfile import TemporaryDirectory
import numpy as np
from numpy.lib.format import open_memmap
SHA=mod.sha
out.mkdir(exist_ok=False,parents=True)
start=time.monotonic()
cost={}
def clockcheck():
    if time.monotonic()-start>2400:raise TimeoutError('40 min')
mod.clockcheck=clockcheck
def record(name,t):
    cost[name]=time.monotonic()-t
    print(name,round(cost[name],3),flush=True)
def empty(g,m):
    return tuple(np.zeros((m,3,g.n+2)) for _ in range(2))
ref=mod.check(forma/'NOMINAL.npz',json.loads((forma/'NOMINAL.json').read_text())['sha_datos'])
ref=np.load(ref)
point=np.load(forma/'PUNTO300.npz')
checkpoint=np.load(espacial/'cargada/puntos.npy',mmap_mode='r')
pre=np.asarray(json.loads((forma/'PRESUPUESTO.json').read_text())['vacio_referencia'])
B0=json.loads((forma/'PRESUPUESTO.json').read_text())
def pyprof(g):
    return np.where(g.r<6,np.cos(np.pi*g.r/12)**4,0.)
def mkdir_stage(name,L,g,q,v,dt,sec,on=False,start0=0, checkp=None):
    n=int(round(1/dt));t=time.monotonic()
    pts=open_memmap(out/(name+'_puntos.npy'),mode='w+',dtype='<f8',shape=(sec+1,2,3,g.n+2))
    I=np.zeros(7);L0=np.zeros((0,6)); blank=empty(g,0); rows=[]
    for j in range(sec+1):
        clockcheck()
        if j:mod.step(L,g,q,v,blank,on,dt,start0+(j-1)*n,n,I,L0)
        pts[j,0]=q;pts[j,1]=v
        if checkp is not None:
            assert np.array_equal(pts[j],checkp[j]),(name,j,'reinicio previo')
        if name in ('on','off'):
            z=g.measure(q,v,np.ones(g.n))[:6]
            rows.append([*z,*I[:4],I[4],I[6]])
    pts.flush()
    record(name+'_nominal',t)
    return pts,np.asarray(rows),I
def alpha_read(dt,sec):
    n=int(round(1/dt));N=sec*n; part=np.zeros(N)
    for s in range(200,241):part[:n*s]+=(.5 if s in (200,240) else 1.)/40.
    arr=.5*dt*(np.r_[part,0.]+np.r_[0.,part])
    assert abs(arr.sum()-220.)<1e-10
    return arr
def back(name,L,g,pts,dt,mode,on,seed=None,vac=None):
    t=time.monotonic()
    sec=len(pts)-1;K=int(round(1/dt));N=sec*K
    p=pyprof(g);B,U=empty(g,3 if mode==2 else 4) if seed is None else seed
    cen,flow=(0.,0.) if vac is None else vac
    if mode==1:alpha=alpha_read(dt,sec)
    elif mode==2:
        alpha=np.full(N+1,dt);alpha[[0,-1]]*=.5
    else:alpha=np.zeros(1)
    Q=np.empty((K+1,3,g.n+2));V=np.empty((K+1,12))
    for j in range(sec-1,-1,-1):
        clockcheck()
        q,v=(x.copy() for x in pts[j])
        L.replay(g.n,j*K,K,on,dt,g.dx,g.lo,g.hi,g.theta,p,q,v,Q,V)
        assert np.array_equal(q,pts[j+1,0]) and np.array_equal(v,pts[j+1,1]),(name,j)
        L.pull(g.n,j*K,K,N,mode,on,dt,g.dx,cen,flow,g.lo,g.hi,g.theta,p,g.w,alpha,Q,V,B,U)
        if j%60==0:print(name,'hacia',j,round(time.monotonic()-t,1),flush=True)
    record(name+'_adjunto_replay',t)
    return B,U
def contract(B,U,dq,dv):
    return B.reshape(len(B),-1)@dq.reshape(len(dq),-1).T + U.reshape(len(U),-1)@dv.reshape(len(dv),-1).T
with TemporaryDirectory() as tmp:
    so=Path(tmp)/'grad.so'
    mod.check(mod.S2/'radial.c',mod.M2['archivos']['radial.c']['sha256'])
    subprocess.run(['cc','-O3','-march=native','-std=c11','-ffp-contract=off','-I',str(mod.S2),
        '-I',str(oldsource),'-shared','-fPIC',str(HERE/'adjunto_pulso.c'),'-lm','-o',str(so)],check=True)
    L=ct.CDLL(str(so)); A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    L.trazar.argtypes=[ct.c_int]*5+[ct.c_double]*2+[A]*11;L.trazar.restype=ct.c_int
    L.replay.argtypes=[ct.c_int]*4+[ct.c_double]*2+[A]*8;L.replay.restype=None
    L.pull.argtypes=[ct.c_int]*6+[ct.c_double]*4+[A]*10;L.pull.restype=None
    g=mod.grid(512)
    q,v=(point[z].copy() for z in ('q','v'))
    err={}
    branches={}
    adj={}
    for name,on in [('on',True),('off',False)]:
        pts,rows,inc=mkdir_stage(name,L,g,q.copy(),v.copy(),.001,240,on=on,checkp=checkpoint if on else None)
        err[name]=np.max(abs(rows-ref[name]),axis=0)
        assert not err[name].any(),(name,err)
        branches[name]=rows
        adj[name]=back(name,L,g,pts,.001,1,on)
        del pts
    diff=tuple(a-b for a,b in zip(adj['on'],adj['off']))
    dp=contract(*diff,point['dq'],point['dv'])
    t=ref['don']-ref['doff']
    chk=t[:,:,4:8].copy();chk[:,:,::2]-=t[:,:,8,None]
    tangent=mod.avg(chk).T
    tol=np.maximum(5e-12,np.abs(tangent)*.002)
    assert np.all(abs(dp-tangent)<tol),(dp,tangent,dp-tangent)
    print('CONTROL_TAU300',np.max(abs(dp-tangent)),flush=True)
    q,v=mod.ini(g)
    for dest,a in zip((q,v),mod.packet(g.r,np.zeros(5))):dest+=mod.pad(a)
    load,_,_=mkdir_stage('carga',L,g,q,v,.001,240)
    assert np.array_equal(q,point['q240']) and np.array_equal(v,point['v240'])
    wait,_,_=mkdir_stage('espera',L,g,q,v,.0005,60,start0=480000)
    for j in (20,40,60):
        assert np.array_equal(wait[j,0],point[f'q{240+j}']) and np.array_equal(wait[j,1],point[f'v{240+j}'])
    seed=back('espera',L,g,wait,.0005,0,False,seed=tuple(a.copy() for a in diff))
    B,U=back('carga',L,g,load,.001,0,False,seed=seed)
    dg=tuple(map(mod.pad,mod.cauchy(g,np.array([1e-5,1e-5,1e-4,1e-4,1e-4])/2)))
    # mod.pad pads only the spatial axis for a composite array as well.
    contract_donor=contract(B,U,*dg)
    T=mod.grid(256)
    q,v=map(mod.pad,mod.packet(T.r,np.zeros(5)))
    vac,_,I=mkdir_stage('vacio',L,T,q,v,.001,105)
    budget=np.array([-I[2],-I[3],I[5]/I[2]])
    assert np.max(abs(budget-pre))<2e-11,(budget,pre)
    X,Z=back('vacio',L,T,vac,.001,2,False,vac=(budget[2],I[2]))
    dvac=tuple(map(mod.pad,mod.cauchy(T,np.array([1e-5,1e-5,1e-4,1e-4,1e-4])/2)))
    contract_vac=contract(X,Z,*dvac)
    assert np.max(abs(contract_vac-np.asarray(B0['jacobiano'])))<2e-8,(contract_vac,B0['jacobiano'])
    # Core support is identical in both boxes. Column derivatives are projected
    # in envelope-value and centered-slope coordinates in postprocessing.
    mask=abs(g.r-120)<24
    J=np.flatnonzero(mask)
    assert np.array_equal(g.r[J],T.r[J])
    def cut(C,D):return (C[:,:2,J+1],D[:,:2,J+1])
    ca,cv=cut(B,U);va,vv=cut(X,Z)
    bal=mod.avg((branches['on']-branches['off']-ref['gem_on']+ref['gem_off'])[:,2:6])
    np.savez(out/'COVECTORES.npz',r=g.r[J],m2=g.theta[0],ca=ca,cv=cv,va=va,vv=vv,
        budget=budget,contract_donor=contract_donor,contract_vac=contract_vac,
        tangent=tangent,punto300=dp,refjac=B0['jacobiano'],refbase=B0['base_compensada'],
        on=branches['on'],off=branches['off'],gem_on=ref['gem_on'],gem_off=ref['gem_off'],
        err_on=err['on'],err_off=err['off'])
    mod.dump(out/'COSTE.json',dict(fases=cost,total=time.monotonic()-start,
                    modo='un trabajador en serie R512; R256 vacío',base=SHA(forma/'NOMINAL.npz'),
                    covectores=SHA(out/'COVECTORES.npz')))
print('Adquisición completa',flush=True)
