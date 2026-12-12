"""Band-regular countercheck: interpolate the *same* nodes with periodic
cardinal B-splines of even order. This reduces spurious temporal aliases
without changing any physical inputs. Not a certified physical reconstruction."""
from cuadricula import *
from math import factorial
def prepare(root,N,carrier,order,field):
    r0,a=[np.load(root/f'{x}_{field}_{N}.npz') for x in ('original','adelantada')]
    mask=r0['bins']!=0;k=r0['bins'][mask]
    assert np.array_equal(r0['bins'],a['bins'])
    g=np.zeros((2,2,N),dtype=np.complex128)
    g[:,:,k]=np.asarray([r0['values'][:2,mask],a['values'][:2,mask]])*np.exp(-1j*(2*np.pi/N)*((k*carrier)%N))
    t=np.fft.fftfreq(N);beta=np.zeros(N)
    for j in range(-8,9):beta+=np.sinc(t+j)**order
    # Uniform analytic bound on normalization error; both sides.
    err=2*np.pi**(-order)*(8.5**(-order)+8.5**(1-order)/(order-1))
    assert beta.min()>(2/np.pi)**order
    return fft(g,axis=-1,workers=1)/beta,err,beta.min()
def integrate(F,N,field,carrier,order,J,start,stop=None,lo=0.,hi=1.):
    mult=C/2 if field=='chi' else C
    sspan=(hi-lo)/2; ss=(hi+lo)/2+np.array([-1.,1.])*sspan/np.sqrt(3)
    out=np.zeros((3,3))
    for l in range(start,J*N if stop is None else stop,65536):
        n=np.arange(l,min(l+65536,J*N if stop is None else stop))
        def trace(a):
            u=n+a-carrier
            return F[:,:,u%N]*np.sinc(u/N)**order
        j0,j1,j2,j3=map(trace,(-1,0,1,2))
        def pair(x,y):
            return np.stack([x[0].conj()*y[0],x[1].conj()*y[1],
                   (x[1]-x[0]).conj()*y[1]+x[0].conj()*(y[1]-y[0])])
        for s in ss:
            R,L=((1-s)*j1+s*j2).transpose(1,0,2)
            V=((1-s)*(j2-j0)+s*(j3-j1)).sum(axis=1)/2
            e=mult*pair(R-L,V).real
            out[:,0]+=sspan*e.sum(axis=1)
            out[:,2]+=sspan*(e@(H*(n+s)-CENTER))
            if field=='Phi':out[:,1]+=sspan*2*H*C*pair(L,R).imag.sum(axis=1)
    return out
def compute(root,N,field,carrier,order,J=3):
    F,nerror,nmin=prepare(root,N,carrier,order,field)
    out=integrate(F,N,field,carrier,order,J,START)
    block=sum(integrate(F,N,field,carrier,order,J,i,j,a,b) for i,j,a,b in [
            (900000,900001,.125,1.),(900001,900127,0.,1.),(900127,900128,0.,.875)])
    norm=lambda x:np.sqrt(np.sum(abs(x)**2,axis=-1))
    rr,ll=norm(F[:,0]),norm(F[:,1])
    dr,dl=norm(F[1,0]-F[0,0]),norm(F[1,1]-F[0,1])
    v=rr+ll;d=dr+dl
    fv=np.array([v[0]**2,v[1]**2,d*(v[0]+v[1])])
    fq=np.array([rr[0]*ll[0],rr[1]*ll[1],dl*rr[1]+ll[0]*dr])
    # For n>=JN the tail of a fixed cardinal model. Note |sin|<=1.
    fac=C/2 if field=='chi' else C;P=2*order
    t=np.pi**(-P)*(1-(carrier+1)/(N*J))**(-P)
    S=lambda k:J**(-k)+J**(1-k)/(k-1)
    radius=np.column_stack([fac*fv*t*S(P),2*H*C*fq*t*S(P),
                     fac*fv*t*H*N*(S(P-1)+S(P))])
    # Truncation of the divisor is relative. This majorant uses the same
    # bound for the first J blocks and the analytic remainder after JN.
    abs0=np.column_stack([J*fac*fv,J*2*H*C*fq,J**2*H*N*fac*fv])
    r0=6*nerror/nmin*(abs0+radius)
    if field=='chi': radius[:,1]=r0[:,1]=0
    return dict(campo=field,FFT=N,carrier=carrier,orden_cardinal=order,
        E_Q_M=out.tolist(),cola_del_interpolante=radius.tolist(),error_normalizacion=r0.tolist(),
        W2_en_bloque_max=f'{(LAMBDA*J*N)**32/factorial(32):.4e}',bloque_fraccionario=block.tolist(),
        error_del_salto_real_certificado=False)
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:3]);N,J=map(int,sys.argv[3:5])
    output=[compute(root,N,field,J,order) for field in ('chi','Phi') for order in (8,16)]
    out.write_text(json.dumps(dict(orden=['original','adelantada','contraste'],filas=output),indent=2)+'\n')
