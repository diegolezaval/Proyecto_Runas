"""Prueba algebraica de sensibilidad a la fuerza en el corte de 900. Sólo usa q y v en ese instante."""
from historia import *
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
        a=raw/tag/'tau900.npz';ref=data(B/'FUERZAS.json')[tag]['retomas']['900']
        with np.load(a) as f0:
            for key in ('q','v'):assert hashlib.sha256(f0[key].tobytes()).hexdigest()==ref['sha256_'+key]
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
def correction(z,d,r,h):
    b=1-z
    a=(1-z**d)/(d*b)
    w=(z-d*z**d+(d-1)*z**(d+1))/(d*b*b)
    p=a**r;l=r*w*a**(r-1)
    return -z*p/b,-h*z*(l/b+p/(b*b))
def verify():
    # La media discreta es exacta. La notación de probabilidad es sólo una suma finita.
    from fractions import Fraction as F
    trials=0
    for d in [2,3,5,7]:
        for r in [1,2,3,5]:
            H=[1]
            for _ in range(r):
                k=[0]*(len(H)+d-1)
                for j,y in enumerate(H):
                    for v in range(d):k[j+v]+=y
                H=k
            assert sum(H)==d**r
            for z in [F(2,3),-F(6,7),F(101,100)]:
                step=F(1,1000)
                cs,ct=correction(z,d,r,step)
                for S,T in [(1,0),(0,1)]:
                    seq=sum(F(sum(H[j:]),sum(H))*z**j*(S+step*j*T) for j in range(1,len(H)))+F(S,2)
                    assert seq==S*((1+z)/(2*(1-z))+cs)+T*(step*z/(1-z)**2+ct)
                    trials+=1
    out={}
    for m in (1,100):
        a=F(1,3*m);u=F(1000,m)
        bs=a**50*u
        bt=F(1,1000)*(299950*a**49*u+a**50*u*u)
        out[str(m)]={'S_max':str(bs),'T_max':str(bt)}
    return dict(pruebas_racionales=trials,limites_racionales=out)
def main():
    repo,raw,grid,src,dest,out=map(Path,sys.argv[1:7]);J=data(src/'RADIAL.json')['J']
    dest.mkdir(exist_ok=True)
    ctrl=verify()
    start=perf_counter()
    p=np.load(grid/'p.npy').ravel()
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
            z=zed(sy*theta)
            cs,ct=correction(z,6000,50,h)
            phase=zed(900000*sy*theta)
            c1=phase*(1j*sy*omega/(h*(m*m+q))+cs)
            c2=phase*(-1/(h*(m*m+q))+ct)
            for t in range(2):
                X=G[:,:,6*t:6*t+6]
                def part(H):return c1[:,None]*comb(H[:,:,:3])+c2[:,None]*comb(H[:,:,3:])
                E=part(X.real);O=part(X.imag)
                for j in range(2):
                    D=karr[j];B=karr[2]*D
                    R[:,l,t,j]=sy/pi*(D.imag*E[:,1]-B.imag*E[:,0]+D.real*O[:,1]-B.real*O[:,0])
        assert np.isfinite(R).all()
        np.save(dest/(field+'.npy'),R+np.load(src/(field+'.npy')))
    save(out,dict(casos=extra,proyeccion=meta,control=ctrl,alcance='Suma finita de referencia a partir de la fuerza y la derivada en 900. Sin evolución, sin crédito ni supuesto sobre la fuerza futura.'))
if __name__=='__main__':main()
