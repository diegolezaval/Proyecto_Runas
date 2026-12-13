/* Dos mallas intercaladas para la parte de valor principal. */
#include <quadmath.h>
#include <assert.h>
#include <math.h>
#include <stdlib.h>
typedef __float128 Q;
static void store(double **out,Q val){ *(*out)++=(double)val; }
void grid(int n,int m,int N,int order,const char* data,double *out){
 Q a=strtoflt128(data,NULL),b=strtoflt128(data+64,NULL),H=(b-a)/2;
 for(int j=0;j<=2*n;j++){
   Q p=(a+b)/2+H*cosq(acosq(-1.Q)*j/(2*n));
   Q q=sinq(p/2),phi=2*asinq(.0005Q*sqrtq(m*m+6400*q*q));
   Q w=1000*sinq(phi),d=1.6Q*sinq(p)/w,u=tanq(phi/2);
   Q t=(p-.01Q)/.04Q;
   assert(t>=-1e-26Q&&t<=1+1e-26Q);
   t=fmaxq(0,fminq(t,1));
   Q v=1-powq(t,order)-powq(1-t,order);
   Q deriv=2*v*order*(powq(1-t,order-1)-powq(t,order-1))/.04Q;
   store(&out,u);store(&out,u-(Q)(double)u);
   store(&out,cosq(N*phi));store(&out,-sinq(N*phi));
   store(&out,w);store(&out,cosq(phi));
   store(&out,d*H);store(&out,v*v);store(&out,deriv/d);
 }
}
void cauchy(int n,int m,const double *x,const double *y,double *out){
 for(int i=0;i<n;i++){
   const double a=x[2*i],b=x[2*i+1];
   for(int j=0;j<m;j++){
     double v=y[2*j],w=y[2*j+1];
     double den=(a-v)+(b-w);
     assert(fabs(den)>2.e-15);
     out[(size_t)i*m+j]=.5*(1+a*v)/den;
   }
 }
}
