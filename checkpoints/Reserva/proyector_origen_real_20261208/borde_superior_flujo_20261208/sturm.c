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
/* Negative inertia of the Schur complement lambda-A on the half-line.
   g interval must enclose the exterior alternating q Robin ratio.
   Input: positive spatial gap lambda-6400, all exact FV coefficients. */
int sturm(int n,const char *shiftL,const char *shiftU,const char *glo,const char *ghi){
 I sh=get(shiftL,shiftU), g=get(glo,ghi);
 I prev=exact(0), v=exact(0);
 int negcount=0;
 for(int i=0;i<n;i++){
  Q j=(Q)i;
  I c=mkc(i+1), ws=mkw(i);
  I pot=prod(sub(sh,divi(exact(3200),exact(3*j*j+3*j+1))),ws);
  I dcur=add(pot,prod(v,prev));
  I p=add(dcur,(i==n-1)?prod(c,sub(exact(1),g)):c);
  if(zero(p))return -(i+1);
  if(p.u<0)negcount++;
  v=divi(c,p);
  prev=dcur;
 }
 return negcount;
}
