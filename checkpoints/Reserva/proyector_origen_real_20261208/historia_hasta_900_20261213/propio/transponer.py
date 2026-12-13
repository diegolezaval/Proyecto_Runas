"""Control de extremos en malla fina, B incluida y momento ponderando el otro factor."""
from cuenta import *
def calc(lib,dest,src,ev,field,m):
    pp=np.load(dest/'p.npy');p=pp.ravel();g=build_grid(pp,m)
    raw=np.load(src/(field+'.npy'))
    def ramp(w):
        x=np.clip(w,0,1)
        return x*x*(3-2*x)
    mask=ramp((p-p[0])/(pp[2,0]-p[0]))*ramp((p[-1]-p)/(p[-1]-pp[-3,-1]))
    assert mask[0]==0 and mask[-1]==0
    raw*=mask.astype(float)[:,None,None,None]
    F,a=column(lib,g,pp,raw,2,N0,0)
    primary=cross(F,F,N0,m)
    n=pp.shape[1]-1
    D=rules(n)[4]
    def lift(x):
        arr=x.reshape(len(pp),n+1,2,2).transpose(2,0,1,3).copy()
        return (D@arr).reshape(-1,2)/g['d'][:,None]
    G=F['G'];K=F['K']
    S=(1+K0)*G[:,0]+G[:,1]
    S0=(1+K0)*raw[...,0]+raw[...,1]
    phase=zed(-N0*g['phi']).astype('D')[:,None]
    derV=-1000j*(a.real*S+a.imag*lift(S0)*phase)
    j=C*(1 if m==1 else .5)*dt*be
    d0=pair(G[:,2],K[:,1])-pair(G[:,1],K[:,2])
    d1=pair(derV,K[:,1])-pair(F['der'],K[:,2])
    dE=j*d0.real;dM=j*(-center*d0+1j*dt*d1).real
    dQ=-2*C*dt*(pair(G[:,0],K[:,1])+pair(G[:,1],K[:,0])).imag if m==1 else np.zeros(3)
    delta=np.stack([dE,dQ,dM])
    ref=np.array(data(ev/'CUENTA_2.json')['datos'][field]['conjunto'],ld)
    print(field,'cerrada vs base',decimal((primary-ref)[2]),'traspuesta',decimal(delta[2]),flush=True)
    return dict(cerrada=primary,traspuesta=primary+delta,cambio_por_transponer=delta,cambio_por_B_y_cierres=primary-ref)
def main():
    folder,ev=map(Path,sys.argv[2:4])
    with tempfile.TemporaryDirectory() as tmp:
        lib=compile_tree(tmp)
        d={f:calc(lib,folder/'m2',folder/'j2',ev,f,m) for f,m in [('chi',100),('Phi',1)]}
    d['suma']={k:d['Phi'][k]+d['chi'][k] for k in d['chi']}
    save(ev/'TRANSPUESTA.json',dict(alcance='Control en malla fina. Incluye la ventana B y suaviza hasta cero las dos puntas. La transposición mueve la derivada de d a la velocidad. Mismo orden que CUENTA_2.',
        datos={field:{k:decimal(v) for k,v in row.items()} for field,row in d.items()}))
if __name__=='__main__':main()
