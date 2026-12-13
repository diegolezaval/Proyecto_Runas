"""Comparación en la misma malla de la regla de las muestras y la de campos interpolados."""
from pathlib import Path
import sys
base=Path('checkpoints/Reserva/proyector_origen_real_20261208')
root=Path(sys.argv[1]).resolve()
old=root/base/'continuo_global_20261213'
sys.path.insert(0,str(old/'propio'))
from integral import *
N0=900000
al=(1-K0)/(1+K0);be=-2/(1+K0)
def column(lib,g,pp,raw,i,n,cap=1):
    rank,eta=[(30,.27),(36,.25)][i-1]
    all_=np.ones(len(g['mask']),bool)
    G,a,der,part=prepare(pp,raw,g,n,cap)
    del part
    Q,D=apply(lib,g,rank,eta,G,all_,all_,a)
    orig=total(G,der,a,g,Q,D,n)[0]
    del D
    # Integral de la constante sobre cada una de las dos reglas.
    # Deshacer q K vía z K=K-1 y pasar a K-1/2 sin dividir por 1-z.
    for side in [True,False]:
        test=g['odd']==side;src=~test
        mm=combine(G[src]*g['w'][src,None,None]).astype('D')
        A=a[test,None]
        k=(2+A.real)/3
        v=g['w'][test,None,None]*(.5*mm)
        Q[test]=(Q[test]+(1/3+A.conj()/6)*v)/k-v*.5
    S=(1+K0)*G[:,0]+G[:,1]
    t=g['diag'][:,None]*S
    index=np.stack([combine(t*a),combine(t),combine(t*a.conj())])
    return dict(G=G,K=Q,der=der,B=index,I=orig),a
def add(x,y,sign=1):
    return {key:x[key]+sign*y[key] for key in ('G','K','der','B')}
def cross(l,r,n,m):
    # Parte residual orientada y mitad simétrica de la primitiva.
    # La suma de las dos orientaciones es la interferencia física.
    U=l['G'][:,1];W=r['K'];S=(1+K0)*l['G'][:,0]+U
    J=C*(1 if m==1 else .5)
    E0=pair(U,W[:,2])
    E=J*dt*be*E0.real
    H=J*dt*be*(-center*E0+1j*dt*pair(l['der'],W[:,2])).real
    Q=2*C*dt*pair(U,W[:,0]).imag if m==1 else np.zeros(3,ld)
    v=l['B'];w=r['B']
    def b(t):return .5*(outer(v[t],w[t+1])+outer(w[t],v[t+1])).real
    b0=b(0);b1=b(1)
    p=pair(S,W[:,3]).real
    if l is not r:
        ss=(1+K0)*r['G'][:,0]+r['G'][:,1]
        p=(p+pair(ss,l['K'][:,3]).real)/2
    E-=J*al*(b0+b1)/4
    H-=J*al*((dt*n-center)*b0+(dt*(n+1)-center)*b1+2*dt*p)/4
    return np.stack([E,Q,H])
def block(g,a,F,n,hops):
    G=F['G'];S=(1+K0)*G[:,0]+G[:,1]
    L=K0*G[:,0]+G[:,1]
    Z=np.hstack((G[:,0]-L,G[:,2],L,G[:,0]))
    W=g['diag'].astype('D');X=[]
    for _ in range(hops+1):
        X.append(W@Z);W*=a[:,0].conj()
    U,V,Left,Right=np.split(np.array(X),4,axis=1)
    weights=np.ones((hops+1,1));weights[[0,-1]]=.5
    J=C*dt*(1 if g['m']==1 else .5)
    t=dt*(n+np.arange(hops+1)[:,None])-center
    return np.stack([J*pair(U,weights*V).real,
        2*C*dt*pair(Left,weights*Right).imag if g['m']==1 else np.zeros(3,ld),J*pair(U,weights*t*V).real])
def eval_field(lib,dest,source,other,field,m,i,cap,check,ref):
    pp=np.load(dest/'p.npy')
    g=build_grid(pp,m)
    def get(d):return np.load(d/(field+'.npy'))
    raw=get(source)
    G,a=column(lib,g,pp,raw,i,N0,cap)
    A=cross(G,G,N0,m);result={'base':A,'base_interpolada':G['I'],'cambio_de_regla_base':A-G['I']}
    if ref:
        z=data(old/'evidencia'/('LIBRE_%d.json'%i))['datos'][field]['total']
        assert decimal(G['I'])==z,(field,decimal(G['I']),z)
    print(field,'base',decimal(A[2]),flush=True)
    if other:
        joint=get(other)
        assert joint.shape==raw.shape
        H,a=column(lib,g,pp,joint,i,N0,cap)
        K=add(H,G,-1)
        together=cross(H,H,N0,m)
        Y=cross(K,K,N0,m);Y0=cross(K,G,N0,m);Y1=cross(G,K,N0,m)
        err=together-A-Y-Y0-Y1
        assert np.max(abs(err))<1e-12
        result.update(conjunto=together,conjunto_interpolado=H['I'],cambio_de_regla_conjunto=together-H['I'],
           propio_incremento=Y,incremento_con_base=Y0,base_con_incremento=Y1,
           interferencia=Y0+Y1,cambio_total=together-A,cierre=err)
        print(field,'conjunto',decimal(together[2]),'cambio',decimal((together-A)[2]),flush=True)
        del G,K;G=H;raw=joint;A=together;del H
    if check:
        hops=128
        direct=block(g,a,G,N0,hops)
        del G,a
        H,a=column(lib,g,pp,raw,i,N0+hops,cap)
        second=cross(H,H,N0+hops,m)
        err=A-second-direct
        assert abs(err).max()<2e-12 and abs(err[:2]).max()<5e-15
        result.update(directo_128=direct,final_128=second,desvio_128=err)
        print(field,'128',decimal(err[2]),flush=True)
    for k,v in result.items():
        assert np.isfinite(v).all() and abs(v[:,1]-v[:,0]-v[:,2]).max()<1e-12,k
    return result
def run():
    # repo, directorio de malla, base, conjunto o -, salida, índice, quitar B, control de 128, comparar 600
    dest=Path(sys.argv[2]);source=Path(sys.argv[3])
    other=Path(sys.argv[4]) if sys.argv[4]!='-' else None
    out=Path(sys.argv[5])
    i,cap,check,ref=map(int,sys.argv[6:10])
    with tempfile.TemporaryDirectory() as tmp:
        lib=compile_tree(tmp)
        v={f:eval_field(lib,dest,source,other,f,m,i,cap,check,ref) for f,m in [('chi',100),('Phi',1)]}
    v['suma']={k:v['Phi'][k]+v['chi'][k] for k in v['Phi']}
    save(out,dict(orden_filas=['E','Q','M'],orden_columnas=tags+['adelantada-original'],
        B_retirada=bool(cap),malla=i,inicio=N0,
        alcance='Trapecio de flujos y de su momento. Los valores interpolados son un control. Sin radio físico de todo el continuo.',
        datos={f:{k:decimal(t) for k,t in r.items()} for f,r in v.items()}))
if __name__=='__main__':run()
