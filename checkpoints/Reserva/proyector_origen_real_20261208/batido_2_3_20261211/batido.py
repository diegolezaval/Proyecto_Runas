"""Finite-cut modal beat and physical balance in the native FV geometry."""
import sys, math, hashlib, json, ctypes as ct, subprocess, tempfile
from pathlib import Path
from fractions import Fraction as Q
import numpy as np
import mpmath as mp
from mpmath import iv
mp.mp.dps=95; iv.dps=83
I=iv.mpf
B=Path('checkpoints/Reserva/proyector_origen_real_20261208')
HERE=Path(__file__).resolve().parent
BASE='f7c5f2e34639b17044732bec05d789baad0258f8'
L2=['.01236402367318890412','.01236402367318890414']
h=I('.001')
C=4*iv.pi*3600*40
origin=I('536.790844189821975')
ii=iv.mpc(0,1)
low=lambda x:mp.mpf(x._mpi_[0])
high=lambda x:mp.mpf(x._mpi_[1])
def bounds(x):return [math.nextafter(float(low(x)),-math.inf),math.nextafter(float(high(x)),math.inf)]
def span(z):return dict(real=bounds(z.real),imag=bounds(z.imag),modulo=bounds(abs(z)))
def cj(a):return iv.mpc(a.real,-a.imag)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def deps(repo):
    for k,v in read(HERE/'BASE.json').items():
        if sha(repo/k)!=v:raise ValueError(k)
def shared_lib(repo,td):
    lib=td/'formas.so'
    subprocess.run(['cc','-O2','-fPIC','-shared','-ffp-contract=off',
        '-I',str(repo/B/'tercer_modo_fisico_20261210'),'-I',str(repo/B/'borde_superior_flujo_20261208'),
        str(HERE/'segundo_fv.c'),'-o',str(lib),'-lquadmath','-lm'],check=True)
    s=ct.CDLL(str(lib)); i=ct.c_int; p=ct.c_char_p
    D=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    s.sturm.argtypes,s.sturm.restype=[i,p,p,p,p],i
    s.shape2.argtypes,s.shape2.restype=[i,i,p,p,D],i
    s.eigen.argtypes,s.eigen.restype=[i,p,p,D],i
    s.projection.argtypes,s.projection.restype=[D,i,i,D],i
    s.collar.argtypes,s.collar.restype=[ct.c_double,ct.c_double,D,D,D,D],None
    return s
def project(x,mode,rate):
    a=list(map(I,x))
    qR,qI,vR,vI=(a[0],a[1],a[3],a[4]) if mode=='Phi' else (a[2],I(0),a[5],I(0))
    return {s:iv.mpc((qR+s*vI/rate)/2,(qI-s*vR/rate)/2) for s in [-1,1]}
def theta(l,m):
    x=h*iv.sqrt(6400+m*m+I(l))/2
    return 2*iv.atan2(x,iv.sqrt(1-x*x))
def freq_coeff(uv,vv,shapes,rates,field):
    # Coefficients of the complex products before taking Re or Im.
    # Keys are integer combinations of theta3 and theta2.
    E={}; J={}
    for i in (0,1):
        for s,a in uv[i].items():
            for t,b in uv[1-i].items():
                e=shapes[i]; f=shapes[1-i]
                kk=(-s,t) if i==0 else (t,-s)
                E[kk]=E.get(kk,0)+cj(ii*s*rates[i]*a)*(e[0]+e[1])*b*(f[1]-f[0])
                J[kk]=J.get(kk,0)+cj(a)*e[0]*b*f[1]
    def m(key,opt):
        k=tuple(-i for i in key)
        return (opt[key]+cj(opt[k]))/2 if opt is E else (opt[key]-cj(opt[k]))/(2*ii)
    return {k:(C*(1 if field=='Phi' else I('.5'))*m(k,E),2*C*m(k,J) if field=='Phi' else iv.mpc(0))
            for k in [(-1,1),(1,1)]}
def expi(x):
    return iv.mpc(iv.cos(x),iv.sin(x))
def primitive(fc,x):
    # Fhat to P and to its average over the two neighboring time nodes.
    sh=iv.sin(x/2);ch=iv.cos(x/2)
    A=-ii*h*ch/(2*sh)*fc
    P=h*fc/(2*ii*sh)*expi(x/2)
    return A,P
def endpoints_two(n,components):
    # J[n+1]-J[n]=h P[n] and the full weighted identity [gA-J].
    zedge=I(0); zJ=I(0)
    for w,A,P in components:
        z=expi(n*w)
        zedge+=2*(z*A).real
        zJ+=2*(z*h*P*expi(-w/2)/(2*ii*iv.sin(w/2))).real
    return ((origin+h*n)*zedge,zJ)
def direct_at(faces,a,b,rates,field,n,angles):
    vals=[]
    for m,data in enumerate((a,b)):
        r=iv.mpc(0);v=iv.mpc(0)
        for s,coef in data.items():
            z=coef*expi(s*angles[m]*n)
            r+=z;v+=ii*s*rates[m]*z
        vals.append((r,v))
    e,f=faces; u,du=vals[0]; v,dv=vals[1]
    E=C*(1 if field=='Phi' else I('.5'))*((cj(du)*v).real*(e[0]+e[1])*(f[1]-f[0])
          +(cj(dv)*u).real*(f[0]+f[1])*(e[1]-e[0]))
    Q=2*C*(e[0]*f[1]-f[0]*e[1])*(cj(u)*v).imag if field=='Phi' else I(0)
    return E,Q
def contains0(z):
    return low(z)<=0<=high(z)

def measure(d3,states,F2):
    shape3=list(map(I,d3['caras_fisicas_por_unidad_de_proyeccion']))
    out={}; signed={}; count=0
    for n,z in states.items():
        rows=dict(proyecciones_segundo=list(map(bounds,z)))
        for f,m in [('Phi',1),('chi',100)]:
            a,b=[theta(d,m) for d in (d3['delta_lambda'],L2)]
            rates=[iv.sin(a)/h,iv.sin(b)/h]
            span3=I(d3['delta_lambda']); span2=I(L2)
            sh=h*h*(span2-span3)/(4*iv.sin((a+b)/2))
            diff=2*iv.atan2(sh,iv.sqrt(1-sh*sh))
            w=[diff,a+b]
            assert high(abs(a-theta(['0','1.600000000001e-9'],m)))<mp.mpf('5e-12')
            assert low(theta('194.20',m)-a)>mp.mpf('1e-4')
            assert low(a-theta('-6400',m))>mp.mpf('.01')
            assert low(a+theta('-6400',m))>mp.mpf('.01')
            p3,p2=project(d3['pulsos'][n]['proyecciones_firmadas_q_v'],f,rates[0]),project([bounds(x) for x in z],f,rates[1])
            ps=[shape3,F2]
            coef=freq_coeff([p3,p2],None,ps,rates,f)
            E,Qc=coef[-1,1]; AA=primitive(E,diff)[0]
            assert low(abs(AA))>0
            fw=[coef[k] for k in [(-1,1),(1,1)]]
            comp=[(x,*primitive(pair[0],x)) for x,pair in zip(w,fw)]
            cuts=[]
            for aa,bb in [(300000,300013),(300011,300029),(12932101,12932117)]:
                ba,ja=endpoints_two(aa,comp);be,je=endpoints_two(bb,comp)
                partial=[]
                for k in range(aa,bb+1):
                    F=direct_at(ps,p3,p2,rates,f,k,(a,b))
                    for idx in (0,1):
                        hz=2*sum((expi(k*th)*co[idx]).real for th,co in zip(w,fw))
                        assert contains0(F[idx]-hz)
                        count+=1
                    partial.append((origin+h*k)*F[0]/(2 if k in [aa,bb] else 1))
                direct=h*sum(partial)
                moment=be-ba-je+ja
                assert contains0(moment-direct),(n,f,aa,bb)
                cuts.append(dict(n=[aa,bb],borde_inicial_firmado=bounds(-ba),borde_final=bounds(be),
                            resto=bounds(ja-je),momento=bounds(moment),directo=bounds(direct)))
            zero={-1:iv.mpc(0),1:iv.mpc(0)}
            removed=freq_coeff([zero,p2],None,ps,rates,f)
            for k in removed:
                assert all(high(abs(a))==0 for a in removed[k])
            rows[f]=dict(omega=bounds(diff),coef_A_E=span(AA),coef_F_E=span(E),
                coef_A_Q=span(primitive(Qc,diff)[0]) if f=='Phi' else 0,
                controles=cuts,coeficiente_cruce_despues_de_proyectar_q_y_v=0)
            signed[n,f]=AA
        assert rows['chi']['omega'][1]<rows['Phi']['omega'][0]
        out[n]=rows
    d={f:span(signed['adelantada',f]-signed['original',f]) for f in ('Phi','chi')}
    return dict(pulsos=out,contraste_firmado_A=d,controles_de_coeficiente_vs_flujo=count)
def main(repo,raw,alt=False):
    deps(repo)
    corrected=read(repo/B/'separacion_ligado_real/correccion_fuerza/FUERZAS.json')
    d3=read(repo/B/'tercer_modo_fisico_20261210/RESULTADO.json')
    rec=read(raw/'HUELLAS.json')
    setup=(80000,1120,16) if alt else (70000,800,24)
    with tempfile.TemporaryDirectory() as td:
        lib=shared_lib(repo,Path(td))
        for R in [14000,20000]:
            for x,expected in zip(L2,[2,1]):
                assert mp.mpf(x)>mp.mpf(3200)/(3*R*R+3*R+1)
                assert all(lib.sturm(R,x.encode(),x.encode(),q,q)==expected for q in (b'0',b'1'))
        for row in ([1600000,'1.599999999999e-9','1.600000000001e-9',3],[20000,'194.20','194.20',1],[20000,'194.21','194.21',0]):
            assert row in d3['semieje_pruebas_inercia']
        v=np.empty(6)
        assert lib.shape2(*setup[:2],*(q.encode() for q in L2),v)
        norm,left,right=[I(q.tolist()) for q in v.reshape(3,2)]
        states={}
        for n in ('original','adelantada'):
            p=raw/n/'tau600.npz'; assert sha(p)==rec['sha256_miembros'][n+'/tau600.npz']
            v=[]
            with np.load(p,allow_pickle=False) as z:
                assert float(z['tau'])==600
                for k in ('q','v'):
                    a=z[k]; digest=hashlib.sha256(a.tobytes()).hexdigest()
                    assert digest==corrected[n]['retomas']['600']['sha256_'+k]==rec['ramas'][n]['sha256_campos_retoma'][k]
                    for col in a[:,1:]:
                        t=np.empty(2)
                        assert lib.projection(np.ascontiguousarray(col),len(col),setup[2],t)
                        v.append(I(t.tolist()))
            states[n]=v
    x=measure(d3,states,[left,right])
    x.update(base=BASE,configuracion=setup,delta_segundo=L2,norma=bounds(norm),caras_FV_segundo=[bounds(left),bounds(right)],
             nuevo_cargo_incidente=0,cruce_modal_tras_proyectar_fuente_libre=0)
    return x
if __name__=='__main__':
    assert not sys.flags.optimize
    print(json.dumps(main(*map(Path,sys.argv[1:3]),alt='alternativo' in sys.argv[3:]),indent=2,sort_keys=True))
