"""Autoaporte de un recorte suave de todo el bloque. Valor principal y diagonal de Dirac."""
from balance import *
def lib(tmp):
    o=Path(tmp)/'kernel.so'
    subprocess.run(['gcc','-std=gnu11','-Wall','-O3','-ffp-contract=off','-shared','-fPIC',here/'nucleo.c','-o',o,'-lquadmath','-lm'],check=True)
    g=ct.CDLL(str(o))
    g.grid.argtypes=[ct.c_int]*4+[ct.c_char_p,coeffs()]
    g.cauchy.argtypes=[ct.c_int]*2+[coeffs()]*3
    g.grid.restype=g.cauchy.restype=None
    return g
@lru_cache(None)
def fejer(n):
    assert n%2==0 and n<=1400
    k=np.arange(1,n//2)
    z=np.array([float(pt(iv.cos(iv.pi*j/n))) for j in range(2*n)],dtype=np.longdouble)
    u=np.sum((np.longdouble(2)/(4*k*k-1))*z[(k[None,:]*(2*np.arange(n)+1)[:,None])%(2*n)],axis=1)
    assert (1-u).min()>.99/n**2
    v=2*(1-u)/n
    assert abs(v.sum()-2)<2e-15
    return v.astype(float)
def bary(n):
    k=np.arange(n+1)
    a=np.repeat(1.,n+1);a[::2]=-1;a[0]*=.5;a[-1]*=.5
    ix=np.arange(2*n+1)[:,None];jx=2*k[None,:]
    s=np.array([float(pt(iv.sin(iv.pi*j/(4*n)))) for j in range(4*n+1)])
    s[-1]=0.
    d=-2*s[ix+jx]*s[abs(ix-jx)]*np.sign(ix-jx)
    np.fill_diagonal(d[::2],1.)
    lk=2*k[:-1]+1
    sn=s[2*lk,None];cs=s[abs(2*n-2*lk),None]*np.sign(n-lk)[:,None]
    # a_j=-(-1)^j eta_j
    P=(1-2*(k[:-1]%2))[:,None]*sn*a[None,:]/(n*d[1::2])
    J=P*(-cs/sn**2-1/d[1::2])
    L=(a[None,:]/a[:,None])/d[::2]
    diag=np.zeros(n+1);diag[0]=(2*n*n+1)/6;diag[-1]=-diag[0]
    diag[1:-1]=-s[abs(2*n-4*k[1:-1])]*np.sign(n-2*k[1:-1])/(2*s[4*k[1:-1]]**2)
    np.fill_diagonal(L,diag)
    assert abs(P.sum(axis=1)-1).max()<2e-13
    assert np.maximum(abs(J.sum(axis=1)).max(),abs(L.sum(axis=1)).max())<3e-8
    A=np.empty((2*n+1,n+1));A[::2]=L;A[1::2]=J
    # Para el error del cálculo de J se suman los dos términos sin cancelación.
    K=abs(A);K[1::2]=abs(P)*(abs(cs/sn**2)+abs(1/d[1::2]))
    return P,A,K
def grid_data(root,so,N,order):
    data=read(root/'MALLA.json')
    groups=list(enumerate(data['paneles']))
    pilot=data['ventana'][0].copy()
    u,d=error(I('1e60'),48,64)
    pilot.update(error_cara=snap(u),error_cara_t=snap(d),R='.00030',rho='48')
    groups.append((-1,pilot));groups.sort(key=lambda z:float(z[1]['l'][0]))
    ret={1:[],100:[]};start=I('.01');rat=I(0)
    for j,g in groups:
        a,b,n=I(g['l']),I(g['r']),g['grado']
        small(start-a,'1e-40');start=b
        H=(b-a)/2;R=I(g['R'])
        rho=I(g['rho']);small(H*(rho-1/rho)/2,hi(R)+M('1e-30'))
        small(R+I('1.5e-6'),lo(I('.018')*iv.sin(a)))
        small(R+I('1.5e-6'),'.00055')
        # Φ y χ. Una variable compleja y las otras reales, o producto sobre la diagonal.
        big(iv.sin(a),'.0099')
        peak=I('1e15')*iv.exp(193000*R)/I(lo(iv.sin(a)))**2
        rat=bigger(rat,error(peak,rho,n-1)[0])
        P,D,K=bary(n)
        assert n<=1400
        z,errn=getv(cargar(root/('y0.npy' if j<0 else f'c{j:02}.npy')))
        # w2 para el término singular de orden cero, w0 y w1 para el producto cartesiano.
        w2=lob(2*n);w0=lob(n);w1=fejer(n)
        for ix,m in enumerate([1,100]):
            grid=np.empty((2*n+1,9))
            so.grid(n,m,N,order,payload([a,b]),grid)
            for sy in (0,1):
                sgn=sy*2-1
                t,u,co,si,omega,cs,beta,ww,dw=grid.T
                un=co+1j*sgn*si
                W=ww[:,None]*un[:,None]
                dW=sgn*dw[:,None]*un[:,None]
                vals=z[:,ix,sy];eps=errn[:,ix,sy]
                # Se conserva el pulso complejo hasta después de la resta.
                vals=np.concatenate((vals,vals[:,1:2]-vals[:,:1]),axis=1)
                eps=np.concatenate((eps,eps[:,1:2]+eps[:,:1]+1.e-14*abs(vals[:,:2]).sum(axis=1,keepdims=True)),axis=1)
                def face(t):
                    if t in (0,1):v=vals[:,:,t];e=eps[:,:,t]
                    else:
                        v=vals[:,:,0]+(-1 if t==2 else 1)*vals[:,:,1]
                        e=eps.sum(axis=2)+1.e-14*abs(vals).sum(axis=2)
                    f=np.empty((2*n+1,3),complex);r=np.empty((2*n+1,3))
                    f[::2]=v;r[::2]=e
                    f[1::2]=P@v;r[1::2]=abs(P)@(e+4.e-12*abs(v))
                    r+=4*float(g['error_cara'])+1e-14*abs(f)+1e-30
                    if t>=2:
                        fd=(D@v)*(sgn/beta)[:,None]
                        rd=(K@(e+4.e-12*abs(v))+4*float(g['error_cara_t'])+1e-30)/beta[:,None]+1e-14*abs(fd)
                        # Derivada del polinomio de interpolación, grado n-1.
                        cap=(abs(v)+e).max()*np.sqrt(2*n)+1e-22
                        db=np.sqrt(2*n)*((abs(fd)+rd)*beta[:,None]).max()/(.30*beta.min())
                        assert db<1e10
                    else:cap=(abs(v)+e).max()*np.sqrt(2*n)+1e-22
                    if t==3:
                        mul=(-1j*sgn*omega)[:,None];md=(-1000j*cs)[:,None]
                        rd=abs(mul)*rd+abs(md)*r+1e-14*(abs(mul*fd)+abs(md*f))
                        fd=mul*fd+md*f
                        f*=mul;r*=omega[:,None]
                        db=db*(3 if m==1 else 102)+1000*cap
                        cap*=3 if m==1 else 102
                    assert cap < 12
                    if t>=2:
                        assert db+cap*1.e5/(.013 if m==1 else .00014)<1.e10,(m,t,db,cap)
                        du=W*fd+dW*f
                        dr=abs(W)*rd+abs(dW)*r+1e-13*(abs(W*fd)+abs(dW*f))+1.e-27
                    def masked(a):
                        x=a*f
                        return x,abs(a)*r+1e-13*(abs(x)+abs(f))+1.e-29
                    return masked(W),masked(un[:,None]-W),((du,dr) if t>=2 else None)
                (U,eU),(Zu,eu),(T,eT)=face(2)
                (V,eV),(Zv,ev),(J,eJ)=face(3)
                (L,eL),(Zl,el),_=face(1)
                (G,eG),(Zr,er),_=face(0)
                w=np.empty(len(t));w[::2]=w0;w[1::2]=w1
                ret[m].append(dict(odd=np.arange(len(t))%2,H=np.stack([t,u],axis=1)*sgn,
                    w=w*beta,diag=w2*beta,ang=cs+1j*omega*sgn/1000,
                    F=np.hstack([U,T,L]),dF=np.hstack([eU,eT,eL]),G=np.hstack([V,G]),dG=np.hstack([eV,eG]),
                    F2=np.hstack([V,J,G]),dF2=np.hstack([eV,eJ,eG]),G2=np.hstack([Zu,Zl]),dG2=np.hstack([eu,el]),
                    G1=np.hstack([Zv,Zr]),dG1=np.hstack([ev,er])))
    small(start-I('.05'),'1e-40')
    print('mayorante Fejer antes de multiplicadores',snap(rat),flush=True)
    return {m:{k:np.ascontiguousarray(np.concatenate([q[k] for q in v])) for k in v[0]} for m,v in ret.items()},rat
def cauchy(so,d):
    # H=1/2 cot. Para la evaluación y→x, y va en Fejér si x va en Lobatto y viceversa.
    i,j=[np.flatnonzero(d['odd']==k) for k in (0,1)]
    X,Y=[np.ascontiguousarray(d['H'][k]) for k in (i,j)]
    w=d['w'][:,None];G=d['G'];e=d['dG']
    G0=np.ascontiguousarray(G*w)
    Gp=(e+3.e-10*(e+abs(G)))*w
    S=np.empty_like(G);dS=np.empty_like(e)
    for ii,jj in [(i,j),(j,i)]:
        S[ii]=G0[jj].sum(axis=0);dS[ii]=Gp[jj].sum(axis=0)
    r=G0.view('d');C0=np.zeros_like(r);Ce=np.zeros_like(e)
    y=np.ascontiguousarray(r[j]);u=np.ascontiguousarray(Gp[j])
    for lo0 in range(0,len(i),320):
        ix=i[lo0:lo0+320];a=X[lo0:lo0+320]
        mat=np.empty((len(ix),len(j)))
        so.cauchy(len(ix),len(j),a,Y,mat)
        C0[ix]=mat@y;C0[j]-=mat.T@r[ix]
        np.abs(mat,out=mat)
        Ce[ix]=mat@u;Ce[j]+=mat.T@Gp[ix]
    pk=.5*S+1j*C0.view(complex)
    dpk=.5*dS+Ce
    return pk,dpk,S,dS
def integrate(so,d,m):
    pk,dpk,S,dS=cauchy(so,d)
    G=d['G'];e=d['dG']
    F=d['F'].conj();df=d['dF']
    x=np.pi*d['diag'][:,None];y=d['w'][:,None]/2
    K=x*G+y*pk;E=x*e+y*dpk
    a=d['ang'][:,None]
    q=(2+a.real)/3;q1=1/3+a.conj()/6
    j0=-1j*a.imag/6;j1=(a.conj()-1)/12
    s=y*S;ds=y*dS
    g=q*K-q1*s
    eg=abs(q)*E+abs(q1)*ds+1.e-13*(x*abs(G)+y*abs(pk)+abs(s))
    k=j0*K-j1*s
    ek=abs(j0)*E+abs(j1)*ds+1.e-13*(x*abs(G)+y*abs(pk)+abs(s))
    # Contraste por polarización. Peso derivado sobre U con el reloj original.
    def one(ta,tb):
        def term(a1,b1,z,e1):
            x=F[:,a1];y=z[:,b1];r=df[:,a1];s=e1[:,b1]
            return (x*y).sum(),float((r*(abs(y)+s)+abs(x)*s+1.e-11*abs(x)*abs(y)).sum())
        a,b=term(ta,tb,g,eg)
        u,v=term(3+ta,tb,g,eg)
        w,dw=term(ta,tb,k,ek)
        qv,qe=term(6+ta,3+tb,g,eg)
        coef=float(pt(C*h))
        hz=coef*(.5 if m==100 else 1)
        rows={'E':(hz*a.real,hz*b),'M':(hz*(-float(pt(c))*a+.001*(1j*u+w)).real,hz*(float(pt(c))*b+.001*(v+dw)))}
        if m==1:rows['Q']=(2*coef*qv.imag,2*coef*qe)
        return rows
    allr=[one(0,0),one(1,1),one(2,1),one(0,2)]
    return {k:np.stack([allr[0][k],allr[1][k],np.add(allr[2][k],allr[3][k])]) for k in allr[0]}
def finite(d,m,count):
    # Contraste directo con los campos reconstruidos sobre 129 tiempos.
    # Gauss de dos puntos en cada paso (grado máximo tres).
    a=d['ang'].conj()
    x=d['diag'].astype('complex128')
    z=np.ascontiguousarray(np.hstack([d['F'][:,:3],d['G'][:,:3],d['F'][:,6:],d['G'][:,3:]]))
    y=[]
    for t in range(count+1):
        y.append(x@z);x*=a
    y=np.array(y)
    E=M=Q=0
    def p(x,y):
        return np.stack([x[:,0].conj()*y[:,0],x[:,1].conj()*y[:,1],x[:,2].conj()*y[:,1]+x[:,0].conj()*y[:,2]],axis=1)
    for j in [-1,1]:
        u=.5+j*.5/np.sqrt(3)
        U,V,L,R=np.split((1-u)*y[:-1]+u*y[1:],4,axis=1)
        z=p(U,V).real*float(pt(h*C))*(.5 if m==1 else .25)
        E+=z.sum(axis=0)
        M+=((900-float(pt(c))+.001*(np.arange(count)+u))@z)
        if m==1:Q+=p(L,R).imag.sum(axis=0)*float(pt(h*C))
    return dict(E=E,M=M,**(dict(Q=Q) if m==1 else {}))
def bound(m,typ,raw):
    # Cauchy en los discos ligeramente ampliados. Véase VALOR_PRINCIPAL.md.
    M=typ=='M'
    s=I('.006' if m==1 else '.00014')
    vel=3 if m==1 else 102
    D=I('.043' if m==1 else '.0009')
    # El exponente del eje complejo solo paga una extensión de 1.5e-6.
    small(iv.exp(193000*I('1.5e-6')),'1.4')
    w=1+2*(1+I('.00055')/I('.04'))**64
    small(1+w*w,40)
    small(2*w*64*2*(1+I('.00055')/I('.04'))**63/I('.04'),'1e5')
    g=40*I('1.4')*2*vel
    f=g*(100+I('.0011')/(I('7.5e-7')*s)) if M else 2*g
    fr=I('1.2e7') if M else I(24)
    # La singularidad sobre el mismo arco es removible después de antisimetrizar.
    H=(12*f+fr*g)*2/(s*I('3.5e-7'))
    # 2 ángulos por variable incluidos en .08. Factor dos para el contraste.
    p=I('.08')*D
    line=iv.pi*2*p*raw**2*f*g
    double=4*p**2*raw*H
    margin=I(2)*2*C*h*(double+line)
    small(margin,'1e-11' if M else '1e-14')
    return margin
def main():
    root,dest=map(Path,sys.argv[1:3])
    t=perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        so=lib(tmp)
        data,r=grid_data(root,so,900000,64)
        small(r,'2e-32')
        output={}
        pieces=['WW','WZ','ZW']
        for m,base in data.items():
            f=descomp(m)[0]
            output[f]={}
            for name,t1,t2 in [('WW','',''),('WZ','','1'),('ZW','2','2')]:
                z=dict(base)
                for prefix in ('','d'):
                    for k,idx in [('F',t1),('G',t2)]:z[prefix+k]=base[prefix+k+idx]
                a=integrate(so,z,m)
                print(f,name,'primer borde',a['M'],round(perf_counter()-t,1),flush=True)
                val=finite(z,m,128)
                phase=z['ang'].conj()[:,None]**128
                z['F']=z['F']*phase;z['G']=z['G']*phase
                b=integrate(so,z,m)
                rec={}
                for typ in a:
                    if typ=='Q' and name=='ZW':
                        a[typ][:,0]*=-1;b[typ][:,0]*=-1;val[typ]*=-1
                    residual=a[typ][:,0]-b[typ][:,0]-val[typ]
                    print(f,name,typ,'desvío',max(abs(residual)),flush=True)
                    assert max(abs(residual))<1.e-15
                    rec[typ]={}
                    for j,tag in enumerate(labels):
                        x,d=a[typ][j]
                        errnum=I('1.001')*I(float(d))+I('1e-28')
                        margin=bound(m,typ,r)
                        rec[typ][tag]=dict(centro=box(I(float(x)),20),radio_numerico=snap(errnum),
                            radio_integracion_propuesto=snap(margin),intervalo_propuesto=box(I(float(x))+err(errnum+margin),20),
                            control_128=snap(I(float(val[typ][j]))),desvio_cortes=snap(I(float(abs(residual[j])))))
                    assert abs(a[typ][1,0]-a[typ][0,0]-a[typ][2,0])<1e-15
                output[f][name]=rec
        def subtotal(terms):
            return {typ:{tag:box(sum(I(rows[k][typ][tag]['intervalo_propuesto']) for rows in output.values()
                for k in terms if typ in rows[k]),18) for tag in labels} for typ in ['E','Q','M']}
        total={name:subtotal([name]) for name in pieces}
        total['bloque']=subtotal(pieces)
        print('Subtotal',total['bloque'],flush=True)
        save(dest/'CONTINUO.json',dict(por_campo=output,totales=total,
            alcance='W=[1-t^64-(1-t)^64]^2, t=(p-.01)/.04, Z=1-W dentro del intervalo. Bloque WW+WZ+ZW. No se suma al ensayo Y.',
            base='Candidato sujeto a auditoría del resto de la cuadratura y de las operaciones. No decide el vacío.',
            regularizacion='PV antisimétrica más diagonal continua',cota_escalar=snap(r)))
if __name__=='__main__':main()

