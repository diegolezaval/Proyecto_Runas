"""Compensated incoming-pulse shape, original M2 load/wait/read, one worker."""
import sys,hashlib,json,ctypes as ct,subprocess,time
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import numpy as np
HERE=Path(__file__).resolve().parent
R,prior,output=map(lambda p:Path(p).resolve(),sys.argv[1:4])
P=R/'checkpoints/Reserva'; M=P/'mision_paquete_negativo_20261125'
sys.path.insert(0,str(M))
import simular as old
from diseno import ensayo
from ensayo import Grid
MANI={p:s for s,p in (l.split(maxsplit=1) for l in (M/'SHA256SUMS').read_text().splitlines())}
S2=P/'paso2_20261117'; S3=P/'paso3_20261118'
M2=json.loads((S2/'MANIFIESTO.json').read_text());M3=json.loads((S3/'MANIFIESTO_RETENCION.json').read_text())
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(p,s):
    assert sha(p)==s,p
    return p
def md(rel):return check(M/rel,MANI[rel])
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
tick=time.monotonic()
resuming=(output/'PRESUPUESTO.json').exists()
elapsed_prior=max(0.,time.time()-output.stat().st_ctime) if resuming else 0.
# The dedicated directory timestamp precedes the original first acquisition.
if resuming:
    elapsed_prior=max(elapsed_prior,float(sys.argv[4]) if len(sys.argv)>4 else 0.)
deadline=tick+1800-elapsed_prior
def clockcheck():
    if time.monotonic()>deadline:raise TimeoutError('Límite prerregistrado de 30 minutos')
def packet(r,z):
    if not np.any(z):return ensayo.packet(r,.010)
    a=.010*np.exp(z[0]);nu=3.2*np.exp(z[1]);s=r-120.-z[2]
    x=s/24.; b,bp=ensayo.envelope(s); f=1+z[3]*x*x+z[4]*x*x*x
    B=b*f; Bp=bp*f+b*(2*z[3]*x+3*z[4]*x*x)/24
    k=np.sqrt(nu*nu-1.)
    phase=a*np.exp(1j*k*s)/r
    q=B*phase;v=phase*(1j*nu*B+(k/nu)*Bp)
    return np.array([q.real,q.imag,np.zeros_like(r)]),np.array([v.real,v.imag,np.zeros_like(r)])
def cauchy(g,spacing):
    cols=[]
    for i in range(5):
        e=np.zeros(5);e[i]=spacing[i]
        a,b=map(np.array,(packet(g.r,e),packet(g.r,-e)))
        cols.append((a-b)/(2*e[i]))
    return np.moveaxis(np.array(cols),1,0) # two arrays: [params, fields, cells]
def grid(rad):
    ensayo.RADIUS=rad
    return Grid(.025)
def pad(x):return np.pad(x,[(0,0)]*(x.ndim-1)+[(1,1)])
def build(tmp):
    so=Path(tmp)/'s.so'
    check(S2/'radial.c',M2['archivos']['radial.c']['sha256'])
    subprocess.run(['cc','-O3','-march=native','-std=c11','-ffp-contract=off','-I',str(S2),
        '-shared','-fPIC',str(HERE/'sensibilidad.c'),'-lm','-o',str(so)],check=True)
    l=ct.CDLL(str(so));V=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    l.trazar.argtypes=[ct.c_int]*5+[ct.c_double]*2+[V]*11;l.trazar.restype=ct.c_int
    return l
def step(l,g,q,v,tan,read,dt,start,N,I,L):
    clockcheck()
    p=np.where(g.r<6,np.cos(np.pi*g.r/12)**4,0.)
    a,b=tan
    k=l.trazar(g.n,len(a),N,start,int(read),dt,g.dx,g.lo,g.hi,g.theta,p,g.w,q,v,a,b,I,L)
    if k:raise ArithmeticError(('fuente excede trabajo o memoria',k,I))
def blank(g,n=0):
    return tuple(np.zeros((n,3,g.n+2)) for _ in range(2))
def vacuum(l,z,J=False):
    g=grid(256);q,v=map(pad,packet(g.r,z));I=np.zeros(7)
    h0=np.array([1e-5,1e-5,1e-4,1e-4,1e-4])
    T=tuple(pad(x) for x in cauchy(g,h0/2)) if J else blank(g)
    L=np.zeros((len(T[0]),6))
    for k in range(105):
        step(l,g,q,v,T,False,.001,k*1000,1000,I,L)
    budget=np.array([-I[2],-I[3],I[5]/I[2]])
    M=np.array([-L[:,2],-L[:,3],(L[:,5]-budget[2]*L[:,2])/I[2]]).T
    return budget,M,g.measure(*map(pad,packet(g.r,z)),np.ones(g.n))[:2]
Ctol=np.array([2e-8,2e-8,2e-5])
def fix(l,target,nuisance,Z,b):
    z=Z@b
    trace=[]
    for i in range(4):
        y,_,initial=vacuum(l,z)
        return_error=y-target
        trace.append(dict(z=z.tolist(),presupuesto=y.tolist(),error=return_error.tolist(),inicial=initial))
        print('compensación',i,b.tolist(),return_error.tolist(),flush=True)
        if np.all(abs(return_error)<=Ctol):return z,trace
        z[:3]-=np.linalg.solve(nuisance,return_error)
    raise ArithmeticError('No se recuperó el mismo presupuesto y llegada en cuatro mediciones')
def ini(g):
    q0=S2/'datos/preparacion.npz'
    check(q0,M2['archivos']['datos/preparacion.npz']['sha256'])
    with np.load(q0,allow_pickle=False) as t:
        q,v=[np.pad(t[k],((0,0),(1,g.n-t[k].shape[1]+1))) for k in ('q','v')]
        assert t['tau']==0 and t['dx']==.025
    return q,v
def inventory(l,g,q,v,tan,RAD):
    # analytic derivative of the same FV interior with half face energy.
    n=int(round(RAD/g.dx));a,b,z=q[:,1:-1]; va,vb,vz=v[:,1:-1]
    U,V=tan; aa,bb,zz=U[:,:,1:-1].transpose(1,0,2); au,bu,zu=V[:,:,1:-1].transpose(1,0,2)
    m2,M2,lam,g3,h=g.theta; sq=a*a+b*b
    theta=m2+2*lam*sq+g3*z+.5*h*z*z
    sumv=2*(va*au+vb*bu)+vz*zu+2*theta*(a*aa+b*bb)+(M2*z+(g3+h*z)*sq)*zz
    df=2*g.c*(np.diff(a)*np.diff(aa)+np.diff(b)*np.diff(bb)+.5*np.diff(z)*np.diff(zz))
    e=4*np.pi*(sumv[:,:n]@g.w[:n]+df[:,:n-1].sum(axis=1)+.5*df[:,n-1])
    ch=8*np.pi*((aa*vb+a*bu-bb*va-b*au)[:,:n]@g.w[:n])
    return np.stack([e,ch],axis=1)
def load_states(l,g,q,v,T,end=300,start_tau=0,dt_override=None):
    I=np.zeros(7);L=np.zeros((len(T[0]),6))
    rec=[]; deriv=[]; fields={}
    for tau in range(start_tau,end+1):
        if tau>start_tau:
            dt=dt_override or (.001 if tau<=240 else .0005)
            n=round(1/dt)
            step(l,g,q,v,T,False,round(dt,6),(tau-1)*n,n,I,L)
        if tau in (105,220,240,260,280,300) or (start_tau==0 and tau==0):
            row=g.measure(q,v,np.ones(g.n))[:6]
            rec.append([tau,*row,*I[:4]])
            deriv.append(np.c_[inventory(l,g,q,v,T,40),inventory(l,g,q,v,T,60),L[:,:4]].tolist())
        if tau in (240,260,280,300):
            fields[tau]=tuple(a.copy() for a in (q,v))
    return np.asarray(rec),np.asarray(deriv),fields
def read(l,g,q,v,T,enabled):
    q=q.copy();v=v.copy();T=tuple(x.copy() for x in T)
    I=np.zeros(7);L=np.zeros((len(T[0]),6))
    series=[];tang=[]
    for i in range(241):
        if i:step(l,g,q,v,T,enabled,.001,(i-1)*1000,1000,I,L)
        r=g.measure(q,v,np.ones(g.n))[:6]
        series.append([*r,*I[:4],I[4],I[6]])
        tang.append(np.c_[inventory(l,g,q,v,T,40),inventory(l,g,q,v,T,60),L[:,:5]])
    return np.asarray(series),np.asarray(tang)
def check_history(g,rows,fields):
    req={}
    for time0 in [240,260,280,300]:
        if time0==240:
            where=S2/'datos/gota_a010.npz'
            sig=M2['archivos']['datos/gota_a010.npz']['sha256']
        else:
            rel=f'datos/dt0005/gota_a010/tau{time0}.npz';where=S3/rel;sig=M3[rel]['sha256']
        q,v=fields[time0]
        with np.load(check(where,sig),allow_pickle=False) as ref:
            maxes=[np.max(abs(x[:,1:g.port+2]-ref[t][:,:g.port+1]),axis=-1).tolist()
               for x,t in ((q,'q'),(v,'v'))]
        assert max(max(x) for x in maxes)<3e-10, (time0,maxes)
        req[time0]=dict(max_componentes=maxes,sha=sig)
    where='datos/estados_iniciales/R512_h0.025_cargada.npz'
    q,v=fields[300]
    with np.load(md(where),allow_pickle=False) as r:
        err=[float(np.max(abs(z[:,1:-1]-r[k]))) for z,k in ((q,'q'),(v,'v'))]
    assert err==[0.,0.],err
    return dict(estados=req,estado_R512_identico=err,sha_R512=MANI[where])
def archived():
    cols='E Q E40 Q40 E60 Q60 FE40 FQ40 FE60 FQ60 W'.split()
    rec=json.loads((prior/'finita/RECIBO.json').read_text()); ans={}
    for c in ['cargada','gemela']:
        a=rec[c]
        assert a['x']==[0.,.5] and a['dt']==.001
        s1=np.genfromtxt(check(prior/'finita'/f'{c}.csv',a['sha_serie']),names=True,delimiter=',')
        rel=f'datos/temporal/{c}_sin/serie.csv'
        assert a['sha_apagada']==MANI[rel]
        s0=np.genfromtxt(md(rel),names=True,delimiter=',')[:241]
        for z in (s0,s1):assert np.array_equal(z['s'],np.arange(241))
        ans[c]=[np.c_[*[s[k] for k in cols],s['Wpos'] if 'Wpos' in s.dtype.names else np.zeros(241)] for s in (s1,s0)]
    return ans
def avg(x):return np.trapezoid(x[200:],axis=0)/40.
def baseline_gem():
    p=S2/'datos/fina_series.zip'; key='datos/dt0005/gemelo/serie.csv'
    with ZipFile(check(p,M2['archivos']['datos/fina_series.zip']['sha256'])) as z:
        with z.open('gemelo/serie.csv') as f:
            short=np.genfromtxt(f,delimiter=',',names=True)
    long=np.genfromtxt(check(S3/key,M3[key]['sha256']),delimiter=',',names=True)
    z0={int(t):[float(v['E40']),float(v['Q40']),float(v['E60']),float(v['Q60'])]
        for v in short for t in [v['tau']] if t%1==0}
    z0.update({int(t):[float(v['E40']),float(v['Q40']),float(v['E60']),float(v['Q60'])]
        for v in long for t in [v['tau']] if t%1==0})
    return z0
def retained(rows):
    gem=baseline_gem()
    z={int(r[0]):(r[3:7]-gem[int(r[0])]).tolist() for r in rows if r[0]>=240}
    a,b,c=[np.asarray(z[k])[:2] for k in (240,280,300)]
    return dict(saldos=z,retencion=(c/a).tolist(),cambio_tardio=(abs(c-b)/a).tolist(),
      pasa=bool(np.all((a>0)&(c/a>=.90)&(abs(c-b)/a<.05))))
def write_data(p,**arrays):
    np.savez(p,**arrays);return sha(p)
output.mkdir(exist_ok=resuming,parents=True)
assert not (output/'NOMINAL.json').exists() and not (output/'DIAGNOSTICO.json').exists()
with TemporaryDirectory() as tmp:
    l=build(tmp)
    started=time.monotonic()
    if resuming:
        a=json.loads((output/'PRESUPUESTO.json').read_text())
        target=np.asarray(a['vacio_referencia']); JV=np.asarray(a['jacobiano']).T
    else:
        target,JV,_=vacuum(l,np.zeros(5),True)
    nuisance=JV[:3].T
    C=np.r_[-np.linalg.solve(nuisance,JV[3:].T),np.eye(2)]
    if not resuming:
        dump(output/'PRESUPUESTO.json',dict(vacio_referencia=target.tolist(),jacobiano=JV.T.tolist(),
          base_compensada=C.tolist(),residuo_primera_variacion=(JV.T@C).tolist(),condicion=float(np.linalg.cond(nuisance)),
          segundos=time.monotonic()-started))
    else:
        assert np.array_equal(C,np.asarray(a['base_compensada']))
        dump(output/'INCIDENCIA.json',dict(reanudacion='Se conservó la calibración de vacío; el primer replay nominal abortó técnicamente antes de registrar los campos (nombre de jacobiano solapado con ruta).',
              tiempo_anterior_y_reinicio_consumido=elapsed_prior))
    print('Presupuesto nominal y tangentes compensadas',target.tolist(),flush=True)
    g=grid(512); q,v=ini(g); x,y=packet(g.r,np.zeros(5))
    q+=pad(x);v+=pad(y)
    steps0=np.array([1e-5,1e-5,1e-4,1e-4,1e-4])
    base5=cauchy(g,steps0/2)
    chk=float(max(np.max(abs(a-b)) for a,b in zip(base5,cauchy(g,steps0))))
    T=tuple(pad(np.einsum('ij,ikl->jkl',C,arr)) for arr in base5)
    t0=time.monotonic()
    rows,der,fields=load_states(l,g,q,v,T)
    np.savez(output/'PUNTO300.npz', q=q, v=v, dq=T[0], dv=T[1], rows=rows, der=der,
             **{f'q{k}':a for k,(a,b) in fields.items()},**{f'v{k}':b for k,(a,b) in fields.items()})
    stock=retained(rows); matches=check_history(g,rows,fields)
    t1=time.monotonic()
    print('carga nominal, espera y retención',stock['retencion'],'segundos',round(t1-t0,2),flush=True)
    arc=archived()
    A,dA=read(l,g,q,v,T,True)
    B,dB=read(l,g,q,v,T,False)
    matches['lectura_y_control_max']=[np.max(abs(x-y),axis=0).tolist() for x,y in zip((A,B),arc['cargada'])]
    assert max(max(q) for q in matches['lectura_y_control_max'])<=1e-9,matches
    bn=write_data(output/'NOMINAL.npz',stock=rows,dstock=der,on=A,off=B,don=dA,doff=dB,
                  gem_on=arc['gemela'][0],gem_off=arc['gemela'][1])
    dump(output/'NOMINAL.json',dict(stock=stock,verificacion=matches,sha_datos=bn,
      error_diferencia_inicial_halving=chk,segundos_carga_espera=t1-t0,segundos_lectura=time.monotonic()-t1))
    print('Descarga nominal reproducida',round(time.monotonic()-t1,2),flush=True)
    if not stock['pasa']:raise ValueError('Retención original no reproducida')
    b=np.array([.02,-.02])
    t0=time.monotonic()
    z,checks=fix(l,target,nuisance,C,b)
    t1=time.monotonic()
    q,v=ini(g); x,y=packet(g.r,z);q+=pad(x);v+=pad(y)
    T=blank(g)
    sr,_,F=load_states(l,g,q,v,T)
    rt=retained(sr)
    print('Retención perturbación de diagnóstico',rt['retencion'],flush=True)
    # Independent time-step control on the same diagnostic tau240 state.
    qt,vt=tuple(z.copy() for z in F[240])
    coarse,_,_=load_states(l,g,qt,vt,T,start_tau=240,dt_override=.001)
    coarse_ret=retained(coarse)
    t2=time.monotonic()
    A,_=read(l,g,q,v,T,True);B,_=read(l,g,q,v,T,False)
    hdiag=write_data(output/'DIAGNOSTICO.npz',stock=sr,stock_dt001=coarse,on=A,off=B)
    dump(output/'DIAGNOSTICO.json',dict(presupuestos=checks,parametros=z.tolist(),b=b.tolist(),stock=rt,
       stock_dt001=coarse_ret,sha_datos=hdiag,segundos_compensacion=t1-t0,segundos_carga_espera=t2-t1,
       segundos_lectura=time.monotonic()-t2,total=time.monotonic()-tick+elapsed_prior))
    print('Verificación independiente completa',round(time.monotonic()-tick,2),flush=True)
