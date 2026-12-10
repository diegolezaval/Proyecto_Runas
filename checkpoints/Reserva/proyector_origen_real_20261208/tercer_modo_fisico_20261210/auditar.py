"""Recompute the free third mode from native snapshots, without evolving M2."""
import ctypes as ct, hashlib, json, math, sys, subprocess, tempfile
from pathlib import Path
from fractions import Fraction as F
import numpy as np
import mpmath as mp
from mpmath import iv
from momento import bound,C,dt
assert not sys.flags.optimize
I=iv.mpf
here=Path(__file__).resolve().parent
baseid='357d219b952e12621de5b234b9fc091c93d0a26c'
gl,gu='7.32486054906e-7','7.32486054908e-7'
lo=lambda x:mp.mpf(x._mpi_[0])
hi=lambda x:mp.mpf(x._mpi_[1])
up=lambda x:math.nextafter(float(hi(x)),math.inf)
def bounds(x):return [math.nextafter(float(lo(x)),-math.inf),up(x)]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def states(root,base):
    meta=json.loads((root/'HUELLAS.json').read_text())
    raw=json.loads((base/'PAR_RECIBO.json').read_text())['huellas_y_tiempos']['abierto']
    corrected=json.loads((base/'separacion_ligado_real/correccion_fuerza/FUERZAS.json').read_text())
    for fname,digest in meta['sha256_miembros'].items():assert sha(root/fname)==digest,fname
    for name in ('original','adelantada'):
        src=root/name; n=meta['ramas'][name]
        assert all(raw[name]['sha256'][p]==v for p,v in n['sha256_archivos_adquisicion'].items())
        tr=np.load(src/'cara_r60.npy',mmap_mode='r',allow_pickle=False)
        aux=np.load(src/'proyeccion_aux.npy',allow_pickle=False)
        with np.load(src/'tau600.npz',allow_pickle=False) as f:
            assert float(f['tau'])==600
            q,v=[f[key] for key in ('q','v')]
        for key,a in [('q',q),('v',v)]:
            assert hashlib.sha256(a.tobytes()).hexdigest()==n['sha256_campos_retoma'][key]==corrected[name]['retomas']['600']['sha256_'+key]
        assert np.array_equal(tr[-1],q[:,2400:2402].T)
        assert tr.shape[0]==n['filas']==aux.shape[0]
        start=n['tau_inicial']; rows=tr.shape[0]-1
        assert rows==1000*(600-start)
        if name=='adelantada':
            with np.load(src/'empalme.npz',allow_pickle=False) as z:
                idx=384000
                assert np.array_equal(aux[idx],z['pre'][6:12])
                aux[idx]+=z['salto_q'].T.ravel()
        signed=hashlib.sha256(tr[:-1].tobytes())
        signed.update(aux[:-1].tobytes())
        yield name,np.ascontiguousarray(np.vstack([q,v])[:,1:]),dict(inicio_tau=start,filas_prefijo=rows,
            indice_empalme=384000 if name=='adelantada' else None,sha256_prefijo_cara_y_aux_con_empalme=signed.hexdigest())

def control_primitive():
    # Test the signed identity on arbitrary discrete cuts, rather than cycles.
    # Real scalar field; rational values avoid roundoff and are not retoma data.
    s=list(map(F,(0,7,-3,1,8,-2,5,11,4,-7)))
    q=[(F(-101,100)*x,x) for x in s]; B=[(q[j][1]*q[j+1][1]-q[j][0]*q[j+1][0])/2 for j in range(len(q)-1)]
    for a,b in ((1,2),(2,6),(1,8),(3,7)):
        w={j:(F(j)-F(19,7))*(F(1,2) if j in (a,b) else 1) for j in range(a,b+1)}
        left=sum(w[j]*sum((-1 if k==0 else 1)*q[j][k]*(q[j+1][k]-q[j-1][k])/2 for k in (0,1)) for j in range(a,b+1))
        right=w[b]*B[b]-w[a]*B[a-1]-sum((w[j+1]-w[j])*B[j] for j in range(a,b))
        assert left==right
    return 4

def go(repo,root,n,degree):
    for p,v in json.loads((here/'BASE.json').read_text()).items():assert sha(repo/p)==v,p
    reserve=repo/'checkpoints/Reserva'; base=reserve/'proyector_origen_real_20261208'; b=base/'borde_superior_flujo_20261208'
    for path in [b,reserve/'calibracion_ciega_lector_20261207',reserve/'proyector_espacial_20261207']:
        sys.path.insert(0,str(path))
    from gap import gain
    from modos import all_modes
    mp.mp.dps=65
    modes=all_modes()
    mp.mp.dps=95; iv.dps=82
    with tempfile.TemporaryDirectory() as td:
        libpath=str(Path(td)/'eigen.so')
        subprocess.run(['cc','-O2','-shared','-fPIC','-ffp-contract=off','-I',str(b),str(here/'espectral.c'),'-o',libpath,'-lquadmath','-lm'],check=True)
        lib=ct.CDLL(libpath)
        B=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
        i,s,d=ct.c_int,ct.c_char_p,ct.c_double
        lib.sturm.argtypes,lib.sturm.restype=[i,s,s,s,s],i
        lib.eigen.argtypes,lib.eigen.restype=[i,s,s,B],i
        lib.projection.argtypes,lib.projection.restype=[B,i,i,B],i
        lib.collar.argtypes,lib.collar.restype=[d,d,B,B,B,B],None
        tests=[(1600000,'1.599999999999e-9','1.600000000001e-9',3),(2000000,'1.599999999999e-9','1.600000000001e-9',3)]
        for N in (800000,1000000):tests.extend([(N,gl,gl,3),(N,gu,gu,2)])
        for x,c in [('6.32486054907e-7',3),('8.32486054907e-7',2),('.01236',2),('.01237',1),('194.20',1),('194.21',0)]:
            tests.append((800000 if x.endswith('e-7') else 20000,x,x,c))
        for N,a,z,c in tests:
            assert mp.mpf(a)>mp.mpf(3200)/(3*N*N+3*N+1)
            assert [lib.sturm(N,a.encode(),z.encode(),g,g) for g in (b'0',b'1')]==[c,c],(N,a,z,c)
        delta=I([gl,gu]); u=1+delta/3200
        rho=-1/(u+iv.sqrt((u-1)*(u+1)))
        K1,K2,D=gain(rho); kap=gain(I(-1))[0]
        assert lo(D)>mp.mpf('1.4e-5') and hi(abs(K1))<mp.mpf('1.01')
        shape=np.empty(6); assert lib.eigen(n,gl.encode(),gu.encode(),shape)
        norm,L,R=map(lambda z:I(z.tolist()),shape.reshape(3,2))
        signed_num=R-K2*L
        for mode in modes:
            box=np.empty(2)
            lib.collar(mode['rho'],mode['norm'],mode['vec'],mode['weights'],mode['tip'],box)
            signed_num-=(I(mode['vec'][160])-K2*I(mode['vec'][159]))*I(box.tolist())
        res=signed_num/(D*norm)
        # In exact algebra P=e e* normalized. P(I-P)=0, and the reader gain
        # has no pole here (D>0), so the free residue after P removal is zero.
        # Compute the unsubtracted projected and physical amplitudes to check
        # that the null test is not a no-signal control.
        out=dict(base=baseid,delta_lambda=[gl,gu],semieje_pruebas_inercia=tests,grado=degree,celdas=n,
            norma=bounds(norm),ganancia_lector=bounds(res),D=bounds(D),K1=bounds(K1),
            caras_fisicas_por_unidad_de_proyeccion=[bounds(L/norm),bounds(R/norm)],
            cortes_primitiva_exactos=control_primitive(),
            residuo_modo_libre_tras_I_menos_P='0 (exacto, q y v; P²=P; D no nulo)',pulsos={})
        terminal=json.loads((base/'terminal_firmado_20261208/TERMINAL.json').read_text())
        prior=json.loads((base/'curvatura_weyl_20261209/CRUCE.json').read_text())
        total=I(0)
        for name,data,clocks in states(root,base):
            co=[]
            for col in data:
                p=np.empty(2)
                assert lib.projection(col,len(col),degree,p)
                co.append(I(p.tolist()))
            report=dict(prefijo=clocks,proyecciones_firmadas_q_v=list(map(bounds,co)))
            part=I(0)
            for field,m,ga in [('Phi',1,I(1)),('chi',100,I('.5'))]:
                mu=6400+m*m+delta
                x=dt*iv.sqrt(mu)/2; x0=dt*iv.sqrt(6400+m*m)/2
                theta=2*iv.atan2(x,iv.sqrt(1-x*x))
                theta0=2*iv.atan2(x0,iv.sqrt(1-x0*x0))
                gap_sine=dt**2*delta/(4*iv.sin((theta+theta0)/2))
                g=2*iv.atan2(gap_sine,iv.sqrt(1-gap_sine**2))
                rate=iv.sin(theta)/dt
                assert hi(abs(K1-kap)/iv.sqrt(g))<mp.mpf('13.3')
                qr,qi,vr,vi=(co[0],co[1],co[3],co[4]) if m==1 else (co[2],I(0),co[5],I(0))
                factors=[iv.mpc((qr+sg*vi/rate)/2,(qi-sg*vr/rate)/2) for sg in (-1,1)]
                amp=[abs(z*res) for z in factors]; a=sum(amp)
                assert all(lo(x)>0 for x in amp)
                A2=I(prior['pulsos'][name][field]['A2_con_corte'])
                t=bound(terminal['pulsos'][name][field],A2,a,g,field)
                part+=sum(t.values())
                row=dict(brecha=bounds(g),lector_modulos_por_signo=list(map(bounds,amp)),
                         cotas_cruce={k:up(x) for k,x in t.items()})
                # Physical signed self flux is a temporal difference; charge
                # is identically zero for the real spatial eigenvector.
                face_shape=(R/norm)**2-(L/norm)**2
                assert lo(abs(face_shape))>0
                signed_C=C*ga/2*face_shape
                moduli=[abs(z) for z in factors]
                row['Q_propia']=0
                row['modulo_armonico_2theta_primitiva_fisica']=bounds(abs(signed_C)*moduli[0]*moduli[1])
                row['modulo_armonico_2theta_primitiva_en_lector_sin_separar']=bounds(C*ga/2*abs(1-K1*K1)*amp[0]*amp[1])
                assert lo(abs(iv.cos(theta)))>0
                report[field]=row
            total+=part;report['cruce_cortes_arbitrarios']=up(part);out['pulsos'][name]=report
        out['cruce_cortes_arbitrarios']=up(total)
        out['no_asignado_redondeo_seguro']='6.58154e-6'
        if hi(total)>=mp.mpf('7.21e-12'):
            raise ArithmeticError(json.dumps(out))
        assert mp.mpf(prior['presupuesto_no_asignado'])-hi(total)>mp.mpf(out['no_asignado_redondeo_seguro'])
        return out

if __name__=='__main__':
    root,archive=map(Path,sys.argv[1:3])
    n,deg=map(int,sys.argv[3:]) if len(sys.argv)>3 else (400000,24)
    assert (n,deg) in [(400000,24),(320000,16)]
    print(json.dumps(go(root.resolve(),archive.resolve(),n,deg),indent=2,sort_keys=True,allow_nan=False))
