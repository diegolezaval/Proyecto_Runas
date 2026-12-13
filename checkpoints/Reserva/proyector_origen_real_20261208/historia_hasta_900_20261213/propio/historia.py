"""Mismo reloj y mismo proyector que en la retoma de 600. Se añade cada muestra una sola vez."""
from pathlib import Path
import sys
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'checkpoints/Reserva/proyector_origen_real_20261208/continuo_global_20261213/propio'))
from caras import *
def caras3(repo):
    return np.array([avg(row) for row in data(repo/path/'balance_B_corregido_20261212/evidencia/FUENTES_LEJANAS.json')['caras_modo_3']],ld)
def load900(repo,raw,run,J,cut=900):
    assert cut in (700,800,900)
    obs,ext,rhs,hist=projector(repo,raw,J)
    face=modeobs(repo,10_000)[0]
    ref=data(repo/path/'separacion_ligado_real/correccion_fuerza/FUERZAS.json')
    fc=caras3(repo)
    rhs.fill(0);modes=[];prefix=[];vlast=[]
    for i,tag in enumerate(tags):
        n=(cut-600)*1000
        with np.load(run/tag/('tau%d.npz'%cut)) as f:
            q,v=[f[x] for x in ('q','v')]
            for key,y in zip(('q','v'),(q,v)):
                assert hashlib.sha256(y.tobytes()).hexdigest()==ref[tag]['retomas'][str(cut)]['sha256_'+key]
            q=q[:,1:];v=v[:,1:]
        x=np.arange(q.shape[1],dtype=ld)+.5
        assert len(x)<=J<=82000
        rhs[:len(x),6*i:6*i+6]=np.vstack([q,v]).T*((x+1/(12*x))/1600)[:,None]
        with np.load(run/tag/'historia.npz') as z:
            h0=z['caras'][:n+1];u=z['aux'][:n+1].reshape(-1,2,3);p3=z['p3'][:n+1]
            assert np.array_equal(h0[-1],q[:,2399:2401].T)
            add=h0.astype(ld)-np.einsum('tmj,mi->tij',u,face,optimize=False)
            assert np.array_equal(hist[i][-1],add[0])
            prefix.append(np.concatenate([hist[i][:-1],add]))
            assert len(prefix[i])==cut*1000+384000*i+1
            if cut==900:
                vlast.append(v[:,2399:2401].T.astype(ld)-face.T@z['aux_v'].astype(ld))
                modes.append((p3[-1].astype(ld),z['v3'].astype(ld)))
            # La historia estricta del tercer modo empieza en 600. La media muestra
            # en el corte se retira en el resolvente, junto con la velocidad.
            add[:-1]-=fc[None,:,None]*p3[:-1,None,:]
            hist[i]=np.concatenate([hist[i][:-1],add])
    return obs,ext,rhs,hist,modes,prefix,vlast
def projected(repo,p,G,hist,modes,dest,size):
    t=perf_counter()
    z=reader(p)
    faces=caras3(repo)
    den=6400*np.cos(p/2)**2+avg(data(repo/path/'tercer_modo_fisico_20261210/RESULTADO.json')['delta_lambda'])
    for m in masses:
        field='Phi' if m==1 else 'chi'
        theta=angle(p,m);omega=np.sin(theta)/h
        out=np.empty((len(p),2,2,2),np.complex128)
        for k,name in enumerate(tags):
            X=hist[k]
            cols=(0,1) if m==1 else (2,)
            def comb(r):return r[...,0]+1j*r[...,1] if m==1 else r[...,-1]
            H0=np.empty((len(p),2,len(cols)),cd)
            for l in range(2):
                for j,q in enumerate(cols):
                    H0[:,l,j]=trigonometric(X[:,l,q],theta,k*384000,N=size)
            source=G[:,:,6*k:6*k+6].astype(cd)
            q3,v3=map(comb,modes[k])
            for l,sy in enumerate((-1,1)):
                phase=zed(sy*900000*theta);coef=-1j*sy*omega;phase1=phase[:,None]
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
def main():
    repo,raw,run,source,dest=map(Path,sys.argv[1:6]);dest.mkdir(parents=True,exist_ok=True)
    J,size=map(int,sys.argv[6:8])
    p=np.load(source/'p.npy').ravel()
    obs,ext,rhs,hist,modes,_,_=load900(repo,raw,run,J)
    with tempfile.TemporaryDirectory() as tmp:
        f=library(tmp,J,obs,rhs)
        y,stats=radial(f,p,J,obs,ext,26,54,1)
    np.save(dest/'sp.npy',y.astype(np.complex128))
    save(dest/'RADIAL.json',dict(J=J,FFT=2**size,nodos=len(p),**stats))
    projected(repo,p,y.astype(np.complex128),hist,modes,dest,2**size)
if __name__=='__main__':main()
