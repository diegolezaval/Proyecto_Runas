"""Budget for the whole upper terminal, plus a narrow smooth overlap."""
import sys,json
from pathlib import Path
from larga import I,lo,hi,mag,B,show
import mpmath as mp
from mpmath import iv
import numpy as np
L=np.longdouble
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
import semieje as legacy
from modos import all_modes
from calcular import load_payload
from datos import prepare
from geometria import realdata
mp.mp.dps=95;iv.dps=86
Z=iv.mpc
R=I('1e-6')
K0=I('6e-15'); K1=I('6.2e-15')
C=4*iv.pi*3600*40
dt=I('.001')
def to(v):return I(str(v))
def disk(v):
 t=hi(abs(v));return Z(B(t),B(t))
def phase(t):return Z(iv.cos(t),iv.sin(t))
def ccon(z):return Z(z.real,-z.imag)
def cas(z):return iv.fabs(z) if hasattr(iv,'fabs') else abs(z)
def row_max(xs):return I(max(hi(abs(x)) for x in xs))
def cf(a):return mp.nstr(hi(a)*(1+mp.mpf('1e-8')),12)
def scalar(a):return I(abs(a))+I('1e-80')
def flux_info(hd):
 # Fractions at the angular edge; actual inside/outside heads are conjugate
 # as functions of k, not absolute upper envelopes of individual fields.
 k,kr,*_=legacy.collar(Z(-1,0))
 kap=k.real
 # Derivative bounds of K_i w.r.t rho on |rho+1|<=1e-6 derived by
 # Cauchy from the cleared-pivot disk of radius 0.0001 in 58e76402.
 dk=I('1.2')
 D0=abs(1-k*kr)
 inv=1/(D0-(abs(k)+abs(kr))*dk*R-(dk*R)**2)
 # both rows: R=(U_R-K2 U_L)/D; d=(K1-kappa)R.
 T=(1+abs(kr)+R*dk)*inv
 DT=dk*inv+T*(abs(k)+abs(kr)+2*R*dk)*dk*inv
 # Distinguish average and jump for the common analytic term.
 return kap,T,DT,dk,inv
def S_and_H(A,obs,D,err,geo):
 # All products in symmetric, alternating FV coordinates.
 y=geo['q_ref'][:,:A.shape[1]]
 er=geo['error_y'][:,:A.shape[1]]
 dr=geo['error_Dy'][:,:A.shape[1]]
 p,s=y*D
 ep,es=er*D
 dp,ds=dr*D
 # Signed threshold scalar and the compact analytic correction j < support.
 out=[]
 for b,ee in zip(A,err):
  true_abs=np.abs(b)
  werr=L('1e-10') # conservative relative pad for weighted norm accumulation
  def pairs(v,e,d):
   x=v*b
   lim=np.sum(np.abs(x),dtype=L)
   pad=(lim*L('1e-12')+L('1e-32'))
   er0=np.sum(e*true_abs,dtype=L)+ee*np.sqrt(np.sum((np.abs(v)+e)**2,dtype=L))+pad
   dr0=np.sum(d*true_abs,dtype=L)+ee*np.sqrt(np.sum(d*d,dtype=L))+pad
   return np.sum(x,dtype=L),er0,dr0
  sp= pairs(p,ep,dp)
  # Local entire remainder G(p,s): only terms i>j, no Jost component.
  def suf(a):
   return np.cumsum(a[::-1],dtype=L)[::-1]-a
  fP=suf(p*b);fS=suf(s*b)
  eP=suf(ep*true_abs)+ee*np.sqrt(np.maximum(L(0),suf((np.abs(p)+ep)**2)))+L('1e-26')
  eS=suf(es*true_abs)+ee*np.sqrt(np.maximum(L(0),suf((np.abs(s)+es)**2)))+L('1e-26')
  dP=suf(dp*true_abs)+ee*np.sqrt(np.maximum(L(0),suf(dp*dp)))+L('1e-26')
  dS=suf(ds*true_abs)+ee*np.sqrt(np.maximum(L(0),suf(ds*ds)))+L('1e-26')
  c=p*fS-s*fP
  ce=ep*(np.abs(fS)+eS)+np.abs(p)*eS+es*(np.abs(fP)+eP)+np.abs(s)*eP+L('1e-24')
  cd=dp*(np.abs(fS)+eS)+(np.abs(p)+ep)*dS+ds*(np.abs(fP)+eP)+(np.abs(s)+es)*dP+L('1e-24')
  row=obs@c; rowE=np.abs(obs)@ce; rowD=np.abs(obs)@cd
  SS=to(sp[0])+B(float(sp[1])*1.00001)
  SSD=B(float(sp[2])*1.00001)
  ZZ=[to(y)+B(float(e)*1.00001+5e-25) for y,e in zip(row,rowE)]
  ZD=[B(float(v)*1.00001+5e-25) for v in rowD]
  out.append((SS,SSD,ZZ,ZD))
 return out
def per_norm(A,AD,b,s):
 # A controls either amplitude or amplitude / x^b. AD the same for x A'.
 # With native jump convention the Fourier integral is unnormalized.
 # Use the fractional Parseval-Gagliardo comparison with a conservative
 # constant 100, normalized to our convention (see detailed proof).
 p=2*b-2*s+1
 FN=iv.sqrt(2*iv.pi*K1**(2*b+1)/(2*b+1))*A
 Q0=K1**p/p
 # cubic cutoff: |d eta / dx|^2 integrates to 6/(5 width).
 temp=iv.sqrt(I(6)/5 *K1**(2*b+2-2*s)/(K1-K0))
 Hs=10*iv.sqrt(A*A*Q0+(AD*iv.sqrt(Q0)+A*temp)**2)
 # The two frequency signs are counted separately in the caller.
 return FN,Hs
def word(Q):
 pts=[]
 for a,k in Q:pts.append([cf(a),cf(k)])
 return pts
def budget(Xs,Vs,Ds,DVs,Ls):
 # Add the two temporal signs separately for the corresponding field.
 # For arbitrary finite end preserve the primitive via |n B_n| bounds.
 global C,dt
 def agg(E,s,b):
  ans=[per_norm(a,d,b,s) for a,d in E]
  return tuple(map(sum,zip(*ans)))
 ax,sx=agg(Xs,I('.25'),I(0)); av,sv=agg(Vs,I('.25'),I(0))
 ad,sd=agg(Ds,I('.75'),I('.5')); at,st=agg(DVs,I('.75'),I('.5'))
 w0=I(448)
 ob=C*(w0*dt*(ax*at+av*ad)+dt*dt*(sx*st+sv*sd))
 # |∫ exp(inx) A(x) dx| ≤ min(A0 x1,[3 A0 + AD log(n x1)]/n).
 # This follows by one integration by parts above x=1/n and keeping its edge.
 def prim(e):
  L2=sum(per_norm(a,d,I(0),I('.25'))[0] for a,d in e)
  Q=sum(a*K1 for a,d in e)
  W=sum(iv.sqrt(K1)*(3*a+I('.74')*d) for a,d in e)
  # |n+1| vs |n| costs the unweighted bound, even through n=0.
  return L2,Q,W
 x,q,w=prim(Xs);xl,ql,wl=prim(Ls)
 bmax=C/2*(q*q+ql*ql)
 weighted=C/2*(w*w+wl*wl+q*q+ql*ql)
 l1=C/2*(x*x+xl*xl)
 primM=4*(w0*bmax+dt*weighted)+dt*l1
 return ob,primM,ob+primM
def main():
 pair,man=load_payload(Path(sys.argv[3]))
 b=all_modes();mp.mp.dps=95;iv.dps=86
 raw=prepare(pair,b)
 g=realdata(b,1000000)
 reader=flux_info(g)
 kap,T,DT,Kd,inv=reader
 # Analytic terminal Weyl guard, derived using relative propagation
 # in the corrected regular/irregular basis, not point samples.
 Weyl=I('.04');Dweyl=I('12')
 # Signed differences T+ - T- are controlled by 2k times a disk
 # derivative. For D difference, add the same controlled slope.
 lib=legacy.setup()
 vec=legacy.sizes(b)[0]
 out={}
 for name,bp in pair.items():
  poly,ep,comp,nm,A,ee,obs,w,alt=raw[name]
  source=S_and_H(A,obs,w,ee,g)
  N=len(bp[0])-1
  hist=bp[0][:-1].astype(L)
  pp=bp[1][:-1].astype(L)
  yy=np.arange(N,dtype=L)
  # finite causal prefix, including the original common clock and splice.
  Habs=np.abs(hist)+np.abs(pp[:,:3])[:,None,:]*np.abs(vec[0,159:161])[None,:,None]+np.abs(pp[:,3:])[:,None,:]*np.abs(vec[1,159:161])[None,:,None]
  L1d=np.einsum('n,nlc->lc',yy,Habs)
  L2d=np.einsum('n,nlc->lc',yy*yy,Habs)
  rows={}
  for m,f,inds in ((1,'Phi',(0,1)),(100,'chi',(2,))):
   # both signs, preserve their actual P, S and H phases.
   XX=[];VV=[];dd=[];dv=[];XL=[]
   rr={}
   for sig in (-1,1):
    th=sig*legacy.end_angle(I(0),m)
    assert lo(legacy.end_angle(I(0),m)-legacy.end_angle(I('1e-6'),m))>hi(K1)
    P,Pd=legacy.prefix(lib,bp,th,vec)
    dh=-sig*I([0,'6.2e-15'])
    vn=-Z(0,1)*iv.sin(th+dh)*1000000
    dvnmag=I('2.1e-8')
    ex=phase((th+dh)*N)
    exD=I('2.1e-14')*N
    rr0=1/(1-I([0,'1.6e-9'])/6400)
    powers=[rr0**(i+1)/6400 for i in range(25)]
    polD=I('3.2e-9')/6399
    V=[];VD=[];W=[];WD=[]
    def combine(arr):return sum(Z(0,1)**p0*v for p0,v in enumerate(arr))
    def normsum(nv):return sum(nv)
    for j in (0,1):
     uv=[];uvD=[];src=[];srcD=[]
     for off in (0,3):
      U=[];UD=[];Q=[];QD=[];G=[];GD=[]
      for pos in inds:
       i=off+pos
       pol=[to(a[j,i])+B(float(ep[j,i])*1.00001+2e-30) for a in poly]
       Qa=-sum(p*x for p,x in zip(powers[:24],pol))
       QaD=B(hi(polD*sum((l+1)*p*abs(x) for l,(p,x) in enumerate(zip(powers[:24],pol)))))
       S,SD,local,localD=source[i]
       ap,apD=g['caras'][2*j];as0,asD=g['caras'][2*j+1]
       Wg=rr0**24*S*ap
       WgD=rr0**24*(SD*ap+S*apD+B(hi(24*polD*abs(S*ap))))
       Ga=rr0**24*(S*as0+local[j])
       GaD=rr0**24*(SD*as0+S*asD+localD[j]+B(hi(24*polD*abs(S*as0+local[j]))))
       U.append(Qa+Ga);UD.append(QaD+GaD);Q.append(Wg);QD.append(WgD);G.append(pol[0])
      uv.append(combine(U));uvD.append(combine(UD));src.append(combine(Q));srcD.append(combine(QD))
      if off==0:ret0=combine(G)
     PP=combine([P[j][p]+dh*Pd[j][p]+disk(K1*K1*to(L2d[j,p])/2) for p in inds])
     PD=I('2.1e-14')*sum(abs(Pd[j][p])+K1*to(L2d[j,p]) for p in inds)
     va=ret0/2+vn*uv[0]+1000*uv[1];vD=abs(vn)*abs(uvD[0])+dvnmag*abs(uv[0])+1000*abs(uvD[1])
     wa=vn*src[0]+1000*src[1];wD=abs(vn)*abs(srcD[0])+dvnmag*abs(src[0])+1000*abs(srcD[1])
     V.append(PP+ex*va)
     VD.append(PD+exD*abs(va)+vD)
     W.append(ex*wa); WD.append(exD*abs(wa)+wD)
    vn0=row_max(V);vnd=row_max(VD);w0=row_max(W);wnd=row_max(WD)
    Sp=combine([source[p][0] for p in inds]); Sv=combine([source[3+p][0] for p in inds])
    Spd=combine([source[p][1] for p in inds]); Svd=combine([source[3+p][1] for p in inds])
    H=rr0**24*(vn*Sp+1000*Sv)
    HD=rr0**24*(abs(vn)*abs(Spd)+1000*abs(Svd)+dvnmag*abs(Sp)+24*polD*abs(vn*Sp+1000*Sv))
    HW=abs(H);HWD=HD+exD*abs(H)
    # Critical: shared source scalar and shared projector are paired in the
    # actual numerator BEFORE estimating either face separately.
    N0,N0d=g['numeradores_collar_borde'][0]
    np0=abs(N0)+R*Kd*abs(g['caras'][0][0])
    npD=abs(N0d)+R*Kd*(abs(g['caras'][0][0])+abs(g['caras'][0][1]))
    # Inverse derivative via explicit denominator, safely padded.
    invD=R*I(3)*inv**2
    Z0=Weyl*HW*np0*inv
    ZD=(Dweyl*HW+Weyl*HWD)*np0*inv+Weyl*HW*(npD*inv+np0*invD)
    DX0=2*R*DT*vn0/(2*iv.pi)
    DX1=2*Z0/(2*iv.pi)
    AX=DX0+DX1
    ADX=(2*R*DT*(vn0+vnd)+2*ZD)/(2*iv.pi)
    # d in each sheet is (K1-kappa) R; apply the cancellation to both
    # the common history and the jointly contracted Weyl term.
    Ad=2*13*Kd*(T*vn0+Z0)/(2*iv.pi)
    AdD=2*13*Kd*(T*(vn0+vnd)+R*DT*vn0+Z0+ZD)/(2*iv.pi)
    # x d/dx <= .501 * k d/dk on the whole terminal.
    XX.append((AX,I('.501')*ADX));dd.append((Ad,I('.501')*AdD))
    vel=I(81 if m==1 else 129)
    vvD=I('1e-9')
    VV.append((vel*AX,vel*I('.501')*ADX+vvD*AX))
    dv.append((vel*Ad,vel*I('.501')*AdD+vvD*Ad))
    XL.append((abs(kap)*AX+iv.sqrt(K1)*Ad,abs(kap)*I('.501')*ADX+iv.sqrt(K1)*I('.501')*AdD))
    rr[str(sig)]={"V_comun_LR":[[show(x.real),show(x.imag)] for x in V],
                "coef_Weyl_LR":[[show(x.real),show(x.imag)] for x in W],
                "V_sup":cf(vn0),"DV_sup":cf(vnd),"W_sup":cf(w0),"DW_sup":cf(wnd),
                "X_amplitud_sup":cf(AX),"X_D_sup":cf(ADX),"d_sobre_raiz_x":cf(Ad),"D_d_sobre_raiz_x":cf(AdD),
                "X_historia_y_analitico":cf(DX0),"X_salto_de_Weyl":cf(DX1),"fuente_sobre_regular_S":cf(HW),"derivada_fuente_sobre_regular_DS":cf(HWD), "D_X_Weyl":cf(2*ZD/(2*iv.pi)), "N_regular_y_D":[cf(np0),cf(npD)]}
   bb=budget(XX,VV,dd,dv,XL); rr["momento_oblicuo_primitiva_total"]=[cf(x) for x in bb];rows[f]=rr
  val=I(rows['Phi']['momento_oblicuo_primitiva_total'][2])+I(rows['chi']['momento_oblicuo_primitiva_total'][2])/2
  rows["momento_total_por_pulso"]=cf(val)
  out[name]=rows
 both=sum(I(x['momento_total_por_pulso']) for x in out.values())
 fields={"x_igual_a_uno_hasta":cf(K0),"x_soporte_hasta":cf(K1),
     "T_R_y_derivada_rho":[cf(T),cf(DT)],"Weyl_y_k_derivada":[cf(Weyl),cf(Dweyl)],
     "solapamientos_fisicos_proyectados":[[show(a),show(b)] for a,b in g['caras']], "numeradores_proyectados":[[show(a),show(b)] for a,b in g['numeradores_collar_borde']],
     "pulsos":out,"momento_compartido":cf(both),"fraccion_presupuesto":cf(both/I('6.74e-6')),
     "nuevas_evoluciones_M2":0}
 Path(sys.argv[4]).write_text(json.dumps(fields,sort_keys=True,indent=2)+"\n")
if __name__=='__main__':main()
