"""Read saved restarts and correct the reconstructible homogeneous pieces only."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.fft import next_fast_len
from ligado import spatial,geom,osc,sha,dump,LD,P,N,LL,V
from cola_lectura import trace,bilinear,score
from leer_par import center
from par import PARAM
ROOT=Path(sys.argv[1]);FREE=Path(sys.argv[2]);CONTROL=Path(sys.argv[3]);OUT=Path(sys.argv[4])
assert json.loads(CONTROL.read_text())['pasa'], 'Calibración no acreditada'
def force(q):
    a,b,c=q; B,G,M=PARAM.astype(LD)
    rho=a*a+b*b
    g=2*B*rho+G*c+.5*M*c*c
    return np.array([-g*a,-g*b,-(M*c+G)*rho])
def proj(w,z,arr):
    n=min(len(w),arr.shape[1])
    return (arr[:,:n]*np.sqrt(w[:n]))@z[:,:n].T
def filtered(data,basis,size):
    n=max(data.shape[1],size)+34
    w,d,p=geom(n)
    a=np.zeros((len(data),n),dtype=LD); a[:,:data.shape[1]]=data*np.sqrt(w[:data.shape[1]])
    z=basis
    a[:,:size]-=(a[:,:size]@z.T)@z
    # k=32. Exact spectral inequality, computed diagnostic precision only.
    for _ in range(32):
        g=d*a
        g[:,1:]-=p*a[:,:-1];g[:,:-1]-=p*a[:,1:]
        a=g/6400
    return np.sqrt((a*a).sum(1)).astype(float)
def one(name,sp):
    lam,z,raw,aux,res,w,meta=sp
    d=ROOT/f'abierto_{name}'; m=json.loads((d/'COMPLETO.json').read_text())
    st=m['inicio']; cut=round((600-st)/float(LL))
    series={}
    for p in sorted(d.glob('tau*.npz'),key=lambda p:int(p.stem[3:])):
        assert sha(p)==m['sha256'][p.name]
        tick=p.stem[3:]
        j=np.load(p)
        q=j['q'][:,1:].astype(LD);v=j['v'][:,1:].astype(LD)
        A=proj(w,z,q);B=proj(w,z,v);F=proj(w,z,force(q))
        col=np.array([1,1,100],dtype=LD)
        k=(col[:,None]**2+np.array(lam));nu=np.sqrt(k*(1-LL**2*k/4))
        # Field and normalized modal energy amplitude only, no inferred late-time envelope.
        rr=(A*A+(B/nu)**2)**LD('.5')
        if tick=='600':q600,v600=A,B
        native_q=q[:,P-1:P+1];native_v=v[:,P-1:P+1]
        mode_q=A@raw[:,P-1:P+1];mode_v=B@raw[:,P-1:P+1]
        def fl(q,v):
            ph,vp=q[0]+1j*q[1],v[0]+1j*v[1]
            chi,vc=q[2],v[2]
            return np.array([4*LD(str(np.pi))*3600/LD('.025')*
                (np.real(vp.sum().conj()*(ph[1]-ph[0]))+LD('.5')*vc.sum()*(chi[1]-chi[0])),
                8*LD(str(np.pi))*3600/LD('.025')*np.imag(ph[0].conj()*ph[1])])
        rem_q,rem_v=native_q-mode_q,native_v-mode_v
        ft,fr,fm=fl(native_q,native_v),fl(rem_q,rem_v),fl(mode_q,mode_v)
        # Compute cross by polarization without subtracting nearly equal total terms.
        def e_cross(A,B,C,D):
            xa,xb=A[0]+1j*A[1],B[0]+1j*B[1]
            va,vb=C[0]+1j*C[1],D[0]+1j*D[1]
            c=4*LD(str(np.pi))*3600/LD('.025')
            y=c*((va.sum().conj()*(xb[1]-xb[0])+vb.sum().conj()*(xa[1]-xa[0])).real+
                 LD('.5')*(C[2].sum()*(B[2,1]-B[2,0])+D[2].sum()*(A[2,1]-A[2,0])))
            u=2*c*np.imag(xa[0].conj()*xb[1]+xb[0].conj()*xa[1])
            return np.array([y,u])
        fc=e_cross(rem_q,mode_q,rem_v,mode_v)
        series[tick]={'proyeccion_q':A.astype(float),'proyeccion_v':B.astype(float),'radicando_amplitud_raiz':rr.astype(float),
            'proyeccion_F_en_retoma_no_en_intervalo':F.astype(float),
            'filtro_continuo_y_familia_alta_q':filtered(q,z,len(w)),
            'filtro_continuo_y_familia_alta_v':filtered(v,z,len(w)),
            'flujo_fisico':ft.astype(float),'modo_flujo':fm.astype(float),'cruce_flujo':fc.astype(float),
            'cierre_flujo':(ft-fr-fm-fc).astype(float)}
    fa=np.load(FREE/f'{name}_libre.npz')
    f=np.load(d/'proyeccion_y_cola.npy',mmap_mode='r'); tr=np.load(d/'sondas.npy',mmap_mode='r')
    for k in ('proyeccion_y_cola.npy','sondas.npy'):assert sha(d/k)==m['sha256'][k]
    ppre=np.array(f[:cut,6:12])
    if st<0:ppre[-st*1000]+=np.load(d/'empalme.npz')['salto_q'].T.ravel()
    qa=np.r_[tr[:cut,[6,7],:3],fa['sondas'][:,:,:3]]
    pa=np.r_[ppre,fa['proy']]
    nq=len(qa); t=st+float(LL)*np.arange(nq); L=next_fast_len(int(2.45*nq))
    amps=np.empty((len(t)-cut,3,2),dtype=LD)
    n=np.arange(len(amps),dtype=LD)
    for i,mass in enumerate((1,1,100)):
        for j,a in enumerate(lam):amps[:,i,j]=osc(a,mass,n,q600[i,j],v600[i,j])
    # Scope: causal piece initialized at τ600, no correction to a physical
    # trajectory that would imply knowledge of its per-step modal forces.
    qcorr=qa.copy();pcorr=pa.copy()
    qcorr[cut:]-=np.einsum('nkm,mr->nrk',amps,raw[:,P-1:P+1],optimize=False).astype(float)
    pcorr[cut:]-=np.einsum('nkm,mr->nrk',amps,aux,optimize=False).reshape(len(amps),6).astype(float)
    old=trace(qa,pa,L); new=trace(qcorr,pcorr,L)
    md=old-new
    F0,P0=bilinear(old,old);F,Pn=bilinear(new,new)
    Fd,Pd=bilinear(md,md);Fc,Pc=bilinear(new,md)
    bins={}
    for a,b in ((600,700),(700,800),(800,899.999),(900,999.999)):
        s=lambda ff,pp:score(ff,pp,t,a,b)['EQM']
        before,after,mm,cc=s(F0,P0),s(F,Pn),s(Fd,Pd),s(2*Fc,2*Pc)
        bins[f'{a}_{b}']=dict(libre_antes=before,libre_corregida=after,cambio=(np.array(after)-before).tolist(),
              respuesta_aislada=mm,interferencia=cc,cierre=(np.array(before)-after-mm-cc).tolist())
    return {'retomas':series,'bloques_libres':bins,
            'max_cambio_cara_leida':float(np.max(abs(md[cut:]))),
            'prefijo_max_cambio_redondeo':float(np.max(abs(md[:cut])))}
sp=spatial()
out={name:one(name,sp) for name in ('original','adelantada')}
out['limite']='Pieza libre corregida con estado físico en τ600, no proyección forzada a paso nativo. Los filtros de los dos bordes y las retomas no acotan el primer momento físico infinito ni la interferencia de la fuerza futura.'
dump(OUT,out)
