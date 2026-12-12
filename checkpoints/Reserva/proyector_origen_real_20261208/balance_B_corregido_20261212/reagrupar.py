"""Cambio de base y correspondencia corregida de los cuatro residuos."""
from acotar import *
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
 
 # t cancels the short-arm observer exactly. Form the two face polynomials
 # together, before interval Horner. The raw remainders add with moduli.
 t0=-I(1)/C[0][0]
 assert hi(t0)<1 and lo(t0)>0 and lo(C[0][1])==hi(C[0][1])==1
 def lin(a):
  L0=obs(a)[0]
  return [L0,a[1]+a[0]*t0-a[-1]*(C[1][1]+t0*C[1][0])]
 def pc(polys,err):
  # direct interval polynomial operations with the two frozen face rows
  x=y=I(0)
  for l,r in zip(polys[0,::-1],polys[1,::-1]):
   y=y*t+x;x=x*t+V(r)+t0*V(l)
  e=(V(err[1])+t0*V(err[0]))*I('1.000002')+I('1e-55')
  return J(x+box(e),(y+box(e*I('1.000002')))*td)
 def linear(a,pp,ee):
  return [obs(a)[0],pc(pp,ee)-a[-1]*(C[1][1]+t0*C[1][0])]
 obs_p,obs_s=[linear(a,native[2][ii],native[5][1:3]) for ii,a in enumerate(bas)]
 HH=[linear(H[g][:3]+H[g][4:],native[4][12:].reshape(12,5,6)[g],native[6][g,1:3]) for g in range(12)]
 W=J(Z(I(z['m'][0]),-I(z['m'][1])),Z(I(z['D_m'][0]),-I(z['D_m'][1])))
 filt=J(I(6400))/cp
 F=J(I(1)); A=[[J(I(0)),J(I(0))] for g in range(12)]
 for yy in range(24):
  coeff=-F/cp
  for g in range(12):
   zz=lin([J(V(a)+box(V(eps))) for a,eps in zip(ctl[0][yy][:,g],ctl[1][yy][:,g])])
   for l in (0,1):A[g][l]+=coeff*zz[l]
  F*=filt
 G=[[F*(pb[g]*(obs_s[l]*(I(1)/1600)+W*obs_p[l])+HH[g][l]) for l in (0,1)] for g in range(12)]
 Init=[[z for z in lin([J(V(a)+box(V(eps))) for a,eps in zip(ctl[0][0][:,g],ctl[1][0][:,g])])] for g in range(12)]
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
    u=[];v=[];phL=None
    for l in (0,1):
     src=[G[row+g][l]+A[row+g][l] for g in range(6)]
     q,dq=two_complex([t.real() for t in src],f)
     b,db=two_complex([t.imag() for t in src],f)
     ii=Init[row+(0 if f=='Phi' else 2)][l]
     if f=='Phi':ii=ii+Init[row+1][l]*j
     ph=hist[3*l+(0 if f=='Phi' else 2)]
     if f=='Phi':ph=ph+hist[3*l+1]*j
     if l==0:phL=ph
     else:ph=ph+phL*t0
     u.append(ph+clock*(ii/2-sn*j*1000000*q+1000*dq))
     v.append(clock*(-sn*j*1000000*b+1000*db))
    coeffq,coeffv=modal['qv'][name][f]
    gap=J(I(modal['spec']['delta_lambda'])+6400-lam,-dl)
    amp=clock*((-sn*j*1000000*coeffq+1000*coeffv)/gap+coeffq/2)
    el,er=modal['faces']
    left=u[0]-amp*el
    right=u[1]-amp*(er+t0*el)
    C0=right-left*(kb.real()+t0)+v[0]*kb.imag()
    C1=v[1]-v[0]*(kb.real()+t0)-left*kb.imag()
    vals=[(a.imag()*C0+a.real()*C1)*(s/iv.pi) for a in gains]
    X,d=vals
    out[name][f'{f}_{s:+d}']=dict(caps=[pp(o) for o in (X.v,X.d,d.v,d.d)],signed=[pack(o) for o in (X.v,X.d,d.v,d.d)])
 return out

def filtered(raw,w,rt,alt,diag,a):
 groups,n0=raw.shape;G=n0+24; assert G<len(rt)-1
 cur=np.zeros((groups,G),dtype=L);cur[:,:n0]=raw*rt[:n0]*alt[:n0]
 obs=w[:2,:G].copy()
 norm=lambda z:np.sqrt(np.sum(z*z,axis=1,dtype=L))
 def dot(z):
  return w[[0,1,2,4],:G]@z.T
 pols=[dot(cur)]
 ww=np.abs(w[[0,1,2,4],:G])
 ww[3,:]+=L('2e-12')
 bnd=np.sqrt(np.sum(ww**2,axis=1,dtype=L))[:,None]
 def pad():
  return (bnd*err+L('4e-11')*(ww@np.abs(cur).T))*L('1.01')+L('1e-48')
 nrm=norm(cur);err=64*np.finfo(L).eps*nrm
 per=[pad()]
 for g in range(24):
  # Corrected FV scaled by 6400; support grows by one each iteration.
  err=L('1.1')*(err+128*np.finfo(L).eps*norm(cur))
  nxt=cur*(diag[:G]/6400)
  nxt[:,1:]+=cur[:,:-1]*(a[1:G]/6400)
  nxt[:,:-1]+=cur[:,1:]*(a[1:G]/6400)
  cur=nxt
  pols.append(dot(cur));per.append(pad())
 bnd=np.sqrt(np.sum(w[[0,1,2,4],:G]**2,axis=1,dtype=L))[:,None]

 return cur,err*np.sqrt(L(G)),pols,per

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
 bas=[[ev(z,U[1+r]) for r,z in enumerate(A[s])] for s in (0,1)]
 pb=[ev(z,e[0]) for z,e in zip(P[:12],B)]
 H=[[ev(z,e[i+1]) for i,z in enumerate(p)] for p,e in zip(P[12:].reshape(12,5,6),B)]
 return bas,pb,H,lam,dl,t,td

def instalar(ac):
    ac.evaluate_native=evaluate_native
    ac.filtered=filtered
    ac.sums_for_cell=sums_for_cell
