from pathlib import Path
import collections as cl
import hashlib,json,sys
import numpy as np
from scipy.linalg import eigh_tridiagonal
from scipy.fft import next_fast_len
from calibracion import t,dt as DT,C,face,integ,m0
from lector_proyectado import bound
from leer_par import calcroot
from par import weights
from modos import all_modes
LD=np.longdouble
H=LD(1)/40
LL=LD(1)/1000
P=2400
N=12800
V=np.stack([z['vec'][159:161] for z in all_modes()])
SEED=19108166
MAX=np.array([3.275e-9,4.30e-9,1.69e-6])
def dump(path,d):
    Path(path).write_text(json.dumps(d,indent=2,sort_keys=True,allow_nan=False,default=lambda a:a.tolist())+'\n')
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def geom(n):
    i=np.arange(n,dtype=LD)
    D=3*i*i+3*i+1
    d=4800*(2*i*i+2*i+1)/D
    x=i[1:]
    out=4800*x*x/np.sqrt(D[:-1]*D[1:])
    return H**3*D/3,d,out
def spatial():
    w,d,off=geom(N+1); off=-off
    # Resolve the upper isolated root by a decaying continued fraction,
    # not by the noise floor of a finite-box eigensolver in its distant tail.
    nn=512
    def ratio(lam,K):
        fac=np.zeros(K,dtype=LD)
        for i in range(K-1,0,-1):fac[i]=off[i-1]/(lam-d[i]-(off[i]*fac[i+1] if i+1<K else 0))
        return fac,lam-d[0]-off[0]*fac[1]
    def high(K):
        a,b=LD('6594.20360'),LD('6594.20361')
        for j in range(80):
            mid=(a+b)/2
            if mid==a or mid==b:break
            if ratio(mid,K)[1]>0:b=mid
            else:a=mid
        return (a+b)/2
    la=high(nn); la_check=high(2*nn)
    f=np.ones(N+1,dtype=LD)
    rr=ratio(la,N+1)[0]; f[1:]=np.cumprod(rr[1:])
    # For the high localized vector the tail is numerically negligible at the cut.
    f[N]=0; f/=np.sqrt(np.dot(f,f))
    vals,vec=eigh_tridiagonal(d[:N].astype(float),off[:N-1].astype(float),
                             select='i',select_range=(N-2,N-1),lapack_driver='stebz')
    b=np.r_[vec[:,0],0].astype(LD); b/=np.sqrt(np.dot(b,b))
    h=lambda a:d*a+np.r_[off*a[1:],LD(0)]+np.r_[LD(0),off*a[:-1]]
    lower=np.dot(b,h(b))
    basis=np.stack([b,f])
    raw=basis/np.sqrt(w)
    wi=weights(N+1,True)
    aux=np.array([wi[4].astype(LD)@raw.T,wi[5].astype(LD)@raw.T]).T
    pfr=raw[:,P-1:P+1]
    phys=pfr-aux@V.astype(LD)
    meta=[]
    for j,lam,x in zip(range(2),(lower,la),basis):
        r=h(x)-lam*x
        gap=(lam-LD('6400.001')) if j==0 else (lam-LD('6400.01237'))
        rrnorm=np.sqrt(np.sum(r*r))
        rawdef=abs(raw[j,P-1:P+1])
        meta.append(dict(lambda_=float(lam),gap=float(gap),full_residual_extended=float(rrnorm),
          trace_defecto_aux=phys[j].astype(float),overlap_aux=aux[j].astype(float),
          log10_face_phys=np.log10(rawdef).astype(float),log10_max_tail_r54=float(np.log10(max(abs(raw[j,2160:])))),
          exterior_residuo=float(abs(r[N])),n_spatial=N,lambda_cut_agrees=bool(la==la_check),
          arithmetic='residual medido en long double; no intervalo de redondeo para el solapamiento'))
    return (lower,la),basis,raw,aux,phys,w,meta
def osc(lam,m,n,q,v):
    mu=LD(m)**2+lam
    th=2*np.arcsin(LL*np.sqrt(mu)/2)
    return q*np.cos(th*n)+v*LL/np.sin(th)*np.sin(th*n)
def prep(fixtures,out):
    eig,z,raw,aux,res,w,meta=spatial()
    fixture=Path(fixtures)/'visible_240_B.npz'; vi=np.load(fixture)
    l=len(vi['q_0']); n=np.arange(l,dtype=LD)
    rng=np.random.default_rng(SEED)
    angs=rng.uniform(-np.pi,np.pi,2)
    for jj,name in enumerate(('nulo','positivo')):
        ph=LD(angs[jj]);A=LD('.23')
        th=2*np.arcsin(LL*np.sqrt(LD(10000)+eig[1])/2)
        q0=A*np.cos(ph); v0=-A*np.sin(ph)*np.sin(th)/LL
        zz=A*np.cos(th*n+ph)
        r=raw[1,P-1:P+1]
        q,v=vi['q_0'],vi['q_1']
        s0,s1=vi['s_0'],vi['s_1']; aq,av=vi['q0_1'],vi['v0_1']
        if not jj:q=q*0;v=v*0;s0=s0*0;s1=s1*0;aq=aq*0;av=av*0
        # Stable identity: the removed physical mode's contribution to the
        # *auxiliary effective* force is (mu_aux-mu_phys) times its aux projection.
        mua=np.array([x['aux']['100']['mu'] for x in all_modes()],dtype=LD)
        mud=LD(10000)+eig[1]
        data=dict(phi=q,chi=v+(zz[:,None]*r).astype(float),phi_s=s0,chi_s=s1+(zz[:,None]*aux[1]*(mua-mud)).astype(float),
           phi_q=vi['q0_0']*jj,phi_v=vi['v0_0']*jj,chi_q=aq+(q0*aux[1]).astype(float),chi_v=av+(v0*aux[1]).astype(float),
           total_phys_q=float(q0),total_phys_v=float(v0),total_phys_s=np.zeros(l))
        np.savez(out/f'visible_{name}.npz',**data)
        # File never accepted by the blind reader. q/v modal data derive from
        # projecting the total launch: the manufactured packet starts at zero.
        dump(out/f'fases_{name}.json',dict(fase=float(ph),amplitud=float(A),sha_fixture=sha(fixture)))
def polar_chi(a,b,r=P*float(H)):
    c=4*np.pi*r*r/float(H)
    dv=lambda x:(x[2:]-x[:-2]).sum(1)/(2*LL)
    d=lambda x:x[1:-1,1]-x[1:-1,0]
    return (c/2)*(dv(a)*d(b)+dv(b)*d(a))
def passive_reader(path,out):
    eig,z,raw,aux,res,w,meta=spatial()
    a=np.load(path); L=len(a['phi']); le=next_fast_len(int(2.45*L)); sidx=np.searchsorted(t,231-1e-9)+2
    ret={}
    from lector_proyectado import integrate
    th=LD(10000)+eig[1]
    assert not np.any(a['total_phys_s']) # no forced high mode in these manufactured controls.
    ar=osc(eig[1],100,np.arange(L,dtype=LD),a['total_phys_q'],a['total_phys_v'])
    phys=ar[:,None]*raw[1,P-1:P+1]
    az=ar[:,None]*aux[1]
    mua=np.array([x['aux']['100']['mu'] for x in all_modes()],dtype=LD)
    # First remove physical state and its share of the effective driving force.
    sc=a['chi_s']-(az*(mua-th)).astype(float)
    qc=a['chi_q']-a['total_phys_q']*aux[1].astype(float)
    vc=a['chi_v']-a['total_phys_v']*aux[1].astype(float)
    face_after=a['chi']-phys.astype(float)
    for label,n in (('full',L),('prefix',sidx)):
        p=a['phi'][:n]-bound(a['phi_s'][:n],a['phi_q'],a['phi_v'],1)
        yy=face_after[:n]-bound(sc[:n],qc,vc,100)
        un=a['chi'][:n]-bound(a['chi_s'][:n],a['chi_q'],a['chi_v'],100)
        ret['phi_'+label]=calcroot(p,1,le,19)
        ret['chi_'+label]=calcroot(yy,100,le,19)
        ret['chi_sin_separar_'+label]=calcroot(un,100,le,19)
    np.savez(out,**ret)
def score_high(eig,raw,phase,A,faceid,lo,hi):
    # Absolute clock from launch; sample n indexes the actual native lattice.
    il=(LD(str(lo))-LD(str(t[0])))/LL
    iu=(LD(str(hi))-LD(str(t[0])))/LL
    a,b=int(np.ceil(il-LD('1e-10'))),int(np.floor(iu+LD('1e-10')))
    lam=eig[1]; th=2*np.arcsin(LL*np.sqrt(LD(10000)+lam)/2)
    rr=raw[1,faceid-1:faceid+1]
    c=4*LD(str(np.pi))*(H*faceid)**2/H
    K=c/4*LD(A)**2*(rr[1]**2-rr[0]**2)
    # F_n/K = -sin(2(theta n + phase))*sin(theta)/dt.
    # Scale before summing so that r60 tests are not affected by float64 underflow.
    n=np.arange(a,b+1,dtype=LD)
    g=(LD(str(t[0]))-LD(str(m0)))+n*LL
    F=-np.sin(2*(th*n+LD(phase)))*np.sin(th)/LL
    w=np.full(len(n),LL);w[[0,-1]]*=LD('.5')
    G=LL*(n+LD(str(t[0]))/LL)-LD(str(m0))
    x=g*F
    obs=np.array([w@F,w@x])
    def atom(i):return np.cos(th*i+LD(phase))*np.cos(th*(i+1)+LD(phase))
    W0=g[0]/2; W1=g[-1]/2
    # The sum of interior primitives for constant differences of weights:
    # dt * sum B_i, with half-sample endpoint adjustments.
    L=b-a;k=np.clongdouble(np.exp(2j*th)); phase0=np.exp(1j*(2*LD(phase)+th))
    total=LD('.5')*(L*np.cos(th)+(phase0*k**a*(1-k**L)/(1-k)).real)
    integB=LL*total+(g[0]/2)*atom(a)-(g[-1]/2)*atom(b-1)
    exact=np.array([atom(b)-atom(a-1)+LD('.5')*((atom(a-1)-atom(a))+(atom(b-1)-atom(b))),
       W1*atom(b)-W0*atom(a-1)-integB])
    # Off-grid intervals integrate the piecewise-linear native flux exactly.
    # For an elementary fragment the linear moment uses the bilinear quadrature correction.
    obs[1]-=LL**2/6*(F[-1]-F[0])
    exact[1]-=LL**2/6*((atom(b)-atom(b-1))-(atom(a)-atom(a-1)))/LL
    def value(i):return -np.sin(2*(th*i+LD(phase)))*np.sin(th)/LL
    def edge(x,y,source=value):
        if y<=x+LD('1e-10'):return np.zeros(2,dtype=LD)
        i=int(np.floor(x)); fx=source(i); slope=source(i+1)-fx
        fa=fx+slope*(x-i);fb=fx+slope*(y-i)
        ga=LD(str(t[0]))+x*LL-LD(str(m0));gb=ga+(y-x)*LL
        span=(y-x)*LL
        return np.array([span*(fa+fb)/2,span*((ga*fa+gb*fb)/2-(gb-ga)*(fb-fa)/6)])
    extra=edge(il,LD(a))+edge(LD(b),iu)
    # For grid-aligned cuts the benchmark is the native trapezoid, not the interpolant.
    if il<a-LD('1e-10') or iu>b+LD('1e-10'):exact+=extra;obs+=extra
    else:
        obs[1]+=LL**2/6*(F[-1]-F[0])
        exact[1]+=LL**2/6*((atom(b)-atom(b-1))-(atom(a)-atom(a-1)))/LL
    # Independence: published flux formula evaluates native velocity, not first
    # difference of the primitive. Apply it to the same native quadrature.
    z=A*np.cos(th*n+LD(phase))
    v=-A*np.sin(th*n+LD(phase))*np.sin(th)/LL
    native=(c/2)*v*z*(rr[1]+rr[0])*(rr[1]-rr[0])/K
    direct=np.array([w@native,w@(g*native)])
    if il<a-LD('1e-10') or iu>b+LD('1e-10'):
        direct[1]-=LL**2/6*(native[-1]-native[0])
        def evaluate(k):
            T=th*k+LD(phase)
            q=LD(A)*np.cos(T)
            v=LD(A)*(np.cos(T+th)-np.cos(T-th))/(2*LL)
            return (c/2)*q*v*(rr[1]+rr[0])*(rr[1]-rr[0])/K
        direct+=edge(il,LD(a),evaluate)+edge(LD(b),iu,evaluate)
    return {'corte':[lo,hi],'log10_factor_B':float(np.log10(abs(K))),
       'analitico_sobre_factor_B':exact.astype(float),'cuadratura_sobre_factor_B':direct.astype(float),
       'defecto_sobre_factor_B':(exact-direct).astype(float),
       'log10_modulo_EQM_fisico':[float(np.log10(abs(K*z))) if z else None for z in exact],
       'Q':0.0}
def eqm(a,tt,lo,hi):return integ(a,tt,(lo,hi))
def score(fixtures,out):
    eig,z,raw,aux,res,w,meta=spatial()
    vv=np.load(Path(fixtures)/'verdad_240_B.npz')
    results={'modos':meta,'controles':{}}
    for name in ('nulo','positivo'):
        L=np.load(out/f'leido_{name}.npz');b=np.load(out/f'visible_{name}.npz')
        f=json.loads((out/f'fases_{name}.json').read_text())
        T=len(b['phi']); tt=t[:T]
        phase=LD(f['fase']);A=LD(f['amplitud'])
        raw_mode=A*np.cos(2*np.arcsin(LL*np.sqrt(LD(10000)+eig[1])/2)*np.arange(T,dtype=LD)+phase)[:,None]*raw[1,P-1:P+1]
        # Direct and source-produced parts are combined at field level. Truth not supplied to reader.
        d=[vv[f'direct_{i}'] for i in range(2)]; s=[vv[f'forced_{i}'] for i in range(2)]
        if name=='nulo':d=[np.zeros_like(a) for a in d];s=[np.zeros_like(a) for a in s]
        p=d[0]+s[0]; y=(d[1]+s[1]).real
        true=face(p,y)
        # The manufacturing addition rounds to zero at r60 in float64.
        # Rebuild the total in parts instead of subtracting a subnormal
        # contribution from the rounded trace (would create a fictitious cross).
        r0=b['chi'].real.astype(LD)
        assert not np.any((raw_mode.astype(float)))
        direct_total=face(b['phi'],r0.astype(float)).astype(LD)
        # Logarithmic physical χ own/cross avoids losing sub-float64 terms.
        selfc=polar_chi(raw_mode,raw_mode)/2
        cross=polar_chi(raw_mode,r0)
        rec=face(L['phi_full'],L['chi_full'])
        unc=face(L['phi_full'],L['chi_sin_separar_full'])
        pref=face(L['phi_prefix'],L['chi_prefix'])
        terms=(selfc,cross)
        signed=[]
        for cut in (231,240):
            U=lambda x: eqm(x,tt,0,cut)
            e=U(rec)-U(true)
            frm=tt[1:-1]; mask=(frm>=0)&(frm<=cut+1e-10)
            logs=[]; signeds=[]
            for F in terms:
                mag=np.trapezoid(abs(F[mask]),dx=LL)
                logs.append(float(np.log10(mag)) if mag else None)
                vals=np.trapezoid(np.c_[F[mask],F[mask]*(frm[mask].astype(LD)-LD(str(m0)))],dx=LL,axis=0)
                signeds.append([[int(np.sign(v)),float(np.log10(abs(v))) if v else None] for v in vals])
            val={'entrada_oraculo_EQM':U(true),'lectura_EQM':U(rec),'sin_separar_EQM':U(unc),
                 'cruce_directa_fuerza_EQM':U(true-face(*d)-face(*s)),
                 'flujo_total_restante_EQM':U(direct_total).astype(float),'log10_L1_modo_y_cruce_fisicos':logs,
                 'modo_y_cruce_fisicos_signo_log10_E_M':signeds,
                 'error_EQM':e,'pasa':bool(np.all(abs(e)<=MAX))}
            if cut==231:val['cambio_prefijo_EQM']=U(rec)-eqm(pref,t[:len(pref)+2],0,cut)
            val['pasa']&=bool(np.all(abs(val.get('cambio_prefijo_EQM',0))<=MAX))
            signed.append(val)
        results['controles'][name]={'cortes_231_240':signed,
             'momento_modo_arbitrario':{str(i):[score_high(eig,raw,phase,A,i,a,b) for a,b in
             [(0,.013),(0,.027),(0,231),(0,240),(.00037,.01319),(229.99943,231.00029)]] for i in (1,P)}}
    results['pasa']=all(z['pasa'] for k in results['controles'].values() for z in k['cortes_231_240'])
    # Check analytic moment on both faces even where native float64 would underflow.
    num=max(abs(v) for k in results['controles'].values() for face_rows in k['momento_modo_arbitrario'].values()
            for row in face_rows for v in row['defecto_sobre_factor_B'])
    results['max_defecto_momento_normalizado']=num
    results['pasa']&=num<1e-5
    dump(out/'CALIBRACION.json',results)
if __name__=='__main__':
    cmd,*a=sys.argv[1:]
    if cmd=='preparar':prep(a[0],Path(a[1]))
    elif cmd=='leer':passive_reader(*a)
    elif cmd=='puntuar':score(a[0],Path(a[1]))
