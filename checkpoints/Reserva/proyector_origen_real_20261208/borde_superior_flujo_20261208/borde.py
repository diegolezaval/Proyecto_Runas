"""Cota geométrica y diagnóstico de salto continuo en el borde FV superior."""
import os, sys, json, hashlib
from pathlib import Path
import numpy as np
import mpmath as mp
from mpmath import iv
from scipy.linalg import solve_banded
D=Path(__file__).resolve().parent
S=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(S))
import calcular as prev
from modos import all_modes
from par import weights
from proyeccion import projection, after_reader
from gap import rigorous_gap, gain
iv.dps=75; mp.mp.dps=90
def mm(a): return tuple(mp.mpf(t) for t in a._mpi_)
def I(x): return iv.mpf(x)
def fmt(a): return mp.nstr(a,35)
def lo(a): return mm(a)[0]
def hi(a): return mm(a)[1]
def bound(a):
 a,b=mm(a); pad=mp.mpf("1e-58")*max(1,abs(a),abs(b))
 return [mp.nstr(a-pad,64),mp.nstr(b+pad,64)]
def certify():
 h=I(1)/40; eta=I('0.0001')
 x=[60+(j-160+I(1)/2)*h for j in range(241)]
 L=[(1-h/2/t)**2/(h*h*(1+(h/t)**2/12)) for t in x]
 R=[(1+h/2/t)**2/(h*h*(1+(h/t)**2/12)) for t in x]
 df=eta/((1-eta)*h*h) # |s(-1+δ)-s(-1)| / |δ|
 out=[]
 for inds,left,right,t in [(list(range(160)),L,R,x[0]/(x[0]-h)),(list(range(239,159,-1)),R,L,x[239]/x[240])]:
  j=inds[0]; P0=left[j]+right[j]-6400+left[j]*t; B=df+left[j]*t
  minp=lo(abs(P0)-eta*B)
  for pr,j in zip(inds,inds[1:]):
   c=left[j]*right[pr]
   sep=abs(P0)-eta*B
   assert lo(sep)>0
   B=df+c*B/(abs(P0)*sep)
   P0=left[j]+right[j]-6400-c/P0
   minp=min(minp,lo(abs(P0)-eta*B))
  k0=right[j]/P0; kb=right[j]*B/(abs(P0)*(abs(P0)-eta*B))
  out.append((k0,kb,minp))
 assert hi(out[0][1])<mp.mpf('1.037')
 return {"kappa":bound(out[0][0]),"K1_Lipschitz_disco":bound(out[0][1]),"D_en_borde":bound(1-out[0][0]*out[1][0]),"pivotes_min_absoluto":[fmt(t[2]) for t in out]}

def transfer(rho):
 h=np.longdouble(1)/40
 x=60+(np.arange(241,dtype=np.longdouble)-159.5)*h
 l=(x-h/2)**2/(h*h*(x*x+h*h/12)); r=(x+h/2)**2/(h*h*(x*x+h*h/12))
 e=rho+1/rho+2
 d=-6400+1600*e+l+r
 y=d[0]-l[0]*rho*x[0]/(x[0]-h); w=d[239]-r[239]*rho*x[239]/x[240]
 for j in range(1,160): y=d[j]-l[j]*r[j-1]/y
 for j in range(238,159,-1): w=d[j]-r[j]*l[j+1]/w
 return r[159]/y,l[160]/w

def overlap(a,b):
 a=a[:,None]
 # Native trace dot, extended accumulator, clock counts from each launch.
 return np.sum(np.asarray(a.real,np.longdouble)*np.asarray(b.real,np.longdouble)
        -np.asarray(a.imag,np.longdouble)*np.asarray(b.imag,np.longdouble)
        +1j*(np.asarray(a.real,np.longdouble)*np.asarray(b.imag,np.longdouble)
              +np.asarray(a.imag,np.longdouble)*np.asarray(b.real,np.longdouble)),axis=0)

def calculate(pair, ns, kk):
 ans={}
 bases=all_modes()
 wvals=np.array([b['vec'][159:161] for b in bases]).T
 h=1/40;dt=.001
 for n in ns:
  ix=np.arange(n,dtype=np.float64)
  w=3*ix*ix+3*ix+1
  c=4800*ix*ix/w; e=4800*(ix+1)**2/w
  ww=np.stack(weights(n,True)[4:6])
  # Bound only the length of the arbitrary right closure variation,
  # NOT the physical boundary error. Coarse close via outgoing plane/r.
  for k in kk:
   rho0=-np.exp(-1j*np.longdouble(k))
   lam=float(6400-6400*np.sin(np.longdouble(k)/2)**2)
   solutions=[]
   for rho in (rho0,rho0.conjugate()):
    ab=np.zeros((3,n),np.complex128)
    ab[0,1:]=-e[:-1];ab[2,:-1]=-c[1:]
    ab[1]=c+e-lam
    ab[1,-1]-=e[-1]*rho*(n-.5)/(n+.5)
    rhs=np.zeros((n,12))
    for j,(_,_,rv) in enumerate(pair.values()): rhs[:rv.shape[1],6*j:6*(j+1)]=rv.T
    res=solve_banded((1,1),ab,rhs,check_finite=False)
    # Functionals of both faces, with both auxiliary vectors; exact finite
    # geometry sampled in binary64 for this diagnostic.
    aux=(ww.astype(np.longdouble)@res.real.astype(np.longdouble)
              +1j*(ww.astype(np.longdouble)@res.imag.astype(np.longdouble)))
    face=res[2399:2401]-wvals@aux
    solutions.append(face)
   ans.setdefault(str(n),{})[str(k)]={}
   k12=[transfer(rho0),transfer(rho0.conjugate())]
   for j,(name,(face,px,rv)) in enumerate(pair.items()):
    m=len(face)-1
    Q=np.asarray(face[:-1],np.longdouble)-np.einsum('ab,nbc->nac',wvals.astype(np.longdouble),px[:-1].reshape(m,2,3).astype(np.longdouble))
    first=rv[:3,2399:2401].T-wvals@(ww[:,:rv.shape[1]].astype(np.longdouble)@rv[:3].T.astype(np.longdouble))
    row={}
    for field, mass in (('Phi',1),('chi',100)):
     for s in (-1,1):
      t=s*2*np.arcsin(np.longdouble(dt)/2*np.sqrt(np.longdouble(mass*mass+lam)))
      rot=np.exp(1j*t*np.arange(m,dtype=np.longdouble))
      ix0=6*j+(0 if field=='Phi' else 2)
      u=lambda a,b: a[...,b]+1j*a[...,b+1] if field=='Phi' else a[...,b].astype(np.clongdouble)
      P=overlap(rot,u(Q,0 if field=='Phi' else 2))
      z0=np.exp(1j*t*m)
      q=u(first,0 if field=='Phi' else 2)
      # Exact unilateral retoma transform; rho labels fixed across signs.
      vals=[]; svals=[]
      for so,(k1,k2) in zip(solutions,k12):
       a=q/2+(-1j*np.sin(t)/dt**2)*u(so,ix0)+u(so,ix0+3)/dt
       V=P+z0*a
       R=(V[1]-k2*V[0])/(1-k1*k2)
       vals.append(np.array([k1*R,R],dtype=np.clongdouble)); svals.append(a)
      jump=s*(vals[0]-vals[1])/(2j*np.longdouble(np.pi))
      vel=(-1j*np.sin(t)/dt)*jump
      def entries(arr):return [[float(z.real),float(z.imag)] for z in arr]
      row[f'{field}_{s:+d}']={"salto_q_sobre_2pi_i_LR":entries(jump),"salto_v_sobre_2pi_i_LR":entries(vel),
            "d_q":entries([jump[0]-np.longdouble(KAPPA)*jump[1]])[0],
            "d_v":entries([vel[0]-np.longdouble(KAPPA)*vel[1]])[0],
            "prefijo_magnitud_LR":list(map(float,abs(P)))}
    ans[str(n)][str(k)][name]=row
 return ans

if __name__=='__main__':
 geo=certify(); KAPPA=(mp.mpf(geo["kappa"][0])+mp.mpf(geo["kappa"][1]))/2; KAPPA=fmt(KAPPA)
 pair,manifest=prev.load_payload(Path(sys.argv[2]))
 raw=projection(pair); gap=rigorous_gap(prev)
 gtop=bound(gain(I('-.9992'))[0])
 out={"geometria":geo,"kappa_exacta_definicion":"K1(-1), h=1/40, recurrencia racional del collar",
      "retomas_sha":{k:v['sha256_campos_retoma'] for k,v in manifest['ramas'].items()},
      "espectro_fisico_alto_antes_del_lector":raw,
      "hueco_polo_superior_y_ganancia":gap,
      "cluster_leido":after_reader(raw,gap,all_modes(),geo,gtop),
      "espectro_exploratorio_dos_cierres":calculate(pair,[360000,480000],[.000025,.00005,.0001,.0002]),
      "cota_infinita":False,"pasos_M2":0}
 Path(sys.argv[3]).write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+"\n")
