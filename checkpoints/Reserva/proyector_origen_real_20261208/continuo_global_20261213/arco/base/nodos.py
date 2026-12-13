"""Evaluación por sustitución del sistema adjunto y de la historia en ambas hojas."""
from cotas import *
import numpy as np
import subprocess,ctypes as ct,tempfile
from time import perf_counter
def payload(x):
    return b''.join(mp.nstr(pt(t),44).encode().ljust(64,b'\0') for t in x)
def outbuf(n):return ct.create_string_buffer(n*64)
def values(buf):
    b=buf.raw
    return iter(I(b[j:j+64].split(b'\0')[0].decode()) for j in range(0,len(b),64))
def square(z):return max(hi(z.real)-lo(z.real),hi(z.imag)-lo(z.imag))/2
def readout(z):return mp.nstr(M(z),8)
def coeffs():
    A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    return A
def load(libdir,archivo='abierto.c'):
    dest=Path(libdir)/'abierto.so'
    subprocess.run(['cc','-std=gnu11','-O3','-ffp-contract=off','-fPIC','-shared',Path(__file__).with_name(archivo),'-o',dest,'-lquadmath','-lm'],check=True)
    f=ct.CDLL(str(dest))
    A=coeffs();k=ct.c_int;w=ct.c_uint64;p=ct.c_char_p
    for name,args in [('init',[k,A,A,A]),('prep',[k,k,k,A,A,A,A,A,p]),('history',[k,w,w,p]),('multiply',[p,p])]:
        func=getattr(f,name);func.argtypes=args;func.restype=None
    return f
class Prueba:
    def __init__(self,repo,raw,tmp,J=64000,archivo='abierto.c'):
        root=Path(repo)/'checkpoints/Reserva'
        self.base=B=root/'proyector_origen_real_20261208'
        sys.path[:0]=[str(root/s) for s in ('proyector_espacial_20261207','calibracion_ciega_lector_20261207')]
        import modos
        self.M=ms=modos.all_modes()
        mp.mp.dps=160
        self.f=f=load(tmp,archivo)
        mm=np.array([[v['rho'],v['norm'],*v['tip']] for v in ms])
        self.row=rows=np.ascontiguousarray([v['vec'] for v in ms])
        self.tip=tip=rows[:,159:161].copy()
        self.obs=[list(map(lambda a:I(float(a)),[*x,y[0],y[-1],*a])) for x,y,a in zip(mm,rows,tip)]
        self.weights=weights=np.ascontiguousarray([v['weights'] for v in ms])
        self.J=J
        f.init(J,mm,rows,weights)
        self.init=[]
        self.fuentes=read(B/'balance_B_corregido_20261212/evidencia/FUENTES_LEJANAS.json')
        self.faces=list(map(G3,self.fuentes['caras_modo_3']))
        self.m3=read(B/'tercer_modo_fisico_20261210/RESULTADO.json')
        self.pole=I(self.m3['delta_lambda'])
        hashes=read(B/'residuos_abiertos_20261208/RESULTADO.json')['huellas_input']
        for t,key in enumerate(labs):
            ini=Path(raw)/key
            for g in ['tau600.npz','cara_r60.npy','proyeccion_aux.npy']+(['empalme.npz'] if t else []):
                assert sha(ini/g)==hashes[key+'/'+g]
            with np.load(ini/'tau600.npz') as s:
                q,v=[s[x][:,1:].copy() for x in ('q','v')]
            y=np.load(ini/'cara_r60.npy');proj=np.load(ini/'proyeccion_aux.npy')
            assert np.array_equal(y[-1],q[:,2399:2401].T)
            if t:
                with np.load(ini/'empalme.npz') as sm:
                    assert np.array_equal(proj[384000],sm['pre'][6:12])
                    proj[384000]+=sm['salto_q'].T.ravel()
            assert np.sum(abs(y))+3*np.sum(abs(proj))<19
            buf=outbuf(7)
            f.prep(t,q.shape[1],len(y)-1,q,v,y,proj,tip,buf)
            z=list(values(buf))
            small(z[-1],20)
            self.init.append([a+err(I('1e-31')) for a in z[:6]])
    def hist(self,m,e,theta0):
        coeff=(m*m+1600*e)*h*h*2**126
        n=int(mp.nint(pt(coeff)))
        small(coeff-n,1)
        buf=outbuf(48)
        self.f.history(m,n%(2**64),n>>64,buf)
        num=values(buf)
        def one():
            x,y=next(num),next(num)
            X=int(mp.nint(pt(x)));Y=int(mp.nint(pt(y)))
            small(x-X,'1e-4');small(y-Y,'1e-4')
            return I(X*2**64+Y)/2**110
        z=unit(-theta0)
        return [[ball(one()-z*one(),I('4e-27')) for k in range(6)] for t in range(2)]
    def green(self,z,e,grad):
        if lo(z.imag)<=M('.019'):
            from laplace import ray
            data,er1,er2=ray(z,e,self.J,self.obs)
        else:
            data,er1,er2=borde(z,e,self.J,self.obs,grad)
        q,tl,tr=data
        small(max((I(square(g)) for g in data),key=hi),'1e-30')
        args=[e]+[a for v in data for a in (v.real,v.imag)]
        b=outbuf(104)
        self.f.multiply(payload(args),b)
        n=values(b)
        Ys=[];res=[];radii=[]
        for k,tail in enumerate((tl,tr)):
            er,nY,no,yJ=[next(n) for _ in range(4)]
            small(no,'.01')
            # Residuo L1 de la ecuación exacta. El enlace de borde está al lado de yJ.
            rad=er*I('1.001')+I('3e-31')+I('3e-32')*(1+nY)
            rad+=I('2.01')*(I(square(tail))+I(square(q))*yJ)
            v=[];maxerr=I(0)
            for j in range(12):
                val=Z(next(n),next(n));s,mag=next(n),next(n)
                small(s,5)
                a=I(37)*rad*s/z.imag+I('3e-29')*mag+I('1e-33')
                v.append(ball(val,a))
                if hi(a)>hi(maxerr):maxerr=a
            Ys.append(v);res.append(snap(rad));radii.append(snap(maxerr))
        return Ys,dict(residuo=res,radio_espacial=radii,resto_columna=snap(er1),resto_observador=snap(er2))
    def node(self,p,grad=18):
        z=unit(p);e=4*iv.sin(p/2)**2
        K,B,D=lector(z,e)
        Y,diag=self.green(z,e,grad)
        out={}
        for m in [1,100]:
            th=theta(p,m);w=iv.sin(th)/h
            hist=self.hist(m,e,th)
            comb=lambda a: a[0]+i*a[1] if m==1 else a[2]
            field=descomp(m)[0]
            for sig in (-1,1):
                table=[]
                for t,tag in enumerate(labs):
                    phase=unit(sig*600000*th);coord=unit(-sig*384000*t*th)
                    modes=list(map(G3,self.m3['pulsos'][tag]['proyecciones_firmadas_q_v']))
                    mode3=comb(modes)/2+1000*(comb(modes[3:])-i*sig*w*comb(modes))/(6400+self.pole-1600*e)
                    L0=[coord*comb([(u if sig==1 else conj(u)) for u in hist[t][3*b:3*b+3]])+phase*(comb(self.init[t][3*b:3*b+3])/2-self.faces[b]*mode3) for b in range(2)]
                    r=l=d=Z(0,0)
                    for sheet in [1,-1]:
                        sp=lambda w:w if sheet==1 else conj(w)
                        g=[list(map(sp,v[6*t:6*t+6])) for v in Y]
                        L,R=[L0[b]+phase*1000*(comb(g[b][3:])-i*sig*w*comb(g[b])) for b in range(2)]
                        term=sig*sheet*(R-sp(B)*L)/(2*i*iv.pi*sp(D))
                        r+=term;l+=sp(K)*term;d+=(sp(K)-kappa())*term
                    table.append(dict(R=pair(r,51),L=pair(l,51),d=pair(d,51)))
                out[f'{field}/{sig}']=table
        return dict(p=box(p,54),caras=out,control=diag)
def punto(edge,j,m):
    return (I('.02') if edge=='masa' else iv.pi-I('.02'))+I('.000012')*iv.cos(iv.pi*j/m)
def main():
    repo,raw,dest=sys.argv[1:4]
    J=int(sys.argv[4]) if len(sys.argv)>4 else 64000
    m=int(sys.argv[5]) if len(sys.argv)>5 else 64
    start=perf_counter()
    with tempfile.TemporaryDirectory() as t:
        test=Prueba(repo,raw,t,J)
        for edge in ['masa','alto']:
            rows=[]
            for j in range(m+1):
                row=test.node(punto(edge,j,m),18 if J==64000 else 20)
                rows.append(row)
                if j%8==0 or j==m:print(J,edge,j,round(perf_counter()-start,2),row['control'],flush=True)
            save(Path(dest)/f'NODOS_{edge}_{J}_{m}.json',dict(grado=m,J=J,union=edge,nodos=rows))
if __name__=='__main__':main()
