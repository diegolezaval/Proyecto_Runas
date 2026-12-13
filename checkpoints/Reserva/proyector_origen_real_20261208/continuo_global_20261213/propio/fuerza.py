"""Dos términos de frontera de la fuerza por diferencias temporales. Sin nuevas evoluciones."""
from caras import *
def split_force(repo,raw,J,tmp):
    b=repo/path
    B=b/'separacion_ligado_real/correccion_fuerza'
    pars=data(B/'FUERZAS.json')['acoplamientos_malla']
    assert pars[:2]==[1.,10000.]
    beta,g,mm=map(ld,pars[2:])
    f=data(b/'tercer_modo_fisico_20261210/RESULTADO.json')
    delta=avg(f['delta_lambda']);norm=avg(f['norma'])
    j=np.arange(0,J+1,dtype=ld)
    w=(3*j*j+3*j+1)/192000
    # Recurrencia del modo 3 hasta la última fuente. Se usa la amplitud central del intervalo.
    x=ld(1);u=ld(0);col=np.zeros(J+1,ld)
    for k in range(J+1):
        col[k]=x
        u+=(delta*w[k]-ld(1)/60)*x
        x+=40*u/((k+1)**2)
    col[1::2]*=-1
    proj=col*w/norm
    assert abs(col[2399]/norm-avg(f['caras_fisicas_por_unidad_de_proyeccion'][0]))<1e-10
    rhs=np.zeros((J+1,12),ld)
    coeff=np.empty(12,ld);diag={}
    for t,tag in enumerate(tags):
        a=raw/tag/'tau600.npz';ref=data(b/'residuos_abiertos_20261208/RESULTADO.json')['huellas_input']
        assert sha(a)==ref[tag+'/tau600.npz']
        with np.load(a) as f0:
            Q,V=[f0[key][:,1:].astype(ld) for key in ('q','v')]
        A,E,z=Q;da,de,dz=V
        rho=A*A+E*E;dr=2*(A*da+E*de)
        K=2*beta*rho+g*z+mm*z*z/2
        dK=2*beta*dr+(g+mm*z)*dz
        S=np.stack([-K*A,-K*E,-(g+mm*z)*rho])
        T=np.stack([-K*da-dK*A,-K*de-dK*E,-mm*dz*rho-(g+mm*z)*dr])
        Y=np.vstack([S,T]);n=len(A)
        y=j[:n]+.5
        rhs[:n,t*6:t*6+6]=Y.T*((y+1/(12*y))/1600)[:,None]
        coeff[t*6:t*6+6]=Y@proj[:n]
        def mass(z):return float(np.sum(w[:n]*z))
        diag[tag]=dict(integral_radial_sin_4pi=dict(chi=mass(z),F_chi_sobre_m2=mass(S[2]/10000),
                v_chi=mass(dz),dF_chi_sobre_m2=mass(T[2]/10000)),coef_modo3=np.asarray(coeff[t*6:t*6+6],float).tolist())
    return rhs,coeff,diag
def check():
    # Multiplicar la serie por (1-z)^2 recupera el dato de frontera y las segundas diferencias.
    import fractions as fr
    rng=np.random.default_rng(2917)
    from fractions import Fraction as F
    for k in range(3,45):
        S=list(map(int,rng.integers(-5000,5001,k)))+[0,0];t=F(37,10)
        z=F(k-1,k)
        lhs=(1-z)**2*(F(S[0],2)+sum(z**i*q for i,q in enumerate(S[1:],1)))
        rhs=(1-z*z)*S[0]/2+z*t+z*(S[1]-S[0]-t)+sum(z**i*(S[i]-2*S[i-1]+S[i-2]) for i in range(2,k+2))
        assert lhs==rhs
def main():
    repo,raw,dest=map(Path,sys.argv[1:4]);J=data(dest/'RADIAL.json')['J']
    check()
    start=perf_counter()
    p=np.load(dest/'p.npy').ravel()
    face,obs,ext=modeobs(repo,J)
    with tempfile.TemporaryDirectory() as tmp:
        rhs,c3,extra=split_force(repo,raw,J,tmp)
        print(extra,flush=True)
        lib=library(tmp,J,obs,rhs)
        G,meta=radial(lib,p,J,obs,ext,26,54,1)
    b=repo/path
    delta=avg(data(b/'tercer_modo_fisico_20261210/RESULTADO.json')['delta_lambda'])
    faces=np.array([avg(z) for z in data(b/'balance_B_corregido_20261212/evidencia/FUENTES_LEJANAS.json')['caras_modo_3']],ld)
    q=6400*np.sin(p/2)**2
    G-=faces[None,:,None]*c3[None,None,:]/(6400*np.cos(p/2)**2+delta)[:,None,None]
    karr=reader(p)
    for field,m in [('chi',100),('Phi',1)]:
        theta=angle(p,m);omega=np.sin(theta)/h
        R=np.empty((len(p),2,2,2),complex)
        def comb(a):return a[...,0]+1j*a[...,1] if m==1 else a[...,2]
        for l,sy in enumerate((-1,1)):
            phase=zed(600000*sy*theta)/(h*(m*m+q))
            for t in range(2):
                X=G[:,:,6*t:6*t+6]
                def part(H):return (1j*sy*omega[:,None]*comb(H[:,:,:3])-comb(H[:,:,3:]))*phase[:,None]
                E=part(X.real);O=part(X.imag)
                for j in range(2):
                    D=karr[j];B=karr[2]*D
                    R[:,l,t,j]=sy/pi*(D.imag*E[:,1]-B.imag*E[:,0]+D.real*O[:,1]-B.real*O[:,0])
        assert np.isfinite(R).all()
        np.save(dest/(field+'_F.npy'),R)
        if m==100:
            x=np.load(dest/'chi.npy')
            for ix in (0,1):
                pick=int(np.argmin(abs(p-eps0)))
                print('masa',ix,x[pick,1,ix],R[pick,1,ix],flush=True)
    save(dest/'FUERZA_FRONTERA.json',dict(casos=extra,proyeccion=meta,
        identidades_racionales=42,alcance='Aporte algebraico del valor y un término de diferencia elegido en τ=600. Se conserva aparte el resto de fuerza, incluido el primer incremento.'))
    print('tabla fuerza',perf_counter()-start)
if __name__=='__main__':main()
