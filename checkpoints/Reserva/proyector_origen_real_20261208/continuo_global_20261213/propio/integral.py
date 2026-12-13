"""Control integral en los dos arcos completos. La comparación de refinamientos es diagnóstica."""
from caras import *
from functools import lru_cache
C=4*float(pi)*60**2*40
dt=.001
center=63.209155810178025
K0=float(k0)
def compile_tree(tmp):
    out=Path(tmp)/'arbol.so'
    subprocess.run(['gcc','-O3','-march=native','-mprefer-vector-width=512','-fPIC','-shared','-ffp-contract=fast',here/'arbol.c','-lm','-o',out],check=True)
    f=ct.CDLL(str(out)); A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    f.apply.argtypes=[ct.c_int]*3+[ct.c_double]+[A]*4;f.apply.restype=None
    return f
@lru_cache(None)
def rules(n):
    assert n%2==0
    a=pi*np.arange(2*n+1,dtype=ld)/(2*n)
    t=-np.cos(a)
    def weights(m,first):
        ids=np.arange(1,m//2+(0 if first else 1))
        A=2*ld(1)/(4*ids**2-1)
        if not first:A[-1]/=2
        j=a[1::2] if first else (a[::2] if m==n else a)
        w=2*(1-np.cos(2*j[:,None]*ids)@A)/m
        if not first:w[[0,-1]]/=2
        assert abs(w.sum()-2)<2e-16
        return w
    w2=weights(2*n,False);w=np.empty_like(t)
    w[::2]=weights(n,False);w[1::2]=weights(n,True)
    # Matrices cardinales en la coordenada creciente.
    x=t[::2]
    v=ld(1)*(-1)**np.arange(n+1);v[[0,-1]]*=.5
    d=x[:,None]-x
    np.fill_diagonal(d,1)
    der=v/(v[:,None]*d)
    np.fill_diagonal(der,0.)
    np.fill_diagonal(der,-der.sum(axis=1))
    A=np.zeros((2*n+1,n+1),ld)
    A[::2]=np.eye(n+1);q=v/(t[1::2,None]-x)
    A[1::2]=q/q.sum(axis=1)[:,None]
    D=A@der
    assert abs(D@x-1).max()<1e-13 and abs(A@x-t).max()<1e-16
    return t,w.astype(float),w2.astype(float),A.astype(float),D.astype(float)
def split(p):
    # I se corta en bordes de panel. A cada extremo compartido se le asigna el peso del lado correspondiente.
    mid=(p[:,0]+p[:,-1])/2
    ii=(mid>ld('.01'))&(mid<ld('.05'))
    assert abs(p[ii,0].min()-ld('.01'))<1e-18 and abs(p[ii,-1].max()-ld('.05'))<1e-18
    return ii
def combine(Y):
    # Y = dos columnas complejas. Reducción larga del valor original y adelantado.
    return np.sum(Y,axis=0,dtype=np.clongdouble)
def pair(X,Y):
    # Polarización del contraste antes de acumular.
    return np.array([*combine(np.conj(X)*Y),np.sum((X[:,1]-X[:,0]).conj()*Y[:,1]+X[:,0].conj()*(Y[:,1]-Y[:,0]),dtype=cd)])
def outer(X,Y):
    return np.array([np.conj(X[0])*Y[0],np.conj(X[1])*Y[1],np.conj(X[1]-X[0])*Y[1]+np.conj(X[0])*(Y[1]-Y[0])])
def decimal(x):return np.asarray(x,float).tolist()
def build_grid(pp,m):
    n=pp.shape[1]-1
    a,w,w2,_,_=rules(n)
    half=(pp[:,-1]-pp[:,0])/2
    p=pp[:,0,None]+half[:,None]*(1+a)
    p[:,::2]=pp
    q=p.ravel()
    theta=angle(q,m)
    jac=ld('1.6')*np.sin(q)/(1000*np.sin(theta))
    scale=jac.reshape(p.shape)*half[:,None]
    p0=np.repeat(split(pp),2*n+1)
    signed=np.concatenate((-theta,theta))
    rep=lambda x:np.tile(x.ravel(),2)
    # distancias a los extremos calculadas sin sustracción angular
    v=np.empty((4,len(signed)))
    ns=len(theta)
    for i,sg in enumerate([-1,1]):
        for high in (0,1):
            tc=angle(pi if high else ld(0),m)
            z=sg*(signed-sg*tc)/2
            j=slice(i*ns,(i+1)*ns)
            z[j]=(-1 if high else 1)*np.arcsin(ld('.0016')*np.sin((pi-q if high else q)/2)**2/np.sin((theta+tc)/2))
            v[2*i+high]=sg*np.tan(z)
    return dict(w=rep(scale*w).astype(float),diag=rep(scale*w2).astype(float),
        d=rep(scale).astype(float)*np.repeat([-1.,1.],ns),
        idx=rep(q>=pi/2).astype(int)+np.repeat([0,2],ns),odd=rep(np.tile(np.arange(2*n+1)%2,len(pp))).astype(bool),
        shift=v,phi=signed,mask=rep(p0),p=rep(q),m=m)
def prepare(pp,raw,g,N,capacity):
    n=pp.shape[1]-1
    x,w,wd,A,D=rules(n)
    sh=len(pp)
    def expand(u,a):
        X=u.reshape(sh,n+1,2,2).transpose(2,0,1,3).copy()
        return (a@X).reshape(-1,2)
    phi=g['phi'];p=g['p']
    scale=g['d']
    ph=zed(-N*phi).astype('D')[:,None]
    a=zed(phi).astype('D')[:,None]
    v=(-1000j*a.imag)
    val=raw.copy()
    if capacity:
        val*=np.asarray(1-bm(pp.ravel(),g['m']),float)[:,None,None,None]
    R=expand(val[...,0],A);r=expand(val[...,1],A)
    rd=expand(val[...,1],D)/scale[:,None]
    S=(1+K0)*R+r
    G=np.empty((len(p),4,2),complex)
    G[:,0]=R*ph;G[:,1]=r*ph;G[:,2]=v*S*ph;G[:,3]=a.conj()*S*ph
    # En la segunda vía se evalúa directamente el incremento interior y los cruces con el exterior.
    t=g['mask']
    z=np.clip((p[t].astype(float)-.01)/.04,0,1)[:,None]
    w0=1-z**64-(1-z)**64
    W=w0**2
    dW=2*w0*64*((1-z)**63-z**63)/.04
    dW*=np.sign(phi[t].astype(float))[:,None]*abs(a[t].imag)*1000/(1.6*np.sin(p[t]).astype(float)[:,None])
    def first(V,der):return (W*V)*ph[t],(dW*V+W*der)*ph[t]
    zR=expand(val[...,0],D)[t]/scale[t,None]
    us=(1-K0)*R[t]-r[t];dv=(1-K0)*zR-rd[t]
    vu=v[t]*S[t];du=v[t]*((1+K0)*zR+rd[t])-1000j*a[t].real*S[t]
    return G,a,ph*rd,dict(U=first(us,dv),V=first(vu,du),L=W*ph[t]*(K0*R[t]+r[t]),R=W*ph[t]*R[t],W=W)
def apply(tab,g,r,eta,source,keep,target,A):
    # Dos sumas PV con reglas intercambiadas. La delta se integra solo una vez.
    si=np.flatnonzero(keep)
    ti=np.flatnonzero(target)
    assert len(source)==len(si)
    common=np.flatnonzero(keep[target]);j=np.searchsorted(si,ti[common])
    Z=np.zeros((len(ti),4,2),complex);M=np.zeros_like(Z)
    for flag in [True,False]:
        iy=g['odd'][si]==flag
        it=np.flatnonzero(g['odd'][ti]!=flag)
        ans=np.zeros((len(it),16))
        vx=ti[it];Q=source[iy].copy();sy=si[iy]
        Q*=g['w'][sy,None,None]
        mm=combine(Q).astype(complex)
        M[it]=mm
        for k in range(4):
            ids=np.flatnonzero(g['idx'][sy]==k)
            if not len(ids):continue
            y0=g['shift'][k,sy[ids]]
            ids=ids[np.argsort(y0,kind='stable')]
            Y=g['shift'][k,sy[ids]]
            X=g['shift'][k,vx]
            tab.apply(len(Y),len(X),r,eta,X,Y,np.ascontiguousarray(Q[ids].view('d')),ans)
        Z[it]=.5*mm+1j*ans.view(complex).reshape(-1,4,2)
    Z*=g['w'][ti,None,None]*.5;M*=g['w'][ti,None,None]*.5
    Z[common]+=float(pi)*g['diag'][ti[common],None,None]*source[j]
    a=A[ti,None]
    # qK y dK se reconstruyen con un solo producto por columna.
    return ((2+a.real)/3)*Z-(1/3+a.conj()/6)*M,(-1j*a.imag/6)*Z-((a.conj()-1)/12)*M
def product(f,df,g,d,q,charge,m):
    F=C*(1 if m==1 else .5)*dt
    a=pair(f,g)
    return np.array([F*a.real,2*C*dt*pair(q,charge).imag if m==1 else np.zeros(3),
        F*(-center*a+dt*(1j*pair(df,g)+pair(f,d))).real],ld)
def total(G,der,a,g,Kg,Dg,N):
    # Descomposición U = alpha S + beta d. La parte con S se suma por la primitiva exacta.
    S=(1+K0)*G[:,0]+G[:,1]
    al=(1-K0)/(1+K0);be=-2/(1+K0)
    m=g['m'];F=C*(1 if m==1 else .5)
    ans=product(G[:,1],der,Kg[:,2],Dg[:,2],G[:,1],Kg[:,0],m)
    ans[[0,2]]*=be
    x=g['diag'][:,None]*S
    s,sm,sp=combine(x),combine(a*x),combine(np.conj(a)*x)
    b=bm0=0
    for t in (.5-.5/np.sqrt(3),.5+.5/np.sqrt(3)):
        b0=outer((1-t)*sm+t*s,(1-t)*s+t*sp).real/2
        b=b+b0;bm0=bm0+(dt*(N+t)-center)*b0
    core=pair(S,Kg[:,3]).real
    res=np.array([-F*al*b/2,np.zeros(3),-F*al*(bm0+dt*core)/2],ld)
    return ans+res,res
def cruce(FA,K,D,m):
    # El peso temporal se lleva al factor A para las dos orientaciones.
    U=(1-K0)*K[:,0]-K[:,1];DU=(1-K0)*D[:,0]-D[:,1]
    x=product(*FA['U'],K[:,2],D[:,2],FA['L'],K[:,0],m)
    y=product(*FA['V'],U,DU,FA['R'],K0*K[:,0]+K[:,1],m)
    y[1]*=-1
    return x,y
def finito(G,g,a,N,steps=128):
    S=(1+K0)*G[:,0]+G[:,1];L=K0*G[:,0]+G[:,1]
    Z=np.hstack((G[:,0]-L,G[:,2],L,G[:,0]))
    w=g['diag'].astype(complex);cols=[]
    for j in range(steps+1):
        cols.append(w@Z)
        w*=a[:,0].conj()
    cols=np.array(cols)
    ans=np.zeros((3,3),ld)
    for s in (.5-.5/np.sqrt(3),.5+.5/np.sqrt(3)):
        U,V,L,R=np.split((1-s)*cols[:-1]+s*cols[1:],4,axis=1)
        e=C*dt*(.5 if g['m']==1 else .25)
        ans[0]+=e*pair(U,V).real
        if g['m']==1:ans[1]+=C*dt*pair(L,R).imag
        ans[2]+=e*pair(U,(dt*(N+s+np.arange(steps)[:,None])-center)*V).real
    return ans
def solve(d,tab,m,rank,eta,cap,control):
    name='Phi' if m==1 else 'chi';t0=perf_counter()
    pp=np.load(d/'p.npy');raw=np.load(d/(name+'.npy'))
    g=build_grid(pp,m);inside=g['mask']
    ALL=np.ones(len(inside),bool)
    N=900000
    G,a,der,A=prepare(pp,raw,g,N,cap)
    print(name,'suma',len(G),round(perf_counter()-t0,1),flush=True)
    K,D=apply(tab,g,rank,eta,G,ALL,ALL,a)
    tot,sub=total(G,der,a,g,K,D,N)
    print(name,'completo',decimal(tot),round(perf_counter()-t0,1),flush=True)
    r0,r1=cruce(A,K[inside],D[inside],m)
    del K,D
    KI,DI=apply(tab,g,rank,eta,G[inside],inside,inside,a)
    e0,e1=cruce(A,KI,DI,m)
    del KI,DI
    KA,DA=apply(tab,g,rank,eta,G[inside]*A['W'][:,None],inside,inside,a)
    a0,a1=cruce(A,KA,DA,m)
    del KA,DA
    assert abs(a0-a1).max()<5e-9
    report={'WW':a0,'WW_inverso':a1,'WZ':e0-a0,'ZW':e1-a1,'WD':r0-e0,'DW':r1-e1,'bloque_interior':e0+e1-a1,
            'incremento_completo':r0+r1-a1,'propio_Z_mas_D':tot-(r0+r1-a1),'total':tot,'parte_primitiva':sub}
    print(name,'bloque,cruces,incremento,resto',*[float(report[k][2,2]) for k in ('bloque_interior','WD','DW','incremento_completo','propio_Z_mas_D')],flush=True)
    if control:
        steps=128
        direct=finito(G,g,a,N,steps)
        phase=a.conj()**steps;G*=phase[:,None];der*=phase
        K,D=apply(tab,g,rank,eta,G,ALL,ALL,a)
        new,aux=total(G,der,a,g,K,D,N+steps)
        report.update(suma_128=direct,final_128=new,desvio_cortes=tot-new-direct)
        print(name,'control',float(abs(tot-new-direct).max()),round(perf_counter()-t0,1),flush=True)
    for k,Q in report.items():
        assert abs(Q[:,1]-Q[:,0]-Q[:,2]).max()<1e-13 and np.isfinite(Q).all(),(k,Q)
    return report
def main():
    d=Path(sys.argv[1]);out=Path(sys.argv[2])
    rank,eta,cap,control=int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
    with tempfile.TemporaryDirectory() as tmp:
        f=compile_tree(tmp)
        results={}
        for m in [100,1]:
            v=solve(d,f,m,rank,eta,cap,control)
            results['Phi' if m==1 else 'chi']=v
            results['suma']={k:sum(z[k] for key,z in results.items() if key!='suma') for k in v}
            save(out,dict(orden_filas=['E','Q','M'],orden_columnas=tags+['adelantada-original'],
                caracter='Diagnóstico global de los dos arcos. Falta la cota del error físico completo.',
                B_retirada=bool(cap),orden_arbol=rank,eta=eta,
                datos={f:{k:decimal(z) for k,z in q.items()} for f,q in results.items()}))
if __name__=='__main__':main()

