"""Direct projector: two sheets, full geometric continuation, and open Volterra bounds."""
import sys, json, ctypes as ct, subprocess
from pathlib import Path
import numpy as np
import mpmath as mp
from mpmath import iv
WORK=Path(__file__).resolve().parent
PRE=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(PRE))
import calcular as prev
from modos import all_modes
from umbral import report as threshold
mp.mp.dps=110;iv.dps=100
I=iv.mpf;Z=iv.mpc
UNIT=mp.mpf(2)**-112
def ends(x):return [mp.mpf(t) for t in x._mpi_]
def mag(x):return max(map(abs,ends(x)))
def low(x):return ends(x)[0]
def high(x):return ends(x)[1]
def display(x):
 a,b=ends(x);pad=mp.mpf('1e-28')*max(mp.mpf('1e-60'),abs(a),abs(b))
 return [mp.nstr(a-pad,34),mp.nstr(b+pad,34)]
def box(x):return I([-x,x])
def disk(x):return Z(box(x),box(x))
def cconj(x):return Z(x.real,-x.imag)
def eip(x):return Z(iv.cos(x),iv.sin(x))
def dec(x):return mp.nstr(x,99).encode()
def mid(x):return (low(x)+high(x))/2
def complexout(x):return [display(x.real),display(x.imag)]
def pos(x):return mp.nstr(high(x)*(1+mp.mpf('1e-26')),32)
def ivabs_lower(z):return low(abs(z))
def setup():
 so=Path('nativo.so').resolve()
 subprocess.run(['cc','-O2','-fPIC','-shared','-ffp-contract=off',str(WORK/'nativo.c'),'-o',str(so),'-lquadmath','-lm'],check=True)
 L=ct.CDLL(str(so))
 a=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')
 L.recurrence.argtypes=[ct.c_int,ct.c_int,ct.c_char_p,a,a,a,a,ct.c_void_p]
 L.prefix.argtypes=[ct.c_int,a,a,a,ct.c_char_p,ct.c_char_p,ct.c_void_p]
 return L
def get(buff,N):
 return [mp.mpf(buff.raw[64*i:64*(i+1)].split(b'\x00')[0].decode()) for i in range(N)]
def collar(rho):
 h=I(1)/40
 xx=[60+(j-160+I(1)/2)*h for j in range(241)]
 l=[(z-h/2)**2/(h*h*(z*z+h*h/12)) for z in xx]
 r=[(z+h/2)**2/(h*h*(z*z+h*h/12)) for z in xx]
 s=-6400+(rho+1)**2/rho/h**2
 u=s+l[0]+r[0]-l[0]*rho*xx[0]/(xx[0]-h)
 for j in range(1,160):
  assert ivabs_lower(u)>0
  u=s+l[j]+r[j]-l[j]*r[j-1]/u
 v=s+l[239]+r[239]-r[239]*rho*xx[239]/xx[240]
 for j in range(238,159,-1):
  assert ivabs_lower(v)>0
  v=s+l[j]+r[j]-r[j]*l[j+1]/v
 return r[159]/u,l[160]/v
def volterra(k,N):
 # Allows k to be an entire real band (positive).
 sk=iv.sin(k);s0=low(sk)
 assert N>1 and s0>0
 S=I(4)/(3*(N-1)*I(s0))
 assert high(S)<mp.mpf('.25')
 M=1/(1-S);e=S*M
 # Explicit differentiated rotating-basis equation. Off-diagonal phase
 # derivatives are summed by parts using |1-exp(2ik)|=2 sin(k).
 Amp=((I(2)/3)+1/(3*I(s0))+I(4)/(3*I(s0)**2))/(N-1)
 Osc=(3+S)*(I(13)/9)/(2*I(s0)**2*(N-1))
 deriv=M*M*(Amp+Osc)
 # r = f_(N-1)/f_N. A bound independent of the arbitrary plane phase.
 e0=1-2*e
 dR=1+2*e/e0+2*sk*(deriv/e0+2*e*deriv/e0**2)
 return M,e,deriv,dR
def open_tail(k,N,mt,E,parameters):
 # Exterior projection of the *unit Jost solution* from j=N to infinity.
 # D_j = 3(j+.5)^2+.25; r_j/sqrt(w_j) is bounded and increasing.
 t0=(N+I('.5'))/iv.sqrt(I(3*N*N+3*N+1)/192000)
 top=iv.sqrt(I(64000))
 r0=eip(k)
 result=[]
 S=E/mt
 # Error after extracting the unmodulated plus wave using Abel.
 drift=t0*E+top*S*mt+(top-t0)*mt
 cl,cr,nrm,rho=parameters
 for l,r,n,rr in zip(cl,cr,nrm,rho):
  pr=((-1)**N)*(r*rr**(N-2479)-l*rr**(N+2241))/n
  gp=1+rr*r0;gm=1+rr*cconj(r0)
  er=high(drift*(1/abs(gp)+1/abs(gm)))
  result.append(pr*(t0/gp+disk(er)))
 return result
def sizes(b):
 return [np.ascontiguousarray(np.array(x,dtype=float)) for x in ([q['vec'] for q in b],[q['weights'] for q in b],[[q['rho'],*q['tip'],q['norm']]for q in b])]
def prefix(lib,branch,theta,vec):
 f,p,_=branch
 n=len(f)-1
 buf=ct.create_string_buffer(64*36)
 lib.prefix(n,np.ascontiguousarray(f[:-1]),np.ascontiguousarray(p[:-1]),np.ascontiguousarray(vec[:,159:161]),dec(mid(iv.cos(theta))),dec(mid(iv.sin(theta))),buf)
 z=np.array(get(buf,36),dtype=object).reshape(2,3,6)
 rr=[];dd=[]
 for face in z:
  R=[];D=[]
  for re,im,l1,dre,dim,l1d in face:
   guard=UNIT*(n+2)*1024
   R.append(Z(re,im)+disk(guard*l1));D.append(Z(dre,dim)+disk(guard*l1d))
  rr.append(R);dd.append(D)
 return rr,dd
def compact_rhs(pair):
 mx=max(ie[2].shape[1] for ie in pair.values())
 a=np.zeros((12,mx))
 for i,(_,_,rhs) in enumerate(pair.values()):a[6*i:6*i+6,:rhs.shape[1]]=rhs
 return a
def stationary(lib,k,N,RHS,modes,quad):
 # Rounding at the coefficient/recurrence level, not an interval march in the
 # degenerate face coordinates. Bound basis multiplicatively by residual.
 vec,wg,par=modes
 buf=ct.create_string_buffer(64*220)
 assert lib.recurrence(N,RHS.shape[1],dec(mid(k)),RHS,vec,wg,par,buf)==220
 v=get(buf,220); pp,ss,p,s,ac,P,mind,maxdet,*tail=v[:16]
 P=max(1,2*P)
 dm=mind-UNIT*4096*P**2
 step=UNIT*4096*P**2/dm
 assert dm>0 and (N+1)*step<mp.mpf('.0001')
 Er=4*P*(N+1)*step
 EP=Er+UNIT*4096*(N+2)*P
 lump=lambda a,e:I(a)+box(e)
 pp,ss,p,s,ac=[lump(a,Er) for a in (pp,ss,p,s,ac)]
 fi=eip(-k)
 al=p*fi-pp
 be=s*fi-ss
 alpha_min=ivabs_lower(al)
 assert alpha_min>0
 mt,E,Ld,Lr=volterra(k,N)
 excursion=high(2*E/(1-2*E))
 m0=-be/al
 m=m0+disk(2*mag(m0.imag)*excursion)
 fac0=-1/(ac*al)
 fac=fac0*(1+disk(excursion))
 # Three geometric continuations are included, with the same frozen scalars
 # as the archive. The frozen scalar parameters are binary64 data.
 rh,cl,cr,nr=[],[],[],[]
 for ti in range(2):
  rr,l,r,nn=map(lambda x:I(float(x)),par[ti])
  rh.append(rr);cl.append(l*I(float(vec[ti,0]))/I('2240.5'))
  cr.append(r*I(float(vec[ti,239]))/I('2479.5'));nr.append(nn)
 Ge=open_tail(k,N,mt,E,(cl,cr,nr,rh))
 # Projections use unrounded infinite geometric definition on the frozen
 # parameters. finite-history amplitudes are taken directly from the recorder.
 # Internal arithmetic and weight-power assembly roundoff covered below.
 piv=v[16:]; M=[]
 fv=[[I(float(z)) for z in arr[159:161]] for arr in vec]
 wp,wr,pf,ff=tail[:2],tail[2:4],tail[4:6],tail[6:8]
 for g in range(12):
  Su,nb,hl,hr,h0,h1,ql,qr,q0,q1,nq0,nq1,al0,al1,aw0,aw1,nparent=piv[17*g:17*g+17]
  eb=UNIT*mp.mpf("2e7")*nparent # L1 error from 24 filtered passes (||A/lambda||_1<1.1).
  es=EP*nb+2*P*eb
  to=lump(Su,es)
  answers=[];initial=[]
  for j in range(2):
   EG=12*P*EP*nb+8*P**2*eb
   hh=lump((hl,hr)[j],EG*ff[j])
   rr=lump(pf[j],EP*ff[j])
   gg=hh+m*to*rr
   ini=I((ql,qr)[j])
   for i in range(2):
    hh_i=lump((h0,h1)[i],EG*wr[i])
    pp_i=lump(wp[i],EP*wr[i])
    hh_i=hh_i+m*to*pp_i+fac*to*Ge[i]
    gg-=fv[i][j]*hh_i
    ini-=fv[i][j]*lump((q0,q1)[i],UNIT*4096*(N+2)*(nq0,nq1)[i])
   aa=lump((al0,al1)[j],eb*ff[j])-sum(fv[i][j]*lump((aw0,aw1)[i],eb*wr[i]) for i in range(2))
   answers.append((gg,aa));initial.append(ini)
  M.append((answers,initial))
 return M,{"J":N,"S":pos(E/mt),"Jost_coef_error":pos(E),"Jost_k_deriv":pos(Ld),"Robin_k_deriv":pos(Lr),
           "base_error_abs":mp.nstr(Er,24),"Green_m_parte_imaginaria":display(m.imag),
           "R_resolvente_Jost_m0":complexout(m0),"modulo_inferior_alpha":mp.nstr(alpha_min,26)}
# mpmath.iv does not expose asin on all releases: use atan2 in first quadrant.
def end_angle(k,m):
 x=iv.sqrt(m*m+6400*iv.cos(k/2)**2)/2000
 return 2*iv.atan2(x,iv.sqrt(1-x*x))
def useful_k(m,mu):
 return end_angle(I(0),m)-end_angle(mu,m)
def sample(lib,k,pair,rhs,modes,kap):
 N=max(rhs.shape[1]+26,int(mp.ceil(16/mid(k)))+1)
 mats,g=stationary(lib,k,N,rhs,modes,True)
 rh=-eip(k)
 ks=collar(rh)
 vv=modes[0];out={}
 for j,(name,branch) in enumerate(pair.items()):
  vals={}
  f=branch[0]
  for field,m,g0,g1 in [('Phi',1,0,1),('chi',100,2,None)]:
   for s in (-1,1):
    theta=s*end_angle(k,m)
    if s==-1:
     PP,DD=prefix(lib,branch,-theta,vv)
     P=[[cconj(x) for x in z] for z in PP];Ptheta=[[-cconj(x) for x in z] for z in DD]
    else: P,Ptheta=PP,DD
    tau=eip(theta*(len(f)-1))
    gg=lambda A,i:A[i][g0]+(Z(0,1)*A[i][g1] if g1 is not None else 0)
    ana=[]
    for sheet in (-1,1):
     # e^{+ikj} in alternating coordinates is the lower lambda side.
     E=lambda u:u if sheet==-1 else cconj(u)
     K1,K2=map(E,ks)
     D=1-K1*K2
     U=[];U0=[];pr=[]
     for side in (0,1):
      idx=6*j+g0; W=Z(0,1)
      project=lambda p,q,nn: E(mats[p][0][side][nn])+(W*E(mats[q][0][side][nn]) if q is not None else 0)
      c0=mats[idx][1][side]+(W*mats[idx+1][1][side] if g1 is not None else 0)
      q=project(idx,idx+1 if g1 is not None else None,0)
      v=project(idx+3,idx+4 if g1 is not None else None,0)
      qa=project(idx,idx+1 if g1 is not None else None,1)
      va=project(idx+3,idx+4 if g1 is not None else None,1)
      U.append(tau*(-Z(0,1)*iv.sin(theta)*1000000*q+1000*v))
      U0.append(gg(P,side)+tau*(c0/2-Z(0,1)*iv.sin(theta)*1000000*qa+1000*va))
      pr.append(gg(Ptheta,side))
     Right=(U[1]-K2*U[0])/D
     taL=-K2/D;taR=1/D
     A=taL*U0[0]+taR*U0[1]
     ana.append((K1,Right,A,taL,taR,U0,pr))
    cf=Z(0,-1)/(2*iv.pi)
    a,b=ana
    R=(b[1]-a[1]+(b[3]-a[3])*a[5][0]+(b[4]-a[4])*a[5][1])*s*cf
    d=((b[0]-kap)*b[1]-(a[0]-kap)*a[1]+((b[0]-kap)*b[3]-(a[0]-kap)*a[3])*a[5][0]+((b[0]-kap)*b[4]-(a[0]-kap)*a[4])*a[5][1])*s*cf
    L=kap*R+d
    vel=-Z(0,1)*iv.sin(theta)*1000
    vals[field+str(s)]={"x_angular_Verlet":display(useful_k(m,k)),"hojas_R":[complexout(x[1]+x[2]) for x in ana],
     "hojas_L":[complexout(x[0]*(x[1]+x[2])) for x in ana],"X":complexout(R),"X_L":complexout(L),"v":complexout(R*vel),"v_L":complexout(L*vel),
     "d":complexout(d),"dot_d":complexout(d*vel),"derivada_angular_del_prefijo_LR":[complexout(z) for z in ana[0][6]]}
  out[name]=vals
 return {"salida":g,"pulsos":out}
def main():
 modes=all_modes();mp.mp.dps=110;iv.dps=100
 t=threshold(modes)
 pair,manifest=prev.load_payload(Path(sys.argv[2]))
 rhs=compact_rhs(pair)
 lib=setup()
 kap=collar(Z(-1,0))[0].real
 raws={}
 for k in ('.0002','.0001','.00005','.000025','.0000125','.00000625'):
  raws[k]=sample(lib,I(k),pair,rhs,sizes(modes),kap)
  print(k,flush=True)
 out={"umbral":t,"muestras_puntuales_no_cubren_bandas":raws,
 "cola_momento_certificada":False,"pasos_M2":0,"contribucion_derivada_continua_acotada":False}
 Path(sys.argv[3]).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
if __name__=='__main__':main()
