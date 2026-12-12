"""Densidad PL periódica en rejilla uniforme, sin masas puntuales.
Cálculo diagnóstico: solo la porción regular representada por los nodos.
No encierra el salto físico ni los cruces con los extremos excluidos.
"""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.fft import fft
from scipy.special import zeta
H=.001; CENTER=63.209155810178025; C=4*np.pi*60**2*40
START=900000
LAMBDA=6e-18

def weights(n,j,N,a,b,s):
    # Cada modo PL tiene un factor sinc² exacto (transformada del sombrero).
    return (1-s)*j[a]*np.sinc((n+a)/N)**2+s*j[b]*np.sinc((n+b)/N)**2

def integrate(F,N,field,J,stop=None,start=START,s0=0.,s1=1.,carrier=0):
    fac=C/2 if field=='chi' else C
    ss=np.array([-.5,.5])/np.sqrt(3)*(s1-s0)+(s0+s1)/2
    out=np.zeros((3,3)); maxcut=0.
    for k in range(start//N,J):
        left=max(start,k*N)
        right=min((k+1)*N,stop) if stop is not None else (k+1)*N
        if left>=right:break
        for l in range(left,right,65536):
            n=np.arange(l,min(l+65536,right),dtype=np.int64)
            nphase=n-carrier
            j={a:F[:,:,(nphase+a)%N] for a in [-1,0,1,2]}
            for s in ss:
                cur=weights(nphase,j,N,0,1,s)
                plus=weights(nphase,j,N,1,2,s)
                minus=weights(nphase,j,N,-1,0,s)
                U=cur[:,0]-cur[:,1]
                V=(plus.sum(axis=1)-minus.sum(axis=1))/2
                pairs=lambda x,y: np.stack([x[0].conj()*y[0],x[1].conj()*y[1],
                    (x[1]-x[0]).conj()*y[1]+x[0].conj()*(y[1]-y[0])])
                e=fac*pairs(U,V).real
                q=2*H*C*pairs(cur[:,1],cur[:,0]).imag if field=='Phi' else np.zeros_like(e)
                out[:,0]+=e.sum(axis=1)*(s1-s0)/2
                out[:,1]+=q.sum(axis=1)*(s1-s0)/2
                out[:,2]+=(e@(H*(n+s)-CENTER))*(s1-s0)/2
                maxcut=max(maxcut,float(np.max(np.abs(out[2]))))
    return out,maxcut

def infinite(F,N,field,carrier=0):
    # Group *all* n modulo N. Let x=n+(a+b)/2. Then 
    # [(n+a)(n+b)]^-2 = x^-4 (1-(a-b)^2/(4x²))^-2.
    # k=0,1 of that series; omitted terms bound one signed contribution
    # using its absolute summation, not a resolution difference.
    r=np.arange(N); f0=-((r-(START-carrier))//N)
    E=np.zeros(3);Q=np.zeros(3);Mom=np.zeros(3); tail_abs=np.zeros((3,3))
    fac=C/2 if field=='chi' else C
    def paired(x,y):
        return np.stack([x[0].conj()*y[0],x[1].conj()*y[1],
                  (x[1]-x[0]).conj()*y[1]+x[0].conj()*(y[1]-y[0])])
    for a in (0,1):
        A=F[:,:,(r+a)%N]; ga=np.sin(np.pi*(r+a)/N)**2
        for b in (-1,0,1,2):
            B=F[:,:,(r+b)%N]; gb=np.sin(np.pi*(r+b)/N)**2
            w=ga*gb/np.pi**4
            m=(a+b)/2; d=((a-b)/(2*N))**2; z=(r+m)/N+f0
            Z=lambda s:zeta(s,z)
            K=w*(Z(4)+2*d*Z(6))
            Km=w*N*(Z(3)+2*d*Z(5))+(carrier-m)*K
            # Remainder factor for sum of terms >= second; n >= START.
            er=4*((a-b)/(2*(START-carrier-.5)))**4
            prod=paired(A[:,0]-A[:,1],B.sum(axis=1))
            ch=paired(A[:,1],B[:,0])
            e=q=mo=0.
            for s in [.5-.5/np.sqrt(3),.5+.5/np.sqrt(3)]:
                g=(1-s,s);v={-1:-(1-s)/2,0:-s/2,1:(1-s)/2,2:s/2}
                e+=g[a]*v[b]/2
                mo+=g[a]*v[b]*(H*s-CENTER)/2
                if b in (0,1):q+=g[a]*g[b]/2
            E+=fac*e*(prod.real@K)
            Mom+=fac*(prod.real@(mo*K+H*e*Km))
            if field=='Phi':Q+=2*H*C*q*(ch.imag@K)
            tail_abs[:,0]+=fac*abs(e)*er*(abs(prod)@K)
            tail_abs[:,2]+=fac*er*(abs(prod)@(abs(mo)*K+H*abs(e)*Km))
            if field=='Phi':tail_abs[:,1]+=2*H*C*abs(q)*er*(abs(ch)@K)
    return np.column_stack([E,Q,Mom]),tail_abs

def run(root,field,N,J,carrier=0):
    a,b=[np.load(root/f'{x}_{field}_{N}.npz') for x in ('original','adelantada')]
    k=a['bins'];j=k!=0;k=k[j]
    assert np.array_equal(a['bins'],b['bins'])
    assert np.max(np.abs(a['nodes'][j]-2*np.pi*k/N))<1e-15
    # Stored weights are step*density. DFT returns the exact prefactor.
    g=np.zeros((2,2,N),dtype=complex)
    g[:,:,k]=np.asarray([a['values'][:2,j],b['values'][:2,j]])*np.exp(-1j*(2*np.pi/N)*((k*carrier)%N))
    F=fft(g,axis=-1,workers=1); del g
    result,_=integrate(F,N,field,J,carrier=carrier)
    whole,remainder=infinite(F,N,field,carrier)
    finite=sum(integrate(F,N,field,J,r,l,s,t,carrier)[0] for l,r,s,t in [
        (900000,900001,.125,1.),(900001,900127,0.,1.),(900127,900128,0.,.875)])
    # Residues after JN.  |sinc((n+a)/N)|² <= 1/[pi²(k-1/N)²].
    # Preserve the difference BEFORE taking norms; bound each full alias
    # using Cauchy for DFT sequences (only this fixed PL interpolant).
    norm=lambda x: np.sqrt(np.sum(abs(x)**2,axis=-1))
    rr,ll=norm(F[:,0]),norm(F[:,1])
    dr,dl=norm(F[1,0]-F[0,0]),norm(F[1,1]-F[0,1])
    v=rr+ll; d=dr+dl
    fv=np.array([v[0]**2,v[1]**2,d*(v[0]+v[1])]);fq=np.array([rr[0]*ll[0],rr[1]*ll[1],dl*rr[1]+ll[0]*dr])
    # At k>=J (J>=2) k-1/N >= k*(1-1/(NJ)).
    # For centered positive moment h(n+s)-c <= hN(k+1).
    t=1/(np.pi**4*(1-(carrier+1)/(N*J))**4)
    Z=lambda p:J**(-p)+J**(1-p)/(p-1)
    fac=C/2 if field=='chi' else C
    err=np.transpose([fac*fv*t*Z(4),
                      (2*H*C*fq*t*Z(4)) if field=='Phi' else np.zeros(3),
                      fac*fv*t*H*N*(Z(3)+Z(4))])
    # These are analytic tail majorants for the exact arithmetic PL input;
    # FFT, summation, unrepresented arcs and nodal model have separate errors.
    # Split at far alias J_star. W is negligible before it and after
    # it use the same absolute analytic alias tail estimate, W<=1.
    J_star=2**32
    prem=(LAMBDA*(J_star*N))**32/float(__import__('math').factorial(32))
    # Before J complete aliases use |sinc|<=1, not the bound for the tail.
    werr=np.transpose([fac*fv*(J+t*Z(4)),2*H*C*fq*(J+t*Z(4)),
               fac*fv*H*N*(J*J+t*(Z(3)+Z(4)))])*prem
    zz=lambda p:J_star**(-p)+J_star**(1-p)/(p-1)
    werr+=np.transpose([fac*fv*t*zz(4),2*H*C*fq*t*zz(4),
               fac*fv*t*H*N*(zz(3)+zz(4))])
    if field=='chi':werr[:,1]=0
    assert np.all(abs(result-whole)<err+1e-12)
    return dict(campo=field,FFT=N,alias=J,carrier=carrier,E_Q_M=result.tolist(),
        cola_mayorante_PL=err.tolist(),infinito_E_Q_M=whole.tolist(),resto_serie_alias=remainder.tolist(),diferencia_max_1_menos_W_2_PL=werr.tolist(),bloque_fraccionario=finite.tolist(),
        max_W_en_bloque_finito=prem,inicio=START,
        invalido_como_cota_del_salto_fisico=True)
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:3]);N,J=map(int,sys.argv[3:5]);carrier=int(sys.argv[5]) if len(sys.argv)>5 else 0
    r=[run(root,f,N,J,carrier) for f in ('chi','Phi')]
    out.write_text(json.dumps(dict(orden=['original','adelantada','resta'],filas=r),indent=2)+'\n')
