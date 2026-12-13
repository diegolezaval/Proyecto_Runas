from espectro import *
def run():
    repo,raw,dest=map(Path,sys.argv[1:4]);dest.mkdir(parents=True,exist_ok=True)
    d=int(sys.argv[4]);step=ld(sys.argv[5]);J=int(sys.argv[6]);p0=sys.argv[7];k0=sys.argv[8]
    p=mesh(d,step,p0,k0)
    t=perf_counter();print('malla',p.shape,p.size,flush=True)
    np.save(dest/'p.npy',p)
    obs,ext,rhs,hist=projector(repo,raw,J)
    with tempfile.TemporaryDirectory() as tmp:
        f=library(tmp,J,obs,rhs)
        y,v=radial(f,p.ravel(),J,obs,ext,26,54,1)
    np.save(dest/'sp.npy',y.astype(np.complex128))
    save(dest/'RADIAL.json',dict(grado=d,paso=float(step),J=J,p0=p0,k0=k0,paneles=len(p),nodos=p.size,**v))
    print('radial',perf_counter()-t,flush=True)
if __name__=='__main__':run()
