"""Audit the exact registered FV collar poles and archived histories; no time evolution."""
from pathlib import Path
import sys,json
import numpy as np
import mpmath as mp
from scipy.linalg import solve_banded
from adquirir import RADS,IX,initial,ensayo
mp.mp.dps=65
h=mp.mpf('0.025');dt=mp.mpf('0.001');a=(dt/h)**2; face=mp.mpf(60)
cc=4*mp.pi*face**2/h; cen=mp.mpf('63.20915581')
x=[face+(mp.mpf(j)-160+mp.mpf('.5'))*h for j in range(241)]
l=[(xx-h/2)**2/(h*h*(xx*xx+h*h/12)) for xx in x]
r=[(xx+h/2)**2/(h*h*(xx*xx+h*h/12)) for xx in x]
def transfer(rho):
    s=(rho+1/rho-2)/h**2
    dl=s+l[0]+r[0]-l[0]*rho*x[0]/(x[0]-h)
    for j in range(1,160):dl=s+l[j]+r[j]-l[j]*r[j-1]/dl
    k1=r[159]/dl
    dr=s+l[239]+r[239]-r[239]*rho*x[239]/x[240]
    for j in range(238,159,-1):dr=s+l[j]+r[j]-r[j]*l[j+1]/dr
    k2=l[160]/dr
    return k1,k2,1-k1*k2
def inertia(rho):
    t=(rho+1/rho-2)/h**2
    diagonal=[l[j]+r[j]+t for j in range(240)]
    diagonal[0]-=l[0]*rho*x[0]/(x[0]-h)
    diagonal[-1]-=r[239]*rho*x[239]/x[240]
    piv=diagonal[0];n=int(piv<0);minimum=abs(piv)
    for j in range(1,240):
        piv=diagonal[j]-l[j]*r[j-1]/piv
        n+=int(piv<0);minimum=min(minimum,abs(piv))
    return dict(negativos=n,positivos=240-n,minimo_modulo_pivote=minimum)
def zero(in1,in2):
    f=lambda y:transfer(y)[2]
    assert f(in1)*f(in2)<0
    for j in range(160):
        p=(in1+in2)/2
        if f(in1)*f(p)<=0:in2=p
        else:in1=p
    return (in1+in2)/2
def data(rho,m,sgn):
    k1,k2,d=transfer(rho)
    s=(rho+1/rho-2)/h**2
    th=sgn*2*mp.asin(dt/2*mp.sqrt(m*m-s))
    w=mp.exp(mp.j*th)
    dD=mp.diff(lambda rho:transfer(rho)[2],rho)
    dlog=dD*(w-1/w)/(a*(1-1/rho**2))
    return dict(rho=rho,k1=k1,k2=k2,s=s,theta=th,w=w,amplificador=-1/dlog)
def mpcz(z):
    return mp.mpc(str(np.longdouble(z.real)),str(np.longdouble(z.imag)))
def phase(raw,q0,theta):
    N=len(raw)
    total=np.zeros((2,2),dtype=np.clongdouble)
    norm=np.zeros((2,2),dtype=np.longdouble)
    ph=np.longdouble(str(theta))
    for j in range(0,N,16384):
        t=np.arange(j+1,min(j+16384,N)+1,dtype=np.longdouble)-N
        y=raw[j:j+len(t)]
        q=np.stack([y[:,:,0].astype(np.clongdouble)+1j*y[:,:,1],y[:,:,2]],axis=-1)
        z=np.exp(np.clongdouble(1j)*ph*t)
        total+=np.sum(z[:,None,None]*q,axis=0)
        norm+=np.sum(abs(q),axis=0)
    z=np.exp(np.clongdouble(1j)*ph*np.longdouble(-N))
    total+=z*q0
    return total,norm
def state_tail(q,v,po,m,k,bc):
    # Exact unilateral sum for linear continuation (given selected boundary).
    # Finite box explicit; Robin alternatives are sensitivity diagnostics only.
    ensayo.RADIUS=1024;g=ensayo.Grid(.025)
    ll,hh=g.lo.copy(),g.hi.copy()
    q0=(q[0]+1j*q[1] if k==0 else q[2].astype(complex))[1:-1]
    v0=(v[0]+1j*v[1] if k==0 else v[2].astype(complex))[1:-1]
    d=ll+hh
    if bc=='lead_rho':
        h0=g.c[-1]*((g.n)/(g.n-1))**2/g.w[-1]
        d[-1]=ll[-1]+h0*(1-float(po['rho'])*g.r[-1]/(g.r[-1]+.025))
    w=complex(po['w']);s=float(po['s'])
    # q_1 - w*q_0 computed without subtracting nearly equal states.
    ac=(d+m*m)*q0
    ac[1:]-=ll[1:]*q0[:-1]
    ac[:-1]-=hh[:-1]*q0[1:]
    rhs=(complex(1-po['w'])*q0+float(dt)*v0-.5*float(dt**2)*ac)/float(dt**2)
    arr=np.zeros((3,len(q0)),complex);arr[1]=d+s;arr[0,1:]=-hh[:-1];arr[2,:-1]=-ll[1:]
    zz=solve_banded((1,1),arr,rhs,check_finite=False)
    check=(d+s)*zz-rhs
    check[1:]-=ll[1:]*zz[:-1];check[:-1]-=hh[:-1]*zz[1:]
    row=zz[g.port-1:g.port+1]
    return mpcz(row[1])-po['k2']*mpcz(row[0]),float(np.max(abs(check)))
def rec(z):
    if isinstance(z,mp.mpc):return [float(z.real),float(z.imag)]
    if isinstance(z,mp.mpf):return mp.nstr(z,47)
    if isinstance(z,dict):return {k:rec(v) for k,v in z.items()}
    if isinstance(z,list):return [rec(k) for k in z]
    return z
def flow(poles,key,m):
    result=[]; H=[100,900,10000,100000]
    bounds=np.zeros(2)
    totals={str(n):[mp.mpf(0) for k in range(3)] for n in H}
    pairs=[]
    for j,p in enumerate(poles):
      for i in range(j+1,len(poles)):
        q=poles[i]; b=mp.conj(p[key])*q[key]
        kp,kq=p['k1'],q['k1']
        vp,vq=mp.sin(p['theta'])/dt,mp.sin(q['theta'])/dt
        e=cc*(mp.j*vp*(kp+1)*(1-kq)-mp.j*vq*(kq+1)*(1-kp))*b
        if m==100:e/=2
        charge=2*cc*(kp-kq)*b if m==1 else mp.mpc(0)
        z=mp.exp(mp.j*(p['theta']-q['theta']))
        if abs(e)==0 and abs(charge)==0:continue
        bounds+=np.array([float(abs(e)),float(abs(charge))])
        pairs.append(dict(pair=[j,i],same_shape=kp==kq,E_complex=e,Q_complex_for_Im=charge,z=z))
        for T in H:
          n=int(T*1000); zn=z**n
          sum0=(1-zn*z)/(1-z)-(1+zn)/2
          sum1=(z-(n+1)*zn*z+n*zn*z*z)/(1-z)**2-n*zn/2
          res=[mp.re(e*sum0)*dt,mp.im(charge*sum0)*dt,
               mp.re(e*((900-cen)*sum0+dt*sum1))*dt]
          totals[str(T)]=[x+y for x,y in zip(totals[str(T)],res)]
    return dict(corriente_propia_Q_cero=True,pares=pairs,envolvente_puntual_E_Q=bounds.tolist(),
      flujos_y_momento_por_duracion_desde_900={k:list(map(float,v)) for k,v in totals.items()})
def main(d):
    neg=zero(mp.mpf('-.9999857'),mp.mpf('-.9999855'))
    pos=zero(1-mp.mpf('3e-12'),1-mp.mpf('1e-12'))
    info={'inercia_colar':{str(j):inertia(mp.mpf(j)) for j in (-1,1)},'reproduccion_D':{s:transfer(mp.mpf(s))[2] for s in ('-.9999857','-.9999855')},'rho_raices':[neg,pos],
          'delta_rho_umbral_inferior':1-pos,
          'fases':'Transformada w^(n-N) anclada en tau900, usa n=0..N, no muestra inventada N+1. Los modos usan continuación con entrada futura nula, salvo diagnóstico libre expresamente identificado.'}
    ids=[RADS.index(i) for i in (59.9875,60.0125)]
    result={}
    for name in ('original','adelantada'):
        qq,vv=initial(name);v=qq[:,IX[ids]].T
        q0=np.stack([v[:,0].astype(np.clongdouble)+1j*v[:,1],v[:,2]],axis=1)
        raw=np.load(d/f'{name}.npy',mmap_mode='r')[:,ids,:]
        assert len(raw)==(900+(384 if name=='adelantada' else 0))*1000
        with np.load(d/f'{name}_s900.npz') as v: qs,vs=v['q'],v['v']
        assert np.array_equal(qs[:,IX[ids]].T,raw[-1,:,:3]) and np.array_equal(vs[:,IX[ids]].T,raw[-1,:,3:])
        branch={}
        for k,m in ((0,1),(1,100)):
            pp=[]
            for rho in (neg,pos):
              for sgn in (1,-1):
                p=data(rho,m,sgn)
                vals,ab=phase(raw,q0,p['theta'])
                zz=[mpcz(z) for z in vals[:,k]]
                p['Z_L_Z_R_historia']=zz
                p['suma_abs_campos']=ab[:,k].astype(float).tolist()
                Nh=zz[1]-p['k2']*zz[0]
                p['numerador_historia']=Nh
                p['modo_historia']=p['amplificador']*Nh
                phase_0=p['w']**(-len(raw))
                omitted=(mpcz(q0[1,k])-p['k2']*mpcz(q0[0,k]))*phase_0
                p['numerador_muestra_inicial_omitida_en_lector_publicado']=omitted
                for bc in ('R1024','lead_rho'):
                    nf,res=state_tail(qs,vs,p,m,k,bc)
                    p['numerador_libre_'+bc]=nf
                    p['residuo_banded_max_'+bc]=res
                    p['modo_historia_y_libre_'+bc]=p['amplificador']*(Nh+nf)
                pp.append(p)
            branch['Phi' if k==0 else 'chi']={'polos':pp,'flujos':{key:flow(pp,key,m) for key in ('modo_historia','modo_historia_y_libre_R1024','modo_historia_y_libre_lead_rho')}}
        result[name]=branch
    info['pulso']=result
    print(json.dumps(rec(info),indent=2,sort_keys=True,allow_nan=False))
if __name__=='__main__':main(Path(sys.argv[1]))
