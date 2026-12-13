"""Control con densidad cerrada por cero en los dos extremos. Transponer la derivada de d a la velocidad de S."""
from integral import *
def reverse(pp,values,g,a,tab,K,D,G,N,core):
    n=pp.shape[1]-1
    _,_,_,A,DD=rules(n)
    def lift(x):
        data=x.reshape(len(pp),n+1,2,2).transpose(2,0,1,3).copy()
        return (DD@data).reshape(-1,2)/g['d'][:,None]
    # Misma primitiva de la parte simétrica. La otra parte lleva el peso sobre V.
    S=(1+K0)*G[:,0]+G[:,1]
    S0=(1+K0)*values[...,0]+values[...,1]
    phase=zed(-N*g['phi']).astype('D')[:,None]
    derV=-1000j*(a.real*S+a.imag*lift(S0)*phase)
    k=product(G[:,2],derV,K[:,1],D[:,1],G[:,0],K[:,1],g['m'])
    k[[0,2]]*=-2/(1+K0);k[1]*=-1
    return k+core
def small(G,g,a,N,steps):
    # Integrales de dos bordes de anchura 1/8 para dos cortes interiores.
    S=(1+K0)*G[:,0]+G[:,1];L=K0*G[:,0]+G[:,1]
    Z=np.hstack((G[:,0]-L,G[:,2],L,G[:,0]))
    edges=np.zeros((3,3),ld)
    for j,start in [(0,0.),(steps-1,.875)]:
        w=g['diag']*zed(-(N+j)*g['phi']).astype('D')*zed(N*g['phi']).astype('D')
        lo=w@Z;hi=(w*a[:,0].conj())@Z
        for s in [start+(.5-.5/np.sqrt(3))/8,start+(.5+.5/np.sqrt(3))/8]:
            u,v,l,r=np.split(((1-s)*lo+s*hi)[None,:],4,axis=1)
            e=C*dt*(.5 if g['m']==1 else .25)/8
            edges[0]+=e*pair(u,v).real
            if g['m']==1:edges[1]+=C*dt*pair(l,r).imag/8
            edges[2]+=e*(dt*(N+j+s)-center)*pair(u,v).real
    return edges
def run(d,tab,rank,eta,m,reference):
    field='chi' if m==100 else 'Phi';N=900000
    pp=np.load(d/'p.npy');p=pp.ravel()
    q=np.load(d/(field+'.npy'))
    g=build_grid(pp,m)
    def ramp(u):
        v=np.clip(u,0,1)
        return v*v*(3-2*v)
    mask=ramp((p-p[0])/(pp[2,0]-p[0]))*ramp((p[-1]-p)/(p[-1]-pp[-3,-1]))
    assert mask[0]==0 and mask[-1]==0
    q*=np.asarray((1-bm(p,m))*mask,float)[:,None,None,None]
    G,a,der,part=prepare(pp,q,g,N,0)
    all_=np.ones(len(G),bool)
    K,D=apply(tab,g,rank,eta,G,all_,all_,a)
    T,core=total(G,der,a,g,K,D,N)
    V=reverse(pp,q,g,a,tab,K,D,G,N,core)
    del K,D,part
    steps=128
    # Una sola vez se sintetiza el bloque sin la ventana de prueba para el contraste de cortes.
    bare=np.load(d/(field+'.npy'))
    orig,_,_,_=prepare(pp,bare,g,N,1)
    cuts=small(orig,g,a,N,steps)
    direct=np.array(reference[field]['suma_128'],ld)
    cut=np.array(reference[field]['total'],ld)-np.array(reference[field]['final_128'],ld)
    print('transpuesta',field,decimal((V-T)[2]),'extremos',decimal((T-reference[field]['total'])[2]),flush=True)
    return dict(cerrada=T,transpuesta=V,desvio_por_transponer=V-T,
        desvio_por_cerrar=T-reference[field]['total'],
        bordes_fraccionarios=cuts,interior_directo=direct-cuts,interior_resta=cut-cuts)
def main():
    d=Path(sys.argv[1]);ev=Path(sys.argv[2]);i=int(sys.argv[3])
    rank,eta=[(30,.27),(36,.25)][i-1]
    ref=data(ev/('LIBRE_%d.json'%i))['datos']
    with tempfile.TemporaryDirectory() as tmp:
        tab=compile_tree(tmp)
        r={k:run(d,tab,rank,eta,m,ref) for m,k in [(100,'chi'),(1,'Phi')]}
    r['suma']={k:r['chi'][k]+r['Phi'][k] for k in r['chi']}
    save(ev/('EXTREMOS_%d.json'%i),dict(orden_filas=['E','Q','M'],orden_columnas=tags+['adelantada-original'],
        alcance='Cierre artificial en los primeros y últimos dos paneles. Derivada transpuesta para el término con d. Bordes en la malla original. Sin cota uniforme.',
        datos={f:{k:decimal(z) for k,z in q.items()} for f,q in r.items()}))
if __name__=='__main__':main()
