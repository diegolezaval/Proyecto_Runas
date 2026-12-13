"""Sensibilidad en los cortes históricos de una misma parte del perfil de masa de χ.
Cálculo de centros de referencia. No extrapola y no encierra las fuerzas posteriores."""
import sys,ctypes as ct,tempfile,subprocess,json,hashlib
from pathlib import Path
import numpy as np
R,raw,run,ev=map(lambda x:Path(x).resolve(),sys.argv[1:])
B=R/'checkpoints/Reserva/proyector_origen_real_20261208'
at=B/'complemento_flujo_20261212/adjunto'
sys.path[:0]=[str(at),str(B.parent/'proyector_espacial_20261207'),str(B.parent/'calibracion_ciega_lector_20261207')]
import salto900 as z,modos
from estatico import read,save
def avg(x):return (np.longdouble(x[0])+np.longdouble(x[1]))/2
def asld(x):return np.longdouble(str(z.mp.nstr((z.hi(x)+z.lo(x))/2,38)))
def cx(x):return [float(x.real),float(x.imag)]
ld=np.longdouble;cd=np.clongdouble
theta=asld(z.theta0);beta=asld(z.beta);w=asld(z.w0);pi=asld(z.iv.pi)
sign=asld(z.D[1]);b=asld(z.b);rho=asld(z.r);gap=asld(z.delta/z.r)
H,Hp,Fp=map(asld,z.reader(z.I('4e-9'),'constante')[:3])
C=4*pi*60**2*40
m=modos.all_modes()
V=np.ascontiguousarray([r['vec'] for r in m]);W=np.ascontiguousarray([r['weights'] for r in m])
D=np.array([[r['rho'],r['norm'],*r['tip']] for r in m])
ref=read(B/'separacion_ligado_real/correccion_fuerza/FUERZAS.json')
g,mm=map(ld,ref['acoplamientos_malla'][3:])
face3=np.array([avg(row) for row in read(B/'balance_B_corregido_20261212/evidencia/FUENTES_LEJANAS.json')['caras_modo_3']],ld)
f3=read(B/'tercer_modo_fisico_20261210/RESULTADO.json')
delta3=avg(f3['delta_lambda'])
def weights(n):
    j=np.arange(n,dtype=ld);u=ld(0);x=ld(1);v=(3*j*j+3*j+1)/192000
    a=np.zeros(n,ld)
    for k in range(n):
        a[k]=x
        u+=(delta3*v[k]-ld(1)/60)*x
        x+=40*u/((k+1)**2)
    a[1::2]*=-1
    return a*v/avg(f3['norma'])
def one(lib,tag,dly,coeff):
    q=np.load(raw/tag/'cara_r60.npy');p=np.load(raw/tag/'proyeccion_aux.npy')
    if dly:
        with np.load(raw/tag/'empalme.npz') as j:p[384000]+=j['salto_q'].T.ravel()
    with np.load(run/tag/'historia.npz') as j:
        y=np.concatenate([q[:-1],j['caras']])
        u=np.concatenate([p[:-1],j['aux']]);a3=j['p3'][:,2]
    pp=a3*np.exp(1j*theta*(600000+np.arange(len(a3),dtype=ld)))
    out={}
    for t in (600,700,800,900):
        a=raw if t==600 else run
        with np.load(a/tag/('tau%d.npz'%t)) as j:
            for key in ('q','v'):
                assert hashlib.sha256(j[key].tobytes()).hexdigest()==ref[tag]['retomas'][str(t)]['sha256_'+key]
            Q,E=[j[key][:,1:].astype(ld) for key in ('q','v')]
        nt=t*1000+dly
        hist=np.zeros((6,2),ld)
        lib.historia(nt,y[:nt],u[:nt],V,hist)
        hist=np.exp(-1j*theta*dly)*(hist[[2,5],0]+1j*hist[[2,5],1])-face3*np.sum(pp[:(t-600)*1000],dtype=cd)
        ar,ai,chi=Q;vr,vi,vc=E
        density=ar*ar+ai*ai;dd=2*(ar*vr+ai*vi)
        S=-(g+mm*chi)*density;T=-mm*vc*density-(g+mm*chi)*dd
        n=len(chi);rhs=np.zeros((6,n))
        rhs[:4]=[chi,vc,S/10000,T/10000]
        tab=np.zeros((6,8),ld);stats=np.zeros((2,3),ld)
        assert lib.calculo(2200000,n,rhs,D,V,W,tab,stats)==1
        proj=rhs@coeff[:n]
        obs=tab[:,4:6]-proj[:,None]*face3/(6400+delta3)
        ini=tab[0,6:8]-proj[0]*face3
        tm=np.exp(1j*theta*(1000*t))
        def val(y,dy):
            return (y[1]-dy*y[3])-1j*w*(y[0]-dy*y[2])
        cases=[]
        for flag in [0,1]:
            L,RR=hist+tm*(ini/2+1000*val(obs,flag))
            N=RR-b*L
            SN=(1-b)*tm*1000*val(tab[:,0],flag)
            Z=(Hp*N+H*SN-Fp*L)/(pi*np.sqrt(beta))
            A=-N*np.sqrt(beta)/(pi*sign)
            cases.append((A,Z))
        out[t]=cases;print(tag,t,flush=True)
    return out
def main():
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'c.c';so=src.with_suffix('.so')
        src.write_text((at/'estatico.c').read_text().replace('n>63000','n>80000'))
        subprocess.run(['cc','-fPIC','-shared','-O3','-ffp-contract=off',src,'-o',so,'-lquadmath','-lm'],check=True)
        lib=ct.CDLL(str(so))
        A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
        L=np.ctypeslib.ndpointer(dtype=ld,flags='C_CONTIGUOUS')
        lib.historia.argtypes=[ct.c_int,A,A,A,L];lib.historia.restype=None
        lib.calculo.argtypes=[ct.c_int,ct.c_int,A,A,A,A,L,L];lib.calculo.restype=ct.c_int
        coeff=weights(80000)
        x=one(lib,'original',0,coeff)
        y=one(lib,'adelantada',384000,coeff)
    out={}
    for t in x:
        row={}
        for k,name in enumerate(['libre','con_frontera']):
            A,Z=x[t][k];F,G=y[t][k]
            prod=np.conj(G-Z)*F+np.conj(Z)*(F-A)
            obs={}
            for j in [0,4]:
                s=ld('1.28e-19')*4**j/gap;r=np.sqrt(s)
                J=s/(1+s)-np.log1p(s)/2+1j*(np.arctan(r)-r/(1+s))
                obs[str(j)]=float(2*C*ld('1e-6')*w*pi/rho*(prod*J).real)
            row[name]=dict(A=[cx(A),cx(F)],Z=[cx(Z),cx(G)],M=obs)
        out[str(t)]=row
        print(t,row['libre']['M'],row['con_frontera']['M'])
    limits=read(ev/'UMBRAL.json')['envolvente_M']
    for j in ('0','4'):
        lo,hi=map(float,limits[j]['resta'])
        assert lo<out['900']['libre']['M'][j]<hi
    spans={}
    for k in ('libre','con_frontera'):
        spans[k]={}
        for j in ('0','4'):
            v=[o[k]['M'][j] for o in out.values()]
            spans[k][j]=max(v)-min(v)
    save(ev/'CORTES.json',dict(tabla=out,amplitud_entre_cortes=spans,
       alcance='Valor principal con centros estáticos de χ y regla nativa. Se cambia sólo la retoma. Cola observada desde 900 en todos los casos. Sin radio de la variación futura.'))
if __name__=='__main__':main()
