"""Posprocesado de B y proxy de interferencia de Phi; nunca integra."""
import json, sys
from pathlib import Path
from time import monotonic
import numpy as np
from scipy.integrate import cumulative_trapezoid
import b_sola as b

start=monotonic()
repo, raw, output=map(lambda v: Path(v).resolve(), sys.argv[1:4])
hist=b.hist
man={p:s for s,p in map(str.split,(hist/'SHA256SUMS').read_text().splitlines())}
meta=json.loads((hist/'datos/EJECUCION.json').read_text())
assert meta['mallas']['principal']==[512,.025,.0005,480]
receipt=json.loads((raw/'RECIBO.json').read_text())
T=np.arange(1921)/4
t=T[::4]
dons=('cargada','gemela')
windows={'400_480':(400,480),'400_440':(400,440),'440_480':(440,480)}
def js(v):return np.asarray(v).tolist()
def mean(t,x,l,h):
    ix=(t>=l)&(t<=h)
    return np.trapezoid(x[ix],t[ix],axis=0)/(h-l)
def means(t,x):return {k:js(mean(t,x,*w)) for k,w in windows.items()}
def peak(x,t=None):
    i=np.argmax(abs(x),axis=0); x0=x[i,np.arange(x.shape[1])]
    return dict(abs=js(abs(x0)),tiempo=js(t[i]) if t is not None else None,signado=js(x0))
def load(case,item):
    p=f'datos/principal/{case}/{item}.csv'
    assert b.sha(hist/p)==man[p],p
    a=np.loadtxt(hist/p,delimiter=',',skiprows=1)
    assert np.array_equal(a[:,0],t if item=='serie' else T) and np.isfinite(a).all()
    if item=='serie':
        assert np.array_equal(a[:,1],t+300) and not a[:,12].any()
    return a

S={}; V={}; Z={}; archives={}; labels={}
for case in ('cargada','gemela','vacio'):
    p=raw/f'{case}.npz'
    assert b.sha(p)==receipt[case]['sha256']
    with np.load(p,allow_pickle=False) as a:
        S[case]=a['series']; P=a['sondas']
        V[case]=P[:,1,0]+1j*P[:,1,1]
        Z[case]=P[:,0,0]+1j*P[:,0,1]
        assert np.isfinite(P).all() and P.shape==(1921,2,3,4)
        assert np.array_equal(S[case][:,0],T) and S[case].shape==(1921,16)
        assert np.array_equal(a['F'],S[case][-1,7:13])
        q,v=b.old.con_halo([a['q'],a['v']],b.g.n)
        assert np.array_equal(b.old.inventario(b.g,q,v,np.ones(b.g.n)),S[case][-1,1:7])
    if case in dons:
        key=f'datos/estados_iniciales/R512_h0.025_{case}.npz'
        origin=next(r for r in meta['origenes'] if (r['R'],r['h'],r['caso'])==(512,.025,case))
        assert b.sha(hist/key)==origin['sha256']==man[key]
        for typ in ('con','sin'):
            name=case+'_'+typ
            a=load(name,'sondas')[:,1:]
            archives[name]=(load(name,'serie'),a[:,0::2]+1j*a[:,1::2])
    else:
        a=load('vacio','sondas')[:,1:]
        archives['A_vacio']=(load('vacio','serie'),a[:,0::2]+1j*a[:,1::2])

def fx(a,wave): return a[:,[7,8,10,11] if wave else [8,9,10,11]]
def inv(a,wave):
    a=a[:,3:7] if wave else a[:,4:8]
    return a-a[0]
def diff(x,y):return x-y
def byface(t,x):
    c=np.c_[x,x[:,2:4]-x[:,:2]]
    return dict(media=means(t,c),final=js(c[-1]),maximo=peak(c,t),maximo_tardio=peak(c[t>=400],t[t>=400]))
F={}; I={}; individual={}
for case in dons:
    P=archives[case+'_sin'][0]
    assert np.array_equal(S[case][0,3:7],P[0,4:8])
    F[case]=fx(S[case][::4],True)-fx(P,False)
    I[case]=inv(S[case][::4],True)-inv(P,False)
    individual[case]=dict(flujo=byface(t,F[case]),cambio_inventario=byface(t,I[case]),cierre=byface(t,F[case]+I[case]))
for case in S:
    s=S[case]
    labels[case]=dict(flujo=byface(T,fx(s,True)),cierre=byface(T,fx(s,True)+inv(s,True)),
                       E_entrada_salida=[js(s[-1,[9,12]]-s[-1,[7,10]]),js(s[-1,[9,12]])])
individual['ventaja']=dict(flujo=byface(t,F['cargada']-F['gemela']),
    cambio_inventario=byface(t,I['cargada']-I['gemela']),
    cierre=byface(t,F['cargada']-F['gemela']+I['cargada']-I['gemela']))
individual['vacio']=dict(flujo=byface(T,fx(S['vacio'],True)),cambio_inventario=byface(T,inv(S['vacio'],True)))
def derivative(q,order,dx):
    from numpy.lib.stride_tricks import sliding_window_view
    m=order//2
    Vmat=np.array([np.arange(-m,m+1,dtype=float)**p for p in range(order+1)])
    result=np.empty_like(q)
    arr=sliding_window_view(q,order+1,axis=0)
    for i in range(order+1):
        z=i-m
        rhs=np.array([0.]+[p*z**(p-1) for p in range(1,order+1)])
        coeff=np.linalg.solve(Vmat,rhs)/dx
        if i==m:
            result[m:-m]=arr@coeff
        elif i<m:
            result[i]=arr[0]@coeff
        else:
            result[-1-order+i]=arr[-1]@coeff
    return result
coef=4*np.pi*np.array([40.,60.])**2/b.h
def flux(q,v):
    return np.column_stack([x for j in range(2) for x in (
        -coef[j]*np.real(np.conj(v[:,2*j]+v[:,2*j+1])*(q[:,2*j+1]-q[:,2*j])),
        -2*coef[j]*np.imag(np.conj(q[:,2*j])*q[:,2*j+1]))])
vac=flux(Z['vacio'],V['vacio'])
arrive={f'delta_s_{face}':float(T[:500][np.argmin(vac[:500,j])]) for face,j in ((40,0),(60,2))}
arrive['metodo']='Mínimo del flujo instantáneo E de Φ en vacío antes de s=125.'
# Same experimental input in all cases. Scales are fixed from the stationary reference,
# then common normalization is reserved for the full mixed resource check, not presumed.
a,c=np.sqrt([.5189844839151254,.48101551608487464])
qb,vb,_=b.pulse()
qa,va=b.old.con_halo(b.A.paquete(b.g.r,.00456),b.g.n)
qm,vm=a*qa+c*qb,a*va+c*vb
ini=lambda q,v:b.old.inventario(b.g,q,v,np.ones(b.g.n))[:2]
lo,hi=0.,1.01
for _ in range(55):
    f=(lo+hi)/2
    if ini(f*qm,f*vm)[0]<=b.budget[0]*(1-1e-8): lo=f
    else: hi=f
test_pulse=dict(factores_sobre_A_y_B=[float(a*lo),float(c*lo)],fase_B=b.pulse()[2]['phase_B_en_centro'],
    centro_llegada_r60=b.pulse()[2]['arrival_central_r60'],sha256=b.ha([lo*qm,lo*vm]),
    inventario_en_vacio=js(ini(lo*qm,lo*vm)),
    Q_abs_componentes_estimacion_no_medida=float(lo**2*(a*a*abs(ini(qa,va)[1])+c*c*abs(ini(qb,vb)[1]))))
def absolute_charge_modes(q,v):
    n=163840
    k=2*np.pi*np.fft.fftfreq(n,b.h)
    _,vel,_=b.disp(k)
    z=np.fft.fft((q[0,1:-1]+1j*q[1,1:-1])*b.g.r,n=n)
    w=np.fft.fft((v[0,1:-1]+1j*v[1,1:-1])*b.g.r,n=n)
    qp=8*np.pi*b.h/n*np.sum(vel*abs((z+w/(1j*vel))/2)**2)
    qn=8*np.pi*b.h/n*np.sum(vel*abs((z-w/(1j*vel))/2)**2)
    return [float(qp),float(qn)]
test_pulse['Q_absoluta_por_modos_estimacion_inicial']=absolute_charge_modes(lo*qm,lo*vm)
a,c=a*lo,c*lo
variants={}; acheck={}
for order,stride in ((12,1),(8,1),(8,2)):
    w=T[::stride]; dd=.25*stride
    X={}; diagnostics={}
    for case in dons:
        aq=archives[case+'_con'][1][::stride]
        gq=archives[case+'_sin'][1][::stride]
        g0=Z[case][::stride]-gq
        dA=aq-gq; dB=g0
        dv0=derivative(gq,order,dd)
        dVA=derivative(dA,order,dd)
        dVB=V[case][::stride]-dv0
        cum=lambda f:cumulative_trapezoid(f,w,axis=0,initial=0.)
        qB=Z[case][::stride]; vB=V[case][::stride]
        mix=flux(gq+a*dA+c*dB,dv0+a*dVA+c*dVB)
        xa=flux(gq+a*dA,dv0+a*dVA)
        xb=flux(gq+c*dB,dv0+c*dVB)
        z=flux(gq,dv0)
        X[case]=dict(total=cum(mix-z),cruce=cum(mix-xa-xb+z),
            A_proy=cum(flux(aq,dv0+dVA)-z),B_proy=cum(flux(qB,vB)-z),
            reconstruccion_B=cum(flux(qB,derivative(qB,order,dd))-flux(qB,vB)))
        if order==12 and stride==1:
            n=archives[case+'_sin'][0]; ref=fx(archives[case+'_con'][0],False)-fx(n,False)
            acheck[case+'_A_menos_referencia_completa']=byface(t,X[case]['A_proy'][::4]-ref)
            acheck[case+'_B_menos_referencia_completa']=byface(t,X[case]['B_proy'][::4]-F[case])
            acheck[case+'_error_de_derivada_en_B']=byface(w,X[case]['reconstruccion_B'])
    X['ventaja']={k:X['cargada'][k]-X['gemela'][k] for k in X['cargada']}
    variants[f'orden{order}_cadencia{dd}']={k:{q:byface(w,x) for q,x in v.items() if q in ('total','cruce')} for k,v in X.items()}
des=json.loads((raw/'DISENO.json').read_text())
assert b.pulse()[2]==des
out=dict(diseno=des,arribo_vacio=arrive,ramas=labels,contraste_B=individual,verificacion_proxy=acheck,
    proxy_Phi=variants,mezcla_propuesta_no_ejecutada=test_pulse,factores_proxy=[float(a),float(c)],
    terminos_no_acotados=['respuesta mixta no lineal y respuesta de chi en el cruce','error espacial y temporal de B',
        'control dispersivo entre muestras y sesgo por reconstrucción de velocidades de A'],
    veredicto='indeterminado para la mezcla; no se ejecutó una mezcla ni se certificó una cota de 3U')
b.dump(output,out)
print(f'lectura_s={monotonic()-start:.6f}',flush=True)
