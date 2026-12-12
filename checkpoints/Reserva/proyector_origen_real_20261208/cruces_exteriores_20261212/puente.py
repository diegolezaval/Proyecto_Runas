"""Certificado local del cruce entre el corte B y el tramo exterior próximo al borde superior."""
import sys, subprocess, tempfile, ctypes as ct, math, json, hashlib
from pathlib import Path
import numpy as np
import mpmath as mp
from mpmath import iv
from decimal import Decimal
HERE=Path(__file__).resolve().parent
ROOT=Path('checkpoints/Reserva/proyector_origen_real_20261208')
A=ROOT/'banda_abierta_20261211'
C=ROOT/'cruces_banda_20261211'
BASE='9d16ff43590e7c67893ce01ea43e835ff11546c6'
I,Z=iv.mpf,iv.mpc
def read(f): return json.loads(f.read_text())
def digest(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def lo(t):return mp.mpf(t._mpi_[0])
def hi(t):return mp.mpf(t._mpi_[1])
def out(t):
    from auditar import out
    return out(t)
def rect(t):
    return [math.nextafter(float(lo(t)),-math.inf),math.nextafter(float(hi(t)),math.inf)]
def box(r):return I([-hi(r),hi(r)])
def save(f,obj):f.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False,ensure_ascii=False)+'\n')

def library(w):
    target=w/'abierta.so'
    subprocess.run(['c++','-std=c++17','-O2','-shared','-fPIC','-ffp-contract=off',HERE/'salida.cc','-o',target],check=True)
    f=ct.CDLL(str(target)).open_weyl
    f.argtypes=[ct.c_double,ct.c_double,ct.c_int,np.ctypeslib.ndpointer(dtype=np.float64)]
    f.restype=ct.c_int
    return f

def disk(f,u,path=0):
    c=float((lo(u)+hi(u))/2)
    r=math.nextafter(float(hi(abs(u-I(c)))),math.inf)
    data=np.zeros(4)
    if f(c,r,path,data)!=1:raise ArithmeticError((c,r,path))
    z=box(I(float(data[2])))
    return [I(float(x))+z for x in data[:2]]

def weyl(f,a,b):
    # The closed disks enclose the entire subarcs, not just a list of samples.
    n=max(1,int(mp.ceil(hi((b-a)*I(650)/a))))
    X=[[],[]]
    for j in range(n):
        u=a+(b-a)*I([j,j+1])/n
        for t,v in zip(X,disk(f,u)):t.append(v)
    m=[rect(I([min(map(lo,t)),max(map(hi,t))])) for t in X]
    assert m[1][1]<0
    return m,n

def control(f,repo):
    pts=read(repo/ROOT/'semieje_borde_superior_20261208/RESULTADO.json')['muestras_puntuales_no_cubren_bandas']
    rows=[]
    for s in ('.00000075','.000001','.000003125','.00000625','.0000125','.000025','.00005','.000075','.0001'):
        a,b=[disk(f,I(s),p) for p in (0,1)]
        for j in (0,1):
            X=[a[j],b[j]]
            if s in pts:X.append(I(pts[s]['salida']['m_Jost'][j]))
            assert max(map(lo,X))<=min(map(hi,X))
        rows.append(dict(k=s,m=list(map(rect,a)),alternativo=list(map(rect,b)),cotejo_Jost=s in pts))
    return rows

def largo_exterior(c,e,de):
    # Same coefficients as the pinned long-arm jet. New tail majorant in the e disk.
    a=d=I(0)
    for v in c[::-1]:d=d*e+a;a=a*e+v
    r=I('4e-8');q=I('.25')
    assert len(c)==31 and lo(e)>=0 and hi(e)<=hi(q*r)
    n=len(c)
    rr=I('1e10')*q**n/(1-q)
    dr=I('1e10')*q**(n-1)/r*(n/(1-q)+q/(1-q)**2)
    return a+box(rr),(d+box(dr))*de

def full(repo,raw,outdir,w):
    import acotar as ac
    from banda import faces
    import modos
    mp.mp.dps=65
    modes=modos.all_modes()
    mp.mp.dps=95;iv.dps=83
    spec=read(repo/ROOT/'tercer_modo_fisico_20261210/RESULTADO.json')
    modal=dict(spec=spec,faces=faces(repo,spec),qv={})
    for name,p in spec['pulsos'].items():
        a=list(map(I,p['proyecciones_firmadas_q_v']))
        modal['qv'][name]={'Phi':(Z(a[0],a[1]),Z(a[3],a[4])),'chi':(Z(a[2],0),Z(a[5],0))}
    rd=ac.Reader()
    arr,rhs=ac.inputs(raw)
    N=1250000
    dg,a,wg,rt,alt,pars=ac.geometry(N,modes)
    s=ac.lib(w); f=library(w)
    F=ac.filtered(rhs,wg,rt,alt,dg,a)
    nh=F[0].shape[1]
    assert s.filter128(rhs.shape[1],rhs,F[0],F[1])==1
    cv=[[I(float(x)) for x in m['vec'][159:161]] for m in modes]
    large=ac.jets(repo/ROOT/'terminal_firmado_20261208/larga.py',pars[1][0])
    mp.mp.dps=95;iv.dps=83
    vs=np.ascontiguousarray([x['vec'][159:161] for x in modes])
    hist=[ac.prefix(s,q,p,vs) for _,q,p,_ in arr]
    print('Historias verificadas',flush=True)
    checks=control(f,repo)
    def cache(u,v):
        la,lb=(6400*mp.cos(mp.mpf(str(k))/2)**2 for k in (u,v))
        sc=ac.pt([mp.nstr(z,90) for z in ((la+lb)/2,(la-lb)*mp.mpf('.5000001'))])
        mat=np.zeros((2,4,6),dtype=ac.L);end=np.zeros((4,6),dtype=ac.L)
        buf=np.zeros((72,6),dtype=ac.L);ee=np.zeros((81,),dtype=ac.L)
        if s.compact(N,nh,sc,dg,a,wg,F[0],F[1],mat,end,buf,ee)!=1:return
        data=(ac.mpv(sc[0]),ac.mpv(sc[1]),mat,end,buf,ee,ee[9:].reshape(12,6))
        L=6400*iv.cos(I([str(u),str(v)])/2)**2
        assert hi(abs((L-I(data[0]))/I(data[1])))<mp.mpf('1.0000001')
        return data
    def jump(k,m,z):
        # Only the value component of the existing dual arithmetic is used.
        # The zero tangent of the input m is a placeholder, not a bound on Dm.
        raw=ac.sums_for_cell(k,dict(m=m,D_m=[[0,0],[0,0]]),z,rd,large,pars,cv,F[2:],modal,hist,N)
        return {n:{t:{key:[val[key][i] for i in (0,2)] for key in ('caps','signed')} for t,val in p.items()} for n,p in raw.items()}
    def panel(u,v):
        z=cache(u,v)
        if z is None:
            assert v-u>Decimal('1e-8')
            h=(u+v)/2
            panel(u,h);panel(h,v);return
        sub=1
        while (v-u)*32>sub*u:sub*=2
        for j in range(sub):
            left=str(u+j*(v-u)/sub);right=str(u+(j+1)*(v-u)/sub)
            m,ns=weyl(f,I(left),I(right))
            p=jump(I([left,right]),m,z)
            rows.append(dict(k=[left,right],m=m,discos=ns,pulsos=p,eta=str(z[5][0])))
        print('Hasta',v,'intervalos',len(rows),'eta',float(z[5][0]),flush=True)
        if v==Decimal('.000025') or u==Decimal('.00005'):
            izq=v==Decimal('.000025')
            punto='.000025' if izq else '.00005'
            old=read(repo/A/'EXTREMOS.json')[0 if izq else 1]
            assert old['extremo']==punto
            m=[rect(t) for t in disk(f,I(punto))]
            endpoint=jump(I(punto),m,z)
            cnt=0
            for name,fields in endpoint.items():
                for t,d in fields.items():
                    for i,x in zip((0,2),d['signed']):
                        for l,r in zip(x,old['pulsos'][name][t]['signed'][i]):
                            assert max(l[0],r[0])<=min(l[1],r[1])
                            cnt+=1
            assert cnt==32
            save(outdir/('CONTROL.json' if izq else 'CONTROL_DERECHA.json'),dict(weyl=checks,componentes_en_extremo=cnt,salto_extremo=endpoint))
    rows=[]
    edges=[Decimal('7.5e-7')]+[Decimal('2.5e-5')*i/32 for i in range(2,33)]
    for u,v in zip(edges,edges[1:]):panel(u,v)
    save(outdir/'RECINTOS.json',rows)
    rows=[]
    ac.evaluate=largo_exterior
    edges=[Decimal('5e-5')*i/64 for i in range(64,129)]
    for u,v in zip(edges,edges[1:]):panel(u,v)
    save(outdir/'DERECHA.json',rows)

def compute(repo,raw,target):
    assert __debug__ and np.finfo(np.longdouble).nmant>=63
    deps=read(HERE/'FUENTES.json')
    for file,h in deps.items():assert digest(repo/file)==h,file
    sys.path[:0]=[str(repo/r) for r in (A,C,ROOT/'batido_2_3_20261211',ROOT.parent/'proyector_espacial_20261207',ROOT.parent/'calibracion_ciega_lector_20261207')]
    target.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:full(repo,raw,target,Path(t))

if __name__=='__main__':
    compute(*[Path(x).resolve() for x in sys.argv[1:]])
