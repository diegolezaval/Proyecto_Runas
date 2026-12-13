"""Observaciones estáticas para la retoma de 900, sin reutilizar las de 600."""
from pathlib import Path
import sys
R,raw,run,out=map(lambda x: Path(x).resolve(),sys.argv[1:])
B=R/'checkpoints/Reserva/proyector_origen_real_20261208'
at=B/'complemento_flujo_20261212/adjunto'
sys.path[:0]=[str(at),str(B.parent/'proyector_espacial_20261207'),str(B.parent/'calibracion_ciega_lector_20261207')]
from estatico import *
import modos
ld=np.longdouble
def arriba(x):return str(ld(x)*(1+ld('1e-11'))+ld('1e-28'))
def main():
    assert __debug__ and np.finfo(ld).nmant>=63
    m=modos.all_modes()
    V=np.ascontiguousarray([r['vec'] for r in m]);W=np.ascontiguousarray([r['weights'] for r in m])
    D=np.array([[r['rho'],r['norm'],*r['tip']] for r in m])
    info=[[float(x) for x in [*r,t[0],t[-1],t[159],t[160]]] for t,r in zip(V,D)]
    A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    L=np.ctypeslib.ndpointer(dtype=ld,flags='C_CONTIGUOUS')
    with tempfile.TemporaryDirectory() as tmp:
        src=(at/'estatico.c').read_text()
        assert src.count('n>63000')==1
        c=Path(tmp)/'nuevo.c';c.write_text(src.replace('n>63000','n>80000'))
        so=c.with_suffix('.so')
        subprocess.run(['cc','-fPIC','-shared','-O3','-ffp-contract=off',c,'-o',so,'-lquadmath','-lm'],check=True)
        lib=ct.CDLL(str(so));f=lib.calculo;f.argtypes=[ct.c_int,ct.c_int,A,A,A,A,L,L];f.restype=ct.c_int
        hist=lib.historia;hist.argtypes=[ct.c_int,A,A,A,L];hist.restype=None
        z=dict(modos=info,historia={},p3={},L1={},dif_ab={},retomas=[])
        mat=np.zeros((6,80000))
        hashes=read(B/'residuos_abiertos_20261208/RESULTADO.json')['huellas_input']
        ref=read(B/'separacion_ligado_real/correccion_fuerza/FUERZAS.json')
        for j,tag in enumerate(['original','adelantada']):
            a=raw/tag
            for key in ['cara_r60.npy','proyeccion_aux.npy']+(['empalme.npz'] if j else []):
                assert sha(a/key)==hashes[tag+'/'+key]
            Q=np.load(a/'cara_r60.npy');P=np.load(a/'proyeccion_aux.npy')
            if j:
                with np.load(a/'empalme.npz') as jump:
                    assert np.array_equal(jump['pre'][6:12],P[384000])
                    P[384000]+=jump['salto_q'].T.ravel()
            with np.load(run/tag/'historia.npz') as u:
                assert np.array_equal(Q[-1],u['caras'][0]) and np.array_equal(P[-1],u['aux'][0])
                Q=np.concatenate([Q[:-1],u['caras'][:-1]])
                P=np.concatenate([P[:-1],u['aux'][:-1]])
                a3=u['p3'][:,2]
                z['p3'][tag]=[arriba(x) for x in (abs(a3[-1]),abs(u['v3'][2]),np.sum(abs(a3[:-1]),dtype=ld))]
            assert len(Q)==len(P)==900000+384000*j
            l1=np.sum(abs(Q[:,:,2]),dtype=ld)+4*np.sum(abs(P[:,2::3]),dtype=ld)
            assert l1<25 and np.max(abs(V[:,159:161]))<2
            z['L1'][tag]=arriba(l1)
            H=np.zeros((6,2),ld)
            hist(len(Q),Q,P,V,H)
            assert np.max(abs(H[[2,5]]))<.01
            z['historia'][tag]=[[str(x) for x in r] for r in H[[2,5]]]
            with np.load(run/tag/'tau900.npz') as u:
                for i,key in enumerate(['q','v']):
                    X=u[key]
                    assert hashlib.sha256(X.tobytes()).hexdigest()==ref[tag]['retomas']['900']['sha256_'+key]
                    mat[2*j+i,:X.shape[1]-1]=X[2,1:]
        # Las diferencias no se vuelven a redondear a double. Sólo se necesita su suma absoluta.
        x=np.arange(mat.shape[1],dtype=ld)
        w=(x*x+x+ld(1)/3)/1600
        for i in (0,1):
            d=mat[2+i].astype(ld)-mat[i]
            assert np.sum(w*(abs(mat[2+i])+abs(mat[i])))<4
            z['dif_ab'][str(i)]=str(np.sum(w*abs(d))+ld('1e-11'))
        for M in (2200000,2600000):
            tab=np.zeros((6,8),ld);stats=np.zeros((2,3),ld)
            assert f(M,mat.shape[1],mat,D,V,W,tab,stats)==1
            assert np.max(abs(tab[:,0]))<1 and np.max(abs(tab[:,4:]))<.01
            assert np.all(tab[:,1]<1) and np.all(tab[:,2]<8000) and np.all(tab[:,3]<10)
            z['retomas'].append(dict(M=M,pesos=[[str(o) for o in a] for a in stats],
                 datos=[[str(o) for o in a] for a in tab[:4]]))
        print('umbral',z['L1'],z['dif_ab'],z['p3'],flush=True)
        save(out,z)
if __name__=='__main__':main()
