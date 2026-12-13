"""Historia en hora común por FFT centrada e interpolación simétrica. Ambas hojas por simetría real del núcleo espacial."""
from espectro import *
def angle(p,m):return 2*np.arcsin(h*np.sqrt(ld(m)**2+6400*np.sin(p/2)**2)/2)
def trigonometric(Y,ang,delay,N=4194304,d=48):
    assert len(Y)-1<=N//4 and not d%2
    L=len(Y)-1;k=L//2
    values=np.zeros(N,ld)
    values[N-k:]=Y[:k];values[:L-k]=Y[k:L-1+1]
    H=rfft(values,workers=1,overwrite_x=True)
    out=np.empty(len(ang),cd)
    indices=np.arange(d)-d//2+1
    sign=np.array([(-1)**j*math.comb(d-1,j) for j in range(d)],ld)
    for q in range(0,len(out),16384):
        u=ang[q:q+16384];t=u*N/(2*pi);l=np.floor(t).astype(int)
        delta=(t-l)[:,None]-indices[None,:];hit=delta==0
        w=sign/np.where(hit,1,delta)
        w=np.where(hit.any(axis=1)[:,None],hit,w)
        out[q:q+len(u)]=np.conj(np.sum(w*H[l[:,None]+indices],axis=1)/w.sum(axis=1))*zed((k-delay)*u)
    return out
def divided(p):
    x=np.arange(2240,2481,dtype=ld)+.5
    left=(x-.5)**2/(x*x+1/ld(12));right=(x+.5)**2/(x*x+1/ld(12))
    dr=2j*np.sin(p/2)*zed(p/2)+eps0
    rho=1-eps0
    dd=(dr*rho-2*eps0+eps0**2)/(zed(p)*rho)
    Ks=[];ds=[];ref=[]
    for rr,L,R,g in [(range(160),left,right,x[0]/(x[0]-1)),(range(239,159,-1),right,left,x[239]/(x[239]+1))]:
        a=ld(1);d=0
        for n,j in enumerate(rr):
            if n:
                z=L[j]*R[i]
                d=dd+z*d/((a+d*dr)*a)
                a=L[j]+R[j]+eps0**2/rho-z/a
            else:
                d=dd-L[j]*g
                a=L[j]+R[j]+eps0**2/rho-L[j]*g*rho
            i=j
        w=a+d*dr
        ref.append(R[i]/a);ds.append(-R[i]*d/(a*w));Ks.append(R[i]/w)
    d0=-(ds[0]*ref[1]+Ks[0]*ds[1])
    return np.array([1/(dr*d0),ds[0]/d0,Ks[1]])
def ordinary(p):
    p=p.astype(np.float64)
    s=zed(p)
    e=4*np.sin(p/2)**2
    Ks=[]
    for x,d,n in [(2240.5,1,160),(2479.5,-1,80)]:
        u=s*(x/(x-d));v=np.ones_like(s)
        for j in range(n):
            b=x+d*j;L=(b-d*.5)**2;R=(b+d*.5)**2
            u,v=v,((L+R-(b*b+1/12)*e)*v-L*u)/R
        Ks.append(u/v)
    k,b=Ks;inv=1/(1-k*b)
    return np.array([inv,(k-float(k0))*inv,b])
def reader(p):
    v=np.empty((3,len(p)),cd)
    for i in range(0,len(p),8192):
        x=p[i:i+8192];v[:,i:i+len(x)]=divided(x)
    return v
def bm(p,m):
    # Ventana B en distancia angular exacta hasta el borde alto.
    k=pi-p;t=angle(p,m)
    a,b=map(ld,('2.5e-5','5e-5'))
    def dd(q):
        return 2*np.arcsin(ld('.0016')*np.sin(q/2)**2/np.sin((angle(pi-q,m)+angle(pi,m))/2))
    v=np.clip((dd(k)-dd(a))/(dd(b)-dd(a)),0,1)
    u=np.clip(4*np.minimum(v,1-v),0,1)
    return u*u*(3-2*u)
def projected(repo,p,G,hist,dest,size):
    t=perf_counter()
    z=reader(p);print('lector',round(perf_counter()-t,2),flush=True)
    m3=data(repo/path/'tercer_modo_fisico_20261210/RESULTADO.json')
    faces=np.array([avg(row) for row in data(repo/path/'balance_B_corregido_20261212/evidencia/FUENTES_LEJANAS.json')['caras_modo_3']],ld)
    den=6400*np.cos(p/2)**2+avg(m3['delta_lambda'])
    for m in masses:
        field='Phi' if m==1 else 'chi'
        theta=angle(p,m);omega=np.sin(theta)/h
        out=np.empty((len(p),2,2,2),np.complex128) # signo, pulso, R y d
        for k,name in enumerate(tags):
            X=hist[k]
            cols=(0,1) if m==1 else (2,)
            def comb(r):return r[...,0]+1j*r[...,1] if m==1 else r[...,-1]
            H0=np.empty((len(p),2,len(cols)),cd)
            for l in range(2):
                for j,q in enumerate(cols):
                    H0[:,l,j]=trigonometric(X[:,l,q],theta,k*384000,N=size)
            source=G[:,:,6*k:6*k+6].astype(cd)
            v1,v2=[np.array([avg(r) for r in m3['pulsos'][name]['proyecciones_firmadas_q_v']],ld)[j:j+3] for j in (0,3)]
            q3,v3=comb(v1),comb(v2)
            for l,sy in enumerate((-1,1)):
                phase=zed(sy*600000*theta);coef=-1j*sy*omega;phase1=phase[:,None]
                amp=q3/2+1000*(v3+coef*q3)/den
                def term(G0):return 1000*(comb(G0[:,:,3:])+coef[:,None]*comb(G0[:,:,:3]))
                even=comb(H0 if sy>0 else H0.conj())+phase1*(comb(X[-1])/2-amp[:,None]*faces+term(source.real))
                odd=phase1*term(source.imag)
                for j in [0,1]:
                    d=z[j];w=d*z[2]
                    v=d.imag*even[:,1]-w.imag*even[:,0]+d.real*odd[:,1]-w.real*odd[:,0]
                    out[:,l,k,j]=v*(sy/pi)
            print(field,name,round(perf_counter()-t,2),flush=True)
        assert np.isfinite(out).all()
        if m==100: assert np.max(abs(out[:,0]+out[:,1].conj()))<1.e-14
        np.save(dest/(field+'.npy'),out)
def run():
    repo,raw,dest=map(Path,sys.argv[1:4])
    pp=np.load(dest/'p.npy');p=pp.ravel();J=data(dest/'RADIAL.json')['J']
    _,_,_,history=projector(repo,raw,J)
    G=np.load(dest/'sp.npy',mmap_mode='r')
    projected(repo,p,G,history,dest,2**int(sys.argv[4]))
if __name__=='__main__':run()
