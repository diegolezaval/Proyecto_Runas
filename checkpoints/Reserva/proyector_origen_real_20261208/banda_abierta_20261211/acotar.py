"""Build a signed projected jump with a full causal prefix and open Weyl data."""
import sys, json, ctypes as ct, hashlib, subprocess, math, argparse
from pathlib import Path
import numpy as np
import mpmath as mp
from mpmath import iv
from lector_banda import I,Z,j,J,lo,hi,box,dz,theta,Reader
from larga_banda import jets,evaluate
HERE=Path(__file__).resolve().parent
L=np.longdouble
def sha(p):
 with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def S(x):return str(x)
def V(x):return I(S(x))
def up(x):
 return mp.nstr(hi(x)*(1+mp.mpf('1e-26'))+mp.mpf('1e-85'),31)
def mpv(x):
 a,b=x.as_integer_ratio();return mp.mpf(a)/b
def pt(x):return np.array(x,dtype=L,order='C')
def read(p):return json.loads(p.read_text())
def report(x):
 return [float(np.nextafter(float(lo(x)),-np.inf)),float(np.nextafter(float(hi(x)),np.inf))]
def pack(z):return [report(z.real),report(z.imag)]
def pol(a,t):
 v=d=I(0)
 for c in a[::-1]:d=d*t+v;v=v*t+V(c)
 return v,d
def lib(w):
 dest=w/'compacto.so'
 subprocess.run(['cc','-O3','-shared','-fPIC','-ffp-contract=off',HERE/'compacto.c','-o',dest,'-lquadmath','-lm'],check=True)
 s=ct.CDLL(str(dest)); A=np.ctypeslib.ndpointer(dtype=L,flags='C_CONTIGUOUS')
 B=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
 s.compact.argtypes=[ct.c_int,ct.c_int]+[A]*10 # scalar-pair, diagonal, links, weights, rhs, rhs-error, four outputs
 s.filter128.argtypes=[ct.c_int,A,A,A];s.filter128.restype=ct.c_int
 s.history.argtypes=[ct.c_int,B,B,B,ct.c_char_p,A];s.history.restype=None
 return s
def geometry(N,modes):
 l=np.arange(N,dtype=L); x=l+L('.5')
 a=np.zeros(N+1,dtype=L)
 u=1/(3*np.arange(1,N+1,dtype=L)**2)
 a[1:]=1600/np.sqrt(1-u+u*u)
 diag=3200+1600/(3*l*l+3*l+1)
 rt=np.sqrt((3*l*l+3*l+1)/L(192000))
 alt=np.ones(N,dtype=L);alt[1::2]=-1
 w=np.zeros((5,N),dtype=L);w[0,2399]=-1/rt[2399];w[1,2400]=1/rt[2400]
 pars=[]
 for z,m in enumerate(modes):
  rho=I(float(m['rho']));norm=I(float(m['norm']))
  cl=I(float(m['tip'][0]))*I(float(m['vec'][0]))/I('2240.5')/norm
  cr=I(float(m['tip'][1]))*I(float(m['vec'][239]))/I('2479.5')/norm
  pars.append((rho,cl,cr))
  pl,pr,r=[L(str((lo(o)+hi(o))/2)) for o in (cl,cr,rho)]
  pg=alt*x/rt
  w[z+2,:2240]=pl*r**(2240-l[:2240])*pg[:2240]
  w[z+2,2240:2480]=(m['weights'].astype(L)*m['vec'].astype(L)/L(m['norm']))*alt[2240:2480]/rt[2240:2480]
  if z==0:w[z+2,2480:]=pr*r**(l[2480:]-2479)*pg[2480:]
  if z==0:w[z+2]-=pl*r**(2241+l)*pg
  if z==1:
   w[4]=w[3]-pl*r**(2241+l)*pg
   w[4,2480:]+=pr*r**(l[2480:]-2479)*pg[2480:]
 return diag,a,w,rt,alt,pars
def filtered(raw,w,rt,alt,diag,a):
 groups,n0=raw.shape;G=n0+24; assert G<len(rt)-1
 cur=np.zeros((groups,G),dtype=L);cur[:,:n0]=raw*rt[:n0]*alt[:n0]
 obs=w[:2,:G].copy()
 norm=lambda z:np.sqrt(np.sum(z*z,axis=1,dtype=L))
 def dot(z):
  return w[[0,1,2,4],:G]@z.T
 pols=[dot(cur)]
 nrm=norm(cur);err=64*np.finfo(L).eps*nrm
 for g in range(24):
  # Corrected FV scaled by 6400; support grows by one each iteration.
  err=L('1.1')*(err+128*np.finfo(L).eps*norm(cur))
  nxt=cur*(diag[:G]/6400)
  nxt[:,1:]+=cur[:,:-1]*(a[1:G]/6400)
  nxt[:,:-1]+=cur[:,1:]*(a[1:G]/6400)
  cur=nxt
  pols.append(dot(cur))
 bnd=np.sqrt(np.sum(w[[0,1,2,4],:G]**2,axis=1,dtype=L))[:,None]
 per=(err+L('2e-12')*nrm)*bnd
 return cur,err*np.sqrt(L(G)),pols,per
def prefix(s,q,p,vec):
 n=len(q)-1
 assert n in (600000,984000)
 out=[]
 for mass in (1,100):
  at=theta(I(0),mass);c=(hi(at)+lo(at))/2
  y=np.zeros((6,13),dtype=L)
  s.history(n,np.ascontiguousarray(q[:-1]),np.ascontiguousarray(p[:-1]),vec,mp.nstr(c,80).encode(),y)
  out.append((c,y))
 return n,out
def hist_jet(prefix,k,m,sg):
 n,coef=prefix; ctr,res=coef[0 if m==1 else 1]
 th=theta(k,m); d=-I('.0016')*k*iv.sin(k)/iv.sin(th)
 lag=(th-I(ctr))*n; t=J(lag,n*d)
 val=[]
 for row in res:
  acc=J(Z(0,0));r=V(row[-1]); assert hi(abs(lag))<mp.mpf('.001')
  for i in range(5,-1,-1):
   z=Z(V(row[2*i]),V(row[2*i+1]))
   acc=acc*j*t+z
  # The absolute phase-rotation and sequential summation error, including
  # conversion of the frozen angle, is smaller than 2^-53 N times raw L1.
  u=(I(2)**-100*(n+1)+I(2)**-62)*r
  e=r*iv.exp(abs(lag))*abs(lag)**6/720
  ed=r*iv.exp(abs(lag))*abs(lag)**5/120*abs(t.d)
  acc=J(acc.v+dz(e+u),acc.d+dz(ed+u*abs(t.d)))
  if sg<0:acc=J(Z(acc.v.real,-acc.v.imag),Z(acc.d.real,-acc.d.imag))
  val.append(acc)
 return val,J(sg*th,sg*d)
def evaluate_native(cache,k):
 a,x,A,_,P,U,B=cache
 lam=6400*iv.cos(k/2)**2
 dl=-3200*k*iv.sin(k)
 t=(lam-I(a))/I(x);td=dl/I(x)
 assert hi(abs(t))<mp.mpf('1.0000001')
 def ev(row,e):
  y,d=pol(row,t)
  # Residual estimate absolute on |t|<=2; a real subinterval has disk
  # of radius >=0.9999999 for Cauchy. Read conversion padding separately.
  e=I(S(e))*I('1.000001')+I('1e-60')
  return J(y+box(e),(d+box(e*I('1.000001')))*td)
 # U[0] is eta; C stores the four projection errors at U[1:5].
 bas=[[ev(z,U[1+r]) for r,z in enumerate(A[s])] for s in (0,1)]
 pb=[ev(z,e[0]) for z,e in zip(P[:12],B)]
 H=[[ev(z,e[i+1]) for i,z in enumerate(p)] for p,e in zip(P[12:].reshape(12,5,6),B)]
 return bas,pb,H,lam,dl,t,td
def endcap(k,P,U,t,td,N):
 # State norm in co-rotating free plane-wave basis: transform the
 # signed first difference, not a difference of two enclosures.
 out=[]; sin0=iv.sin(k); ksup=I(hi(k));den=2*sin0
 # The propagated fundamental is exact. The lifted coefficient error at
 # j=N is common to q_N and q_(N-1).
 ev=[pol(z,t) for z in P]
 pv=[ev[0][0],ev[2][0]];dv=[ev[1][0],ev[3][0]]
 pd=[ev[0][1]*td,ev[2][1]*td];dd=[ev[1][1]*td,ev[3][1]*td]
 g=V(U[5]);qerr=(sum(map(abs,pv))+I('1e-23'))*g
 derr=(sum(map(abs,dv))+I('1e-23'))*g
 qeD=(sum(map(abs,pd))+I('1.000001')*abs(td)*sum(map(abs,pv)))*g+I('1e-28')
 deD=(sum(map(abs,dd))+I('1.000001')*abs(td)*sum(map(abs,dv)))*g+I('1e-28')
 E=iv.exp(I(3)/((N-1)*sin0))
 for i in (0,1):
  x=(abs(dv[i])+derr+ksup*(abs(pv[i]-dv[i])+qerr+derr))/den
  y=(abs(dd[i])+deD+ksup*(abs(pd[i]-dd[i])+qeD+deD))/den
  # Each normalized coefficient is <= E*x; source of Dp costs at
  # most 3 k |amplitude in the plane basis| per row.
  out.append((2*E*x,2*E*y,6*ksup*E**2*x))
 return out
def long_parts(lg,e,de,par):
 rho,cl,cr=par; ep=6400*0+e
 v=[J(*evaluate(z,ep,de)) for z in lg]
 return [(v[b+1]*(cr*rho**(-2479))-v[b]*(cl*rho**2241))*s
         for b,s in ((0,iv.sqrt(I(192000))),(2,64000/iv.sqrt(I(192000))))]
def inputs(raw):
 arr=[]
 for n in ('original','adelantada'):
  j=raw/n
  z=np.load(j/'tau600.npz')
  q,v=[z[key] for key in ('q','v')]
  face=np.load(j/'cara_r60.npy'); px=np.load(j/'proyeccion_aux.npy')
  assert len(px)==len(face) and np.array_equal(face[-1],q[:,2400:2402].T)
  if n=='adelantada':
   f=np.load(j/'empalme.npz');assert np.array_equal(px[384000],f['pre'][6:12]);px[384000]+=f['salto_q'].T.ravel()
  arr.append((n,face,px,np.vstack((q,v))[:,1:]))
 h=read(raw/'HUELLAS.json')
 for k,v in h['sha256_miembros'].items():assert sha(raw/k)==v,k
 rawm=max(v.shape[1] for _,_,_,v in arr)
 rawr=np.zeros((12,rawm),dtype=L)
 for nn,(_,_,_,v) in enumerate(arr):rawr[6*nn:6*nn+6,:v.shape[1]]=v
 return arr,rawr
def pp(x):return up(abs(x))
def two_complex(x,sg):
 return [x[0]+x[1]*j,x[3]+x[4]*j] if sg=='Phi' else [x[2],x[5]]
def sums_for_cell(k,z,native,Rd,long,pars,C,ctl,modal,tab,stage):
 bas,pb,H,lam,dl,t,td=evaluate_native(native,k)
 cp=J(lam,dl)
 rho,cl,cr=pars[0];rho=-rho
 pp2=endcap(k,native[3],native[5],t,td,stage)
 T0=iv.sqrt(I(64000))*(abs(cr)*rho**(stage-2479)+abs(cl)*rho**(stage+2241))
 for r,(u,v,slope) in enumerate(pp2):
  et=T0/(1-rho)
  bas[r][2]+=J(box(et*u),box(et*(v+slope*rho/(1-rho))))
 e=4*iv.sin(k/2)**2; ed=2*k*iv.sin(k)
 ll=long_parts(long,e,ed,pars[1])
 for i in range(2):bas[i][3]+=ll[i]
 # All observer sums for signed Green entry use the same modal overlaps.
 def obs(a):return [a[l]-a[2]*C[0][l]-a[-1]*C[1][l] for l in (0,1)]
 obs_p,obs_s=[obs(a) for a in bas]
 W=J(Z(I(z['m'][0]),-I(z['m'][1])),Z(I(z['D_m'][0]),-I(z['D_m'][1])))
 filt=J(I(6400))/cp
 F=J(I(1)); A=[[J(I(0)),J(I(0))] for g in range(12)]
 for yy in range(24):
  coeff=-F/cp
  for g in range(12):
   zz=obs([J(V(a)+box(V(eps))) for a,eps in zip(ctl[0][yy][:,g],ctl[1][:,g])])
   for l in (0,1):A[g][l]+=coeff*zz[l]
  F*=filt
 G=[[F*(pb[g]*(obs_s[l]*(I(1)/1600)+W*obs_p[l])+obs(H[g][:3]+H[g][4:])[l]) for l in (0,1)] for g in range(12)]
 Init=[[z for z in obs([J(V(a)+box(V(eps))) for a,eps in zip(ctl[0][0][:,g],ctl[1][:,g])])] for g in range(12)]
 ka,kb=Rd.gains(k);ri=J(I(1))/(1-ka*kb)
 gains=[ri,(ka-Rd.kap)*ri]
 out={}
 for i,name in enumerate(('original','adelantada')):
  out[name]={}
  for f,m in [('Phi',1),('chi',100)]:
   for s in (-1,1):
    hist,angle=hist_jet(tab[i],k,m,s); ni=tab[i][0]
    sn=J(iv.sin(angle.v),iv.cos(angle.v)*angle.d)
    clock=(angle*ni).exp()
    row=6*i
    # Accumulate the full retoma and prefix before applying the common
    # denominator. real/imag here refer only to the spatial sheet.
    u=[];v=[]
    for l in (0,1):
     src=[G[row+g][l]+A[row+g][l] for g in range(6)]
     q,dq=two_complex([t.real() for t in src],f)
     b,db=two_complex([t.imag() for t in src],f)
     ii=Init[row+(0 if f=='Phi' else 2)][l]
     if f=='Phi':ii=ii+Init[row+1][l]*j
     ph=hist[3*l+(0 if f=='Phi' else 2)]
     if f=='Phi':ph=ph+hist[3*l+1]*j
     u.append(ph+clock*(ii/2-sn*j*1000000*q+1000*dq))
     v.append(clock*(-sn*j*1000000*b+1000*db))
    coeffq,coeffv=modal['qv'][name][f]
    gap=J(I(modal['spec']['delta_lambda'])+6400-lam,-dl)
    amp=clock*((-sn*j*1000000*coeffq+1000*coeffv)/gap+coeffq/2)
    el,er=modal['faces']
    left=u[0]-amp*el
    right=u[1]-amp*er
    C0=right-left*kb.real()+v[0]*kb.imag()
    C1=v[1]-v[0]*kb.real()-left*kb.imag()
    vals=[(a.imag()*C0+a.real()*C1)*(s/iv.pi) for a in gains]
    X,d=vals
    out[name][f'{f}_{s:+d}']=dict(caps=[pp(o) for o in (X.v,X.d,d.v,d.d)],signed=[pack(o) for o in (X.v,X.d,d.v,d.d)])
 return out
def main(o):
 assert not sys.flags.optimize and np.finfo(L).nmant>=63
 repo,raw,we=o.repo,o.raw,o.weyl
 sys.path[:0]=[str(repo/'checkpoints/Reserva'/f) for f in ('proyector_espacial_20261207','calibracion_ciega_lector_20261207')]
 import modos
 mp.mp.dps=65
 modes=modos.all_modes()
 mp.mp.dps=95;iv.dps=83
 from banda import faces
 base=repo/'checkpoints/Reserva/proyector_origen_real_20261208'
 spec=read(base/'tercer_modo_fisico_20261210/RESULTADO.json')
 modal=dict(spec=spec,faces=faces(repo,spec),qv={})
 for name,p in spec['pulsos'].items():
  a=list(map(I,p['proyecciones_firmadas_q_v']))
  modal['qv'][name]={'Phi':(Z(a[0],a[1]),Z(a[3],a[4])),'chi':(Z(a[2],0),Z(a[5],0))}
 rd=Reader()
 arr,rhs=inputs(raw)
 dg,a,w,rt,alt,pars=geometry(o.N,modes)
 s=lib(o.output.parent)
 F=filtered(rhs,w,rt,alt,dg,a)
 nh=F[0].shape[1]
 assert s.filter128(rhs.shape[1],rhs,F[0],F[1])==1
 C=[[I(float(x)) for x in b['vec'][159:161]] for b in modes]
 large=jets(base/'terminal_firmado_20261208/larga.py',pars[1][0]);mp.mp.dps=95;iv.dps=83
 vs=np.ascontiguousarray([x['vec'][159:161] for x in modes])
 history=[prefix(s,q,p,vs) for _,q,p,_ in arr]
 doc=read(we)
 assert sha(we)=='04db3eb75ae8497d619253be561528e6dfc958a06a515c45c00d0aad843391b7'
 tab=doc['subintervalos']
 start=mp.mpf('2.5e-5');step=start/512;N=o.N
 div=o.div;assert 512%div==0
 acc=[]
 for k0 in range(o.cells[0],o.cells[1],div):
  k1=k0+div
  ka=start+k0*step;kb=start+k1*step
  la,lb=(6400*mp.cos(z/2)**2 for z in (ka,kb))
  c0=(la+lb)/2;delta=(la-lb)*mp.mpf('.5000001')
  sc=pt([mp.nstr(z,90) for z in (c0,delta)])
  mat=np.zeros((2,4,6),dtype=L); en=np.zeros((4,6),dtype=L);buf=np.zeros((72,6),dtype=L);ee=np.zeros((81,),dtype=L)
  ret=s.compact(N,nh,sc,dg,a,w,F[0],F[1],mat,en,buf,ee)
  assert ret==1,(k0,ret,str(ee[0]))
  # The actual native center/scale are round-tripped with a long-double
  # summation guard in compact(), which also covers their conversion.
  cache=(mpv(sc[0]),mpv(sc[1]),mat,en,buf,ee,ee[9:].reshape(12,6))
  for n in range(k0,k1):
   x=start+n*step;y=x+step
   k=I([x,y])
   probes=[('banda',k,tab[n])]
   if n in (0,511):
    key='.000025' if n==0 else '.00005'
    rr=doc['controles'][key]
    probes.append((key,I(key),rr))
   for kind,kk,zz in probes:
    row=sums_for_cell(kk,zz,cache,rd,large,pars,C,F[2:],modal,history,N)
    if kind=='banda':acc.append(dict(celda=n,ks=[mp.nstr(x,28),mp.nstr(y,28)],pulsos=row))
    else:acc.append(dict(extremo=kind,pulsos=row))
  print(k0,k1,'eta',str(ee[0]),file=sys.stderr,flush=True)
 o.output.write_text(json.dumps(acc,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('repo',type=Path);p.add_argument('raw',type=Path);p.add_argument('weyl',type=Path);p.add_argument('output',type=Path)
 p.add_argument('--N',type=int,default=1250000);p.add_argument('--div',type=int,default=16)
 p.add_argument('--cells',type=int,nargs=2,default=[0,512])
 main(p.parse_args())
