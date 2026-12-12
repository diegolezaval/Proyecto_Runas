"""Contrastes numéricos del signo, del complejo de masa y de la integración del peso."""
from salto import *
import complementaria
import ctypes as c,tempfile,subprocess
def build(path):
    src=(audit/'abierto.c').read_text()
    # Solo para control. La terminación plana no entra en las cotas.
    src='#include <quadmath.h>\n'+src.replace('typedef double complex Z;', 'typedef __complex128 Z;')
    head,t=src.split('Z *out) {')
    t=t.replace('double','__float128').replace('const __float128 *v','const double *v')
    t=t.replace('sin(','sinq(').replace('cos(','cosq(').replace('Z *r=out','long double complex *r=out')
    src=head+' long double complex *out) {'+t
    (path/'contraste.c').write_text(src)
    lib=path/'op.so'
    subprocess.run(['cc','-O3','-ffp-contract=off','-fPIC','-shared',str(path/'contraste.c'),'-o',str(lib),'-lquadmath','-lm'],check=True)
    f=c.CDLL(str(lib)).green
    A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    B=np.ctypeslib.ndpointer(dtype=np.clongdouble,flags='C_CONTIGUOUS')
    f.argtypes=[c.c_int]*4+[A]*5+[B]
    f.restype=c.c_int
    return f
def coeff(J,rows):
    v=[]
    for j,m in enumerate(rows):
        t=np.longdouble
        x=np.arange(J+1,dtype=t)+t('.5')
        rho=t(m['rho']);den=t(m['norm'])
        l=t(m['tip'][0])*m['vec'][0]/(t('2240.5')*den)
        r=t(m['tip'][1])*m['vec'][-1]/(t('2479.5')*den)
        f=np.empty(J+1,t)
        f[:2240]=l*rho**np.arange(2240,0,-1)
        f[2240:2480]=m['vec'].astype(t)*m['weights'].astype(t)/den/x[2240:2480]
        f[:2480]-=l*rho**np.arange(2241,4721)
        f[2480:]=(r*rho-l*rho**4721)*np.cumprod(np.r_[t(1),np.full(J-2480,rho,dtype=t)])
        v.append(f)
    return np.array(v,float)
def native(raw,path):
    sys.path[:0]=[str(B.parent/s) for s in ('calibracion_ciega_lector_20261207','proyector_espacial_20261207')]
    import modos,coeficientes
    MP=mp.mpf
    freqs=np.array([1.e-9,3.7e-9])
    modes=modos.all_modes()
    mp.mp.dps=90
    top=MP('1.95096858037809361145e-12')
    f=build(path)
    mtx=np.array([m['vec'][159:161] for m in modes])
    rs=np.array([m['rho'] for m in modes])
    ans={}
    for J in [240000,540000]:
        mat=coeff(J,modes)
        for name in ['original','adelantada']:
            with np.load(raw/name/'tau600.npz') as g:
                q=np.array([g[x][2,1:] for x in ('q','v')])
            grid=np.arange(q.shape[1])+.5
            source=np.ascontiguousarray(q*(grid+1/(12*grid))/1600)
            out=np.empty((len(freqs),2,4),np.clongdouble)
            assert f(J,source.shape[1],2,len(freqs),freqs,source,mat,rs,mat[:,-1].copy(),out)==1
            G=out[:,:,:2]-out[:,:,2:]@mtx.astype(np.longdouble)
            z=np.load(raw/name/'proyeccion_aux.npy')
            if name=='adelantada':
                with np.load(raw/name/'empalme.npz') as o:z[384000]+=o['salto_q'].T.ravel()
            Y=np.load(raw/name/'cara_r60.npy')[:,:,2]-z[:,[2,5]]@mtx
            ns=len(Y)-1;shift=ns-600000
            Q3=read(B/'tercer_modo_fisico_20261210/RESULTADO.json')
            q3,v3=[np.mean([float(x) for x in Q3['pulsos'][name]['proyecciones_firmadas_q_v'][i]]) for i in (2,5)]
            faces=[np.mean([float(x) for x in p]) for p in read(ev/'FUENTES_LEJANAS.json')['caras_modo_3']]
            theta=2*mp.asin(MP('.05'))
            rr=read(dest/'COLA.json')['rampas'][0]['versiones']['constante']['pulsos'][name]['salto']
            old=[sum(MP(t) for t in v)/2 for v in rr['Z']]
            for i,pt in enumerate(freqs):
                p=MP(pt);lam=6400*mp.sin(p/2)**2;th=2*mp.asin(mp.sqrt(10000+lam)/2000)
                w=mp.sin(th)*1000
                hist=np.exp(1j*float(th)*np.arange(ns))@Y[:-1]
                mode=mp.mpf(q3)/2+1000*(v3-mp.j*w*q3)/(6400+MP('7.32486e-7')-lam)
                kap=coeficientes.transfer(1-top)[0]
                vals=[]
                for sg in (1,-1):
                    K1,K2,D0=coeficientes.transfer(mp.exp(sg*mp.j*p))
                    def get(a,b):
                        d=G[i,a,b];return mp.mpc(str(d.real),str(sg*d.imag))
                    L,R=[mp.mpc(hist[b])+mp.exp(mp.j*ns*th)*(Y[-1,b]/2+1000*(get(1,b)-mp.j*w*get(0,b))-faces[b]*mode) for b in range(2)]
                    vals.append((K1-kap)*(R-K2*L)/D0)
                new=(vals[0]-vals[1])/(2*mp.j*mp.pi)*mp.exp(-mp.j*th*shift)/mp.sqrt(th-theta)
                e=abs(new-mp.mpc(*old))
                assert e<MP(rr['radio_Z'])
                ans[f'{J}/{name}/{pt:.1e}']=[mp.nstr(new.real,9),mp.nstr(new.imag,9),mp.nstr(e,4)]
    return ans
def other():
    mp.mp.dps=75
    data=read(dest/'COLA.json')
    out={}
    for row in data['rampas'][:2]:
        q=row['q'];L=mp.mpf(row['Lambda'][0])
        m=mp.mpf('100');d=mp.mpf('.8')/(m*mp.sqrt(1-m*m/4000000))*mp.mpf('1.95096858037809361145e-12')**2
        val=2*mp.quad(lambda v:mp.log(1-mp.j*L*v*v/d)/(1+v*v)**(q+mp.mpf('.5')),[0,mp.sqrt(d/L),1,mp.inf])/mp.beta(mp.mpf('.5'),q)
        ref=row['versiones']['constante']['diferencia']['nucleo_integrado']
        assert all(mp.mpf(a)<z<mp.mpf(b) for (a,b),z in zip(ref,[val.real,val.imag]))
        out[str(q)]=[mp.nstr(val.real,19),mp.nstr(val.imag,19)]
    return dict(integral_beta=out,nucleos_temporales=complementaria.control())
if __name__=='__main__':
    facts=other()
    with tempfile.TemporaryDirectory() as t:facts['control_cierre_plano_no_certificante']=native(Path(sys.argv[3]),Path(t))
    save(dest/'CONTRASTE.json',facts)
    print(facts)
