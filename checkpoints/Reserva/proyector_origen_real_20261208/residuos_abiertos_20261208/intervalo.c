/* Serial interval FV solver. __float128 operations with IEEE rounding.
   Coefficients generated at exact geometric h=1/40; archive samples binary64. */
#include <quadmath.h>
#include <stdlib.h>
#include <math.h>
#include <stdio.h>
typedef __float128 Q;
typedef struct {Q l,u;} I;
static Q dn(Q x){return nextafterq(x,-HUGE_VALQ);}
static Q up(Q x){return nextafterq(x,HUGE_VALQ);}
static I exact(Q x){return (I){x,x};}
static I ball(Q x){return (I){dn(x),up(x)};}
static I add(I a,I b){return (I){dn(a.l+b.l),up(a.u+b.u)};}
static I sub(I a,I b){return (I){dn(a.l-b.u),up(a.u-b.l)};}
static I neg(I a){return (I){-a.u,-a.l};}
static Q min(Q a,Q b){return a<b?a:b;}
static Q max(Q a,Q b){return a>b?a:b;}
static I prod(I a,I b){
 if((a.l==0 && a.u==0)||(b.l==0 && b.u==0))return exact(0);
 Q x=a.l*b.l,y=a.u*b.u,z=a.l*b.u,t=a.u*b.l;
 return (I){dn(min(min(x,y),min(z,t))),up(max(max(x,y),max(z,t)))};
}
static int zero(I b){return b.l<=0 && b.u>=0;}
static I divi(I a,I b){return prod(a,(I){dn(1/b.u),up(1/b.l)});}
static I get(const char *l,const char *u){return (I){dn(strtoflt128(l,0)),up(strtoflt128(u,0))};}
static double outlo(Q x){return nextafter((double)x,-1.0/0.0);}
static double outhi(Q x){return nextafter((double)x,1.0/0.0);}
static Q ab(I x){return max(fabsq(x.l),fabsq(x.u));}
static I mkc(int i){return i?divi(exact((Q)i*(Q)i),exact(40)):exact(0);}
static I mkw(int i){Q j=(Q)i;return divi(exact(3*j*j+3*j+1),exact(192000));}
static I parse(const char *l){return ball(strtoflt128(l,0));}
static void write_i(double *o,I a){o[0]=outlo(a.l);o[1]=outhi(a.u);}
#include <math.h>
/* Output per component: functional lo/hi; endpoint absolute norm.
   The projection coefficient folds the two exact archive-weight arrays into L. */
int resolvente(int n,int nr,int sign,int size,int probes,const double *rhs,const double *waux,
 const char *shiftL,const char *shiftU,const char *mulL,const char *mulU,char const *robin,
 const char *alpha0L,const char *alpha0U,const char *alpha1L,const char *alpha1U,double *out,
 double *minp){
 I sh=get(shiftL,shiftU), k=get(mulL,mulU), g=parse(robin);
 I al[2]={get(alpha0L,alpha0U),get(alpha1L,alpha1U)};
 I *fwd=calloc(n,sizeof(I)), *rec=calloc(n,sizeof(I)), *scale=calloc(n,sizeof(I)),*ws=calloc(n,sizeof(I));
 if(!fwd||!rec||!scale||!ws)return -1;
 I ce=exact(0), dp=exact(0);
 *minp=1.e300;
 int det=1;
 for(int i=0;i<n;i++){
  I c=mkc(i+1);ws[i]=mkw(i);
  I shift=sh;
  if(sign<0){Q j=(Q)i;shift=sub(sh,divi(exact(3200),exact(3*j*j+3*j+1)));}
  I pot=prod(shift,ws[i]);
  I dcur=add(pot,prod(i?scale[i-1]:exact(0),dp));
  I p=add(dcur,(i==n-1)?prod(c,sub(exact(1),g)):c);
  if(zero(p)){free(fwd);free(rec);free(scale);free(ws);return -(i+2);}
  double pp=(double)min(fabsq(p.l),fabsq(p.u));if(pp<*minp)*minp=pp;
  if(p.u<0)det=-det;
  rec[i]=divi(exact(1),p);
  scale[i]=prod(c,rec[i]);
  dp=dcur;
  ce=c;
 }
 for(int j=0;j<nr;j++){
  I last=exact(0);
  for(int i=0;i<n;i++){
   I s=exact(i<size?(Q)rhs[(size_t)j*size+i]:0);
   if(sign<0 && i%2==0)s=neg(s); /* A-lambda = -(lambda-A), with alternating sign */
   last=add(prod(ws[i],s),prod(i?scale[i-1]:exact(0),last));
   fwd[i]=last;
  }
  I z=exact(0),a0=exact(0),a1=exact(0),lf=exact(0);
  for(int i=n-1;i>=0;i--){
   z=add(prod(fwd[i],rec[i]),prod(i<n-1?scale[i]:exact(0),z));
   I qi=((sign<0 && (i%2))?neg(z):z);
   if(i==n-1)write_i(out+4*j+2,qi);
   if(i==probes)lf=qi;
   if(i==probes-1)lf=sub(lf,prod(k,qi));
   a0=add(a0,prod(exact(waux[i]),qi)); a1=add(a1,prod(exact(waux[n+i]),qi));
  }
  I sol=sub(sub(lf,prod(al[0],a0)),prod(al[1],a1));
  write_i(out+4*j,sol);
 }
 free(fwd);free(rec);free(scale);free(ws);return det==1?1:2;
}

/* Prefix, projected exactly as archived; complex arithmetic with an explicit
   l2 error bound for rotation computed below. Re and Im produced for Phi, Chi. */
int historia(int n,int field,const double *q,const double *p,
 const char *klo,const char *khi,const char *a0lo,const char *a0hi,const char *a1lo,const char *a1hi,
 const char *coslo,const char *coshi,const char *sinlo,const char *sinhi,
 double *out){
 I k=get(klo,khi), al[2]={get(a0lo,a0hi),get(a1lo,a1hi)};
 I cr=get(coslo,coshi), ci=get(sinlo,sinhi);
 Q c=(cr.l+cr.u)/2,s=(ci.l+ci.u)/2;
 Q wr=1,wi=0, le=0;
 Q rot=up(up(max(c-cr.l,cr.u-c))+up(max(s-ci.l,ci.u-s)));
 // At each rotation |roundoff|_1 <= 16 eps * (|Re|+|Im|) for binary128.
 Q eps=0x1p-112Q;
 I sum[2]={exact(0),exact(0)};
 for(int i=0;i<n;i++){
  I yr=exact(0),yi=exact(0);
  for(int j=0;j<(field==0?2:1);j++){
   int g=field==0?j:2;
   I rr=sub(exact(q[6*i+3+g]),prod(k,exact(q[6*i+g])));
   rr=sub(sub(rr,prod(al[0],exact(p[6*i+g]))),prod(al[1],exact(p[6*i+3+g])));
   if(!j)yr=rr;else yi=rr;
  }
  I re={dn(wr-le),up(wr+le)}, im={dn(wi-le),up(wi+le)};
  sum[0]=add(sum[0],sub(prod(yr,re),prod(yi,im)));sum[1]=add(sum[1],add(prod(yi,re),prod(yr,im)));
  Q a=wr*c-wi*s,b=wr*s+wi*c;
  le=up(le+up(up(rot+16*eps)*up(up(fabsq(wr)+fabsq(wi))+eps)));
  wr=a;wi=b;
 }
 write_i(out,sum[0]);write_i(out+2,sum[1]); write_i(out+4,(I){dn(wr-le),up(wr+le)});write_i(out+6,(I){dn(wi-le),up(wi+le)});
 return 0;
}
