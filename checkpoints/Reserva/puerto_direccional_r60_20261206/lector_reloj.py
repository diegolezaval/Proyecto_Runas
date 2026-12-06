"""Read the force-measured collar, with native squared-frequency FV and endpoint source."""
import json,sys,time
from pathlib import Path
import numpy as np
from scipy.fft import fft,ifft,next_fast_len
from scipy.linalg import solve_banded
from controles import H,DT,FACE,M0,x,dx,left,right,port,flux
from adquirir import RADS,NVAR,NPROBE,OFF,initial
from compactar import compact
PR=np.array([RADS.index(59.9875),RADS.index(60.0125)])
IP=np.array([int(round((r-x[0])/H)) for r in RADS])
P0=RADS.index(55.9875); P1=P0+1
def fsum(v,t,start,end):
    i=(t>=start-1e-9)&(t<=end+1e-9);z=v[i];tt=t[i]
    w=np.c_[z,(tt-M0)*z[:,0]]
    return dict(firmado=np.trapezoid(w,dx=DT,axis=0).tolist(),L1=np.trapezoid(abs(w),dx=DT,axis=0).tolist())
def wave(W):
    k=2/H*np.arcsin(H/2*np.sqrt(abs(W)))
    u=np.empty((len(W),len(x)),complex)
    u[:,port]=np.exp(1j*k[:,None]*dx[port])/x[port]
    for j in range(port[1],len(x)-1):
        u[:,j+1]=((left[j]+right[j]-W)*u[:,j]-left[j]*u[:,j-1])/right[j]
    for j in range(port[0],0,-1):
        u[:,j-1]=((left[j]+right[j]-W)*u[:,j]-right[j]*u[:,j+1])/left[j]
    return u
def fit(u,Q,sel):
    # Columns are u and conjugate(u). Inputs represent the same complex field.
    c=u[:,sel]*x[sel];y=Q*x[sel]
    a=np.sum(abs(c)**2,axis=1);b=np.sum(c*c,axis=1);d=a*a-abs(b)**2
    g=np.sum(c.conj()*y,axis=1); v=np.sum(c*y,axis=1)
    return (a*g-b.conj()*v)/d, (a*v-b*g)/d
def particular(W,S,T,idx):
    L,R=left[idx],right[idx];xx=x[idx]; N=len(W)
    p=np.zeros((N,len(idx)),complex); pp=np.zeros((N,2),complex); part=np.zeros((N,2),complex)
    qidx=(port-idx[0]).tolist()
    for j,w in enumerate(W):
        diag=(L+R-w).astype(complex)
        if w>4/H**2:a=-np.exp(-2*np.arccosh(H/2*np.sqrt(w)))
        elif w>0:a=np.exp(-1j*2*np.arcsin(H/2*np.sqrt(w)))
        else:a=np.exp(-2*np.arcsinh(H/2*np.sqrt(-w)))
        diag[0]-=L[0]*a*xx[0]/(xx[0]-H);diag[-1]-=R[-1]*a*xx[-1]/(xx[-1]+H)
        B=np.zeros((3,len(idx)),complex);B[1]=diag;B[0,1:]=-R[:-1];B[2,:-1]=-L[1:]
        source=S[j,idx]
        src=(source-T[j,idx]).copy();src[:qidx[1]]=0
        sol=solve_banded((1,1),B,np.c_[source,src,T[j,idx]],check_finite=False)
        p[j]=sol[:,0]; pp[j]=sol[qidx,1];part[j]=sol[qidx,2]
    return p,pp,part
def unpack(rec,b):
    Q=rec[:,:18*NPROBE].reshape(len(rec),3,NPROBE,6)[:,b]
    return Q[:,:,0]+1j*Q[:,:,1],Q[:,:,3]+1j*Q[:,:,4],Q[:,:,2],Q[:,:,5]
def endpoint(cp,b):
    if b==0:p=cp['q'];v=cp['v'];a=OFF
    else:p=cp['e'][1];v=cp['b'][1];a=0
    j=a+np.arange(1,len(x)+1)
    A=p[:,j];B=v[:,j];y=p[:,j+1];z=p[:,j-1]
    r2=A[0]**2+A[1]**2;c=A[2]
    L=right*(y-A)-left*(A-z)
    f=1+198*r2+np.sqrt(2e6)*c+50*c*c
    L[0]-=f*A[0];L[1]-=f*A[1];L[2]-=(1e4+100*r2)*c+np.sqrt(2e6)*r2
    return A,A+DT*B+.5*DT**2*L
def do(folder,name,b,configs=None,pre=0,fixture=None):
    if fixture is None:
        origin=0 if name=='original' else -384
        rec=np.load(folder/(name+'_traza.npy'),mmap_mode='r')
        inp=np.load(folder/(name+'_fuerza.npy'),mmap_mode='r')
        cp=np.load(folder/(name+'_retoma.npz')); fin=int(cp['t'])
        m=(fin-origin)*1000;rec=rec[:m];inp=inp[:m]
        tr_force=compact(folder,name,m) if m>400000 else None
        def source(k,j):
            if tr_force is not None:
                return tr_force[b,2,j] if k else tr_force[b,0,j]+1j*tr_force[b,1,j]
            return (inp[:,b,j,2] if k else inp[:,b,j,0]+1j*inp[:,b,j,1]).T
        Q,V,Z,W=unpack(rec,0 if b==0 else 2)
        p=rec[:,-3:]
        qlast,qnext=endpoint(cp,b)
        qi,vi=initial(name); qfirst,qfirstnext=endpoint({"q":qi,"v":vi},0)
    else:
        origin,fin=fixture.origin,fixture.fin; m=round((fin-origin)/DT)
        Q,V,Z,W=fixture.traces
        p=np.zeros((m,3))
        qlast,qnext=fixture.last,fixture.after
        qfirst,qfirstnext=fixture.before,fixture.first
        source=fixture.source
    if pre:
        assert name=='original' and all(np.max(np.abs(y))==0 for y in (qfirst,qfirstnext))
        Q,V,Z,W,p=(np.pad(y,((pre,0),(0,0))) for y in (Q,V,Z,W,p))
    t0=origin-pre*DT
    M=m+pre
    t=t0+DT*(np.arange(M)+1)
    full=flux(Q[:,PR],V[:,PR],Z[:,PR],W[:,PR])
    fft_cache={}
    def select_one(N,inner):
        for key in list(fft_cache):
            if key[0]!=N:del fft_cache[key]
        print(name,b,N,inner,flush=True,file=sys.stderr)
        assert N>=M
        ran=np.arange(N)
        sigma=1j*np.sin(2*np.pi*np.fft.fftfreq(N))/DT
        opts=[(0,.0002,18.),(1,.0007,140.)]
        measured=(Q,Z)
        fields=[]
        checks=[]
        for k,eps,cut in opts:
            mass=1 if k==0 else 100
            freq=2*np.pi*np.arange(int(N*DT*cut/(2*np.pi))+1)/(N*DT)
            ids=np.arange(len(freq),dtype=np.int64)
            # Positive and negative frequencies are independent for complex Phi.
            omega=freq
            uidx=(ids>0) if k else np.r_[ids,(-ids[1:])%N]
            if k:uidx=ids
            else:omega=np.r_[freq,-freq[1:]]
            nu=(2*np.sin(.5*omega*DT)/DT)**2-mass**2
            sign=np.where(omega>=0,1,-1)
            propag=(abs(omega)>mass+eps)&(nu>0)&(nu<4/H**2)
            if (N,k) not in fft_cache:
                X=np.zeros((len(omega),len(x)),complex); T=X.copy()
                ep=np.exp(-2j*np.pi*uidx*(M-1)/N)
                en=np.exp(-2j*np.pi*uidx*M/N)
                ef=np.exp(2j*np.pi*uidx/N)
                for j0 in range(0,len(x),8):
                    j=slice(j0,j0+8)
                    r=source(k,j)
                    A=fft(np.ascontiguousarray(r),n=N,workers=1,axis=1)[:,uidx].T
                    if pre:A*=np.exp(-2j*np.pi*uidx*pre/N)[:,None]
                    s0,s1=qlast[:,j],qnext[:,j]
                    a,c=(s0[2],s1[2]) if k else (s0[0]+1j*s0[1],s1[0]+1j*s1[1])
                    u,v=qfirst[:,j],qfirstnext[:,j]
                    z,l=(u[2],v[2]) if k else (u[0]+1j*u[1],v[0]+1j*v[1])
                    corr=(a-z+(l-c)*ep[:,None])/DT**2 if N==M else (a*en[:,None]-c*ep[:,None]-z+l*ef[:,None])/DT**2
                    T[:,j]=np.where(sign[:,None]<0,np.conj(corr),corr)
                    A+=corr
                    X[:,j]=np.where(sign[:,None]<0,np.conj(A),A)
                fft_cache[(N,k)]=(X,T)
            else:X,T=fft_cache[(N,k)]
            ix=np.arange(0 if inner==0 else 40,len(x) if inner==0 else len(x)-40)
            idsobs=np.flatnonzero((IP>=ix[0])&(IP<=ix[-1]))
            Train=np.array([RADS.index(p) for p in (58.0125,59.5125,60.0125,60.5875,61.5125)])
            Held=np.array([i for i in idsobs if i not in Train and i not in PR])
            obs=fft(measured[k],n=N,axis=0,workers=1)[uidx]
            obs=np.where(sign[:,None]<0,np.conj(obs),obs)
            P,PE,PT=particular(nu,X,T,ix);U=wave(nu[propag])
            mesh=np.zeros((len(omega),len(x)),complex)
            mesh[:,ix]=P
            A,B=fit(U,obs[propag][:,Train]-mesh[propag][:,IP[Train]],IP[Train])
            hi=U[:,port]*A[:,None];ho=U[:,port].conj()*B[:,None]
            ck=np.r_[PR,Held]
            mesh_obs=mesh[:,IP[ck]].copy()
            mesh_obs[propag]+=U[:,IP[ck]]*A[:,None]+U[:,IP[ck]].conj()*B[:,None]
            residual=obs[propag][:,Held]-(U[:,IP[Held]]*A[:,None]+U[:,IP[Held]].conj()*B[:,None]+mesh[propag][:,IP[Held]])
            # Report both signed extraction conventions. A source outside port but inside
            # collar is not collapsed into an incoming wave unless it propagates.
            slots=[]
            for D in [hi,ho,mesh[:,port],hi+PE[propag],PT,residual,mesh_obs]:
                si=np.zeros((N,D.shape[1]),complex)
                sel=np.arange(len(omega)) if len(D)==len(omega) else np.flatnonzero(propag)
                si[uidx[sel]]=np.where(sign[sel,None]<0,np.conj(D),D)
                if k:
                    nn=(uidx[sel]>0)
                    si[-uidx[sel][nn]]=si[uidx[sel][nn]].conj()
                d=ifft(si,axis=0,workers=1)[:M]
                dv=ifft(si*sigma[:,None],axis=0,workers=1)[:M]
                slots.append((d.real,dv.real) if k else (d,dv))
            qhat,vhat=slots.pop()
            actual=(V,W)[k][:,ck]
            qactual=measured[k][:,ck]
            def edge(z):
                if k==0:return z[0,IP[ck]]+1j*z[1,IP[ck]]
                return z[2,IP[ck]]
            # Exact native centered derivative using measured neighboring samples.
            native_edge=np.stack(((qactual[1]-edge(qfirst))/(2*DT),(edge(qnext)-qactual[-2])/(2*DT)))
            def cols(y):return np.asarray(y).astype(float).tolist()
            checks.append(dict(radios=[RADS[i] for i in ck],
                q_max=cols(np.max(abs(qhat-qactual),axis=0)),
                v_max=cols(np.max(abs(vhat-actual),axis=0)),
                q_bordes=cols(abs(qhat[[0,-1]]-qactual[[0,-1]])),
                v_bordes=cols(abs(vhat[[0,-1]]-actual[[0,-1]])),
                v_nativa_bordes=cols(abs(native_edge-actual[[0,-1]])),
                v_max_nativa=cols(np.max(abs(actual),axis=0))))
            fields.append(slots)
        P,C=fields
        I,O,S,Ie,T=(flux(*P[j],*C[j]) for j in range(5))
        M0a=tuple(sum(x) for x in zip(P[0],P[1],P[2]));M0b=tuple(sum(x) for x in zip(C[0],C[1],C[2]))
        F=flux(*M0a,*M0b);X=F-I-O-S
        L0=flux(Q[:,[P0,P1]],V[:,[P0,P1]],Z[:,[P0,P1]],W[:,[P0,P1]])*(56./60)**2
        vl=np.c_[V[:,P1].real,V[:,P1].imag,W[:,P1]]
        E=8*np.pi*56**2/H*np.sum(vl*p*[1,1,.5],axis=1)
        K=8*np.pi*56**2/H*(Q[:,P1].real*p[:,1]-Q[:,P1].imag*p[:,0])
        Gj=np.c_[E,K] if b==0 else np.zeros_like(L0)
        ans={}
        for lo,hi in [(max(t0+DT,t[0]),fin),(125,min(fin,240)),(156,min(fin,240)),(240,fin),(540,fin),(600,fin)]:
            if hi<=lo:continue
            terms=[I,Ie,O,S,T,X,F-full,L0,Gj]
            ans[f'{lo:.3f}_{hi}']={k:fsum(v,t,lo,hi) for k,v in zip(('entrada_libre','entrada_incl_fuente_propagante','salida','forzado_propio','particular_extremos','cruce','residuo_flujo','flujo_borde56','trabajo_y_carga_g'),terms)}
            ans[f'{lo:.3f}_{hi}']['residuo_sondas_max']=[float(max(abs(P[-1][0][(t>=lo)&(t<=hi)]).ravel())),float(max(abs(C[-1][0][(t>=lo)&(t<=hi)]).ravel()))]
        if pre:
            ans['solo_extension_nula']=fsum(Ie,t,t[0],0)
        ans['sondas_q_v']={'Phi':checks[0],'chi':checks[1]}
        return ans
    cases=configs or [(M,0),(next_fast_len(M+16000),0),(next_fast_len(M+16000),1)]
    return {str((N,i)):select_one(N,i) for N,i in cases}
if __name__=='__main__':
    out=Path(sys.argv[1]);name=sys.argv[2];b=int(sys.argv[3])
    ti=time.monotonic()
    ans=do(out,name,b,[tuple(map(int,v.split(','))) for v in sys.argv[6:]],int(sys.argv[5]))
    ans['segundos']=time.monotonic()-ti
    Path(sys.argv[4]).write_text(json.dumps(ans,indent=2,sort_keys=True,allow_nan=False)+'\n')
