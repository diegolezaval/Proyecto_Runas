"""Cribado estacionario de armónicos; no evolución ni predicción para fondos reales."""
import json,sys,math
from pathlib import Path
from time import monotonic
import numpy as np
from numpy.polynomial.legendre import leggauss,legval
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq
from scipy.sparse import diags,bmat
from scipy.sparse.linalg import eigsh,splu

root=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(root/'herramientas'),str(root/'checkpoints/Reserva/paso2_20261117')]
from modelo_m2 import BENCHMARK as m
import ensayo
from hashlib import sha256
prep=root/'validacion/P06/rama/perfil_w0.90000.csv'
raw=np.loadtxt(prep,delimiter=',',skiprows=1)
eps=.005; w=.9; start=monotonic()
mu,ga=leggauss(12); ga/=2
L={l:legval(mu,[0]*l+[1]) for l in range(7)}
P=L[2]
def proj(l,h):return float((2*l+1)*sum(ga*L[l]*h))
Ls=(0,2,4,6); Ls2=(0,2,4)
def tail(r,l,kappa):
    return sum(math.factorial(l+j)/math.factorial(j)/math.factorial(l-j)/(2*kappa*r)**j for j in range(l+1))
def ghost(r,h,l,nu,mm):
    d=mm**2-nu**2
    k=np.sqrt(d) if d>0 else 1j*np.sqrt(-d)
    return np.exp(-k*h)*tail(r+h,l,k)/tail(r,l,k)

def solve(h,R):
    time=monotonic()
    r=np.arange(1,round(R/h)+1)*h
    f,z=[CubicHermiteSpline(raw[:,0],raw[:,i],raw[:,i+1])(r) for i in (1,3)]
    n=len(r); lam,G,H=m.quartic,m.trilinear,m.mixed; W=G+H*z
    U=m.mass2+4*lam*f*f+G*z+.5*H*z*z
    C=m.mediator**2+H*f*f
    V=2*lam*f*f; Z=W*f
    # q of each component stands for r times physical field.
    def op(om,l):
        d0=2/h**2+l*(l+1)/r**2
        freq=(w+om,w-om,om)
        defs=[d0+u-nu*nu for u,nu in zip((U,U,C),freq)]
        for i,x in enumerate(defs):
            g=ghost(R,h,l,freq[i],(1.,1.,m.mediator)[i])
            if np.iscomplexobj(g): x=defs[i]=x.astype(complex)
            x[-1]-=g/h**2
        parts=[diags((-1/h**2,x,-1/h**2),(-1,0,1),shape=(n,n),format='csc') for x in defs]
        b,c=diags(V,format='csc'),diags(Z,format='csc')
        return bmat([[parts[0],b,c],[b,parts[1],c],[c,c,parts[2]]],format='csc')
    def eig(om):
        v0=np.tile(np.sin(np.pi*r/R),3)
        ev,u=eigsh(op(om,2),k=1,sigma=0.,tol=5e-11,v0=v0)
        return ev[0],u[:,0]
    Om=brentq(lambda x:eig(x)[0],.04370,.04387,xtol=2e-13)
    vv=eig(Om)[1].reshape(3,n)/r
    k=np.argmax(abs(vv[0]+vv[1])); vv/=vv[0,k]+vv[1,k]
    a,b,c=vv
    res=np.max(abs(op(Om,2)@(vv*r).reshape(-1)))
    d2=2*lam*a*b+.5*H*c*c; l1=2*lam*f*(a+b)+W*c
    S2=np.array([f*d2+l1*a,f*d2+l1*b,W*a*b+H*f*(a+b)*c])
    def force(om,l,S):
        u=splu(op(om,l)).solve((-S*r).reshape(-1)).reshape(3,n)
        return u
    second={l:force(2*Om,l,S2*proj(l,P*P)).real/r for l in Ls2}
    S3d=np.array([d2*a,d2*b,H*a*b*c])
    casc={}
    for j,(A,B,C2) in second.items():
        e=2*lam*(a*B+b*A)+H*c*C2
        l2=2*lam*f*(A+B)+W*C2
        casc[j]=np.array([f*e+l2*a+l1*A,f*e+l2*b+l1*B,
                          W*(a*B+b*A)+H*f*((a+b)*C2+(A+B)*c)])
    nu=w+3*Om; k3=np.sqrt(nu**2-1)
    amps={}
    for l in Ls:
        s=S3d*proj(l,P**3)+sum(y*proj(l,P*L[j]) for j,y in casc.items())
        radi=force(3*Om,l,s)[0,-1]/(np.exp(-1j*k3*R)*tail(R,l,1j*k3))
        amps[l]=radi
    rates=8*np.pi*k3*sum(abs(x)**2/(2*l+1) for l,x in amps.items())
    out=dict(h=h,R=R,Omega=Om,nu3=nu,k3=k3,group_speed=k3/nu,eig_res_sup=res,
        A={l:[x.real,x.imag] for l,x in amps.items()},C_Q_epsilon6=rates,C_E_epsilon6=nu*rates,
        flujo_Q_epsilon_0005=rates*eps**6,flujo_E_epsilon_0005=nu*rates*eps**6,
        t_libre_r20_a_r60=40/(k3/nu),seg=monotonic()-time)
    return out,(r,vv)

runs=[]; last=None
for h,R in ((.04,60.),(.02,60.),(.01,60.),(.02,80.),(.01,80.)):
    a,last=solve(h,R);runs.append(a);print(a,flush=True)

# Instantaneous (not retention) charges and auxiliary energy of identical shape.
r0,mode=last
base=root/'checkpoints/Reserva/mision_paquete_negativo_20261125'
man={p:s for s,p in map(str.split,(base/'SHA256SUMS').read_text().splitlines())}
ensayo.RADIUS=512
g=ensayo.Grid(.025)
r=g.r
vv=np.stack([np.interp(r,np.r_[0,r0],np.r_[0,x],right=0) for x in mode])
a,b,c=vv; Om=runs[-1]['Omega']
D=eps*(a+b)[None,:]*P[:,None]
V=1j*eps*((w+Om)*a+(w-Om)*b)[None,:]*P[:,None]
Z=2*eps*c[None,:]*P[:,None]
mask=.5+.5*np.cos(np.pi*np.clip((r-20)/10,0,1))
Pnorm=6*float(sum(ga*P**2))
def energy(Q,V,Z,Zv,k=None):
    dens=abs(V)**2+.5*Zv**2+m.potential(abs(Q),Z)
    nr=g.n if k is None else k
    Aq=np.sum(ga[:,None]*dens,axis=0)
    Dq=np.sum(ga[:,None]*(abs(np.diff(Q,axis=1))**2+.5*np.diff(Z,axis=1)**2),axis=0)
    faces=(g.c*Dq)
    e=sum(g.w[:nr]*Aq[:nr])+sum(faces[:nr-1])
    if k is not None:e+=.5*faces[nr-1]
    else:e+=g.wall*sum(ga*(abs(Q[:,-1])**2+.5*Z[:,-1]**2))
    e+=Pnorm*sum(g.w[:nr]/r[:nr]**2*(abs(eps*(a+b)[:nr])**2+.5*(2*eps*c[:nr])**2))
    return float(4*np.pi*e)
def charge(Q,V):
    den=np.sum(ga[:,None]*np.imag(Q.conj()*V),axis=0)*g.w*8*np.pi
    return np.array([np.sum(den),np.sum(den[:g.port]),np.sum(den[:g.core])])
preps={}
for name in ('cargada','gemela'):
    n=f'datos/estados_iniciales/R512_h0.025_{name}.npz'; p=base/n
    hex=sha256(p.read_bytes()).hexdigest(); assert hex==man[n]
    with np.load(p,allow_pickle=False) as f:
        q,v=f['q'],f['v']
        assert (f['tau'],f['R'],f['dx'])==(300,512,.025)
    Phi,PV=q[0]+1j*q[1],v[0]+1j*v[1]
    rotor=np.exp(1j*np.angle(sum(g.w[r<10]*Phi[r<10])))
    raisePhi=Phi[None,:]+rotor*D; raiseV=PV[None,:]+rotor*V
    raiseZ=q[2][None,:]+Z; raiseZv=np.broadcast_to(v[2][None,:],raiseZ.shape)
    pp,pv,zz,zv=[np.broadcast_to(x,(len(mu),g.n)) for x in (Phi,PV,q[2],v[2])]
    initQ=charge(pp,pv); addQ=charge(raisePhi,raiseV)-initQ
    DQ=charge(raisePhi,1j*mask*raisePhi)[0]
    delta=-addQ[0]/DQ
    Vcorr=raiseV+1j*delta*mask*raisePhi
    # Remove the angular mode gradient term from the base energy.
    ang=4*np.pi*Pnorm*g.w/r**2*((eps*(a+b))**2+.5*(2*eps*c)**2)
    vals=[energy(raisePhi,Vcorr,raiseZ,raiseZv,k)-energy(pp,pv,zz,zv,k)+sum(ang if k is None else ang[:k])
          for k in (None,g.port,g.core)]
    preps[name]=dict(sha=hex,ang_fase=float(np.angle(rotor)),ajuste=delta,Q_sin_corregir=addQ.tolist(),
        Q_corregido=(charge(raisePhi,Vcorr)-initQ).tolist(),trabajo_E_total_r60_r40=vals)
out=dict(alcance='Referencia estacionaria perturbativa y costos iniciales de preparación algebraica; no retención, contraste dinámico ni evolución 2D',
  epsilon=eps,potencias=dict(cuadrupolo=2,armonica_radiativa=3,orden_flujo=6),referencia=runs,
  preparaciones=preps,segundos=monotonic()-start)
Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n')
