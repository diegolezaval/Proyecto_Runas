/* Dos resoluciones adjuntas y comprobación por sustitución.
   La condición de Weyl y las colas de los observadores se traen con sus radios. */
#include <quadmath.h>
#include <complex.h>
#include <stdint.h>
#include <stdlib.h>
#include <math.h>
#include <assert.h>
#include <stdio.h>
typedef __float128 Q;
typedef __complex128 Z;
typedef __int128 F;
typedef unsigned __int128 U;
enum {CAP=82000, S=110};
static Q sub[CAP+2],mu[CAP+2],diag[CAP+2],obs[CAP+1][2],rhs[CAP+1][12];
static Z a[CAP+1],y[CAP+1][2];
static F *ys[2];
static int len[2],last;
static Q ipow(Q v,int n){Q ans=1;while(n-->0)ans*=v;return ans;}
static inline Q mag(Z v){return fabsq(__real__ v)+fabsq(__imag__ v);}
static inline Z make(Q r,Q i){Z x;__real__ x=r;__imag__ x=i;return x;}
static void put(char **to, Q x){assert(finiteq(x));int n=quadmath_snprintf(*to,64,"%.38Qe",x);assert(n>0&&n<64);*to+=64;}
static void emit(char **to,Z x){put(to,__real__ x);put(to,__imag__ x);}
void init(int J,const double *m,const double *v,const double *weights) {
 assert(63000<=J&&J<=CAP);last=J;
 for(int j=0;j<=J+1;j++){
  Q x=j+.5Q;
  sub[j]=j?1+.25Q/((Q)j*j-.25Q):0;
  mu[j]=1+1/(12*x*x);diag[j]=2+.5Q/(x*x);
  if(j<=J)for(int i=0;i<2;i++)obs[j][i]=(j==2399+i)?1/x:0;
 }
 for(int l=0;l<2;l++){
  const double *g=m+4*l,*u=v+240*l,*w=weights+240*l;
  Q r=g[0],norm=g[1],cl=(Q)g[2]*u[0]/(2240.5Q*norm),cr=(Q)g[3]*u[239]/(2479.5Q*norm);
  Q cf[2480];Q pw=1;
  for(int j=2239;j>=0;j--){pw*=r;cf[j]=cl*pw;}
  for(int j=2240;j<2480;j++)cf[j]=(Q)u[j-2240]*w[j-2240]/(norm*(j+.5Q));
  pw=ipow(r,2241);
  for(int j=0;j<2480;j++){
    cf[j]-=cl*pw;pw*=r;
    for(int i=0;i<2;i++)obs[j][i]-=(Q)u[159+i]*cf[j];
  }
  Q d=cr*r-cl*ipow(r,4721);
  for(int j=2480;j<=J;j++){
    for(int i=0;i<2;i++)obs[j][i]-=(Q)u[159+i]*d;
    d*=r;
  }
 }
}
void prep(int t,int n,int nf,const double *q,const double *v,const double *y0,
    const double *proj,const double *tip,char *buf) {
 assert(n<=63000&&(t==0||t==1)&&nf==(t?984000:600000));
 for(int j=0;j<=last;j++)for(int i=0;i<6;i++){
  Q u=j<n?(i<3?q[i*n+j]:v[(i-3)*n+j]):0;
  rhs[j][6*t+i]=u*mu[j]*(j+.5Q)/1600;
 }
 free(ys[t]);ys[t]=malloc((size_t)6*nf*sizeof(F));assert(ys[t]);len[t]=nf;
 Q sum=0;
 for(int j=0;j<=nf;j++)for(int i=0;i<2;i++)for(int k=0;k<3;k++){
   int b=6*j+3*i+k;
   Q v0=(Q)y0[b]-(Q)tip[i]*proj[6*j+k]-(Q)tip[2+i]*proj[6*j+3+k];
   sum+=fabsq(v0);
   if(j==nf)put(&buf,v0);
   else ys[t][b]=(F)scalbnq(v0,S);
 }
 put(&buf,sum);assert(sum<20);
}
/* Entero con signo escalado por 2^110, factor positivo escalado por 2^126.
   Redondeo del producto por truncamiento hacia cero. */
static inline F prod(F f,U coef) {
 U x=f<0?(U)(-f):(U)f;
 uint64_t xl=x,xh=x>>64,yl=coef,yh=coef>>64;
 U low=(U)xl*yl;
 U mid=(U)xl*yh+(U)xh*yl+(low>>64);
 U v=((U)xh*yh<<2)+(mid>>62);
 return f<0?-(F)v:(F)v;
}
void history(int m,uint64_t lo,uint64_t hi,char *buf){
 U c=((U)hi<<64)+lo;assert(hi<(1ULL<<57));
 int min=m==1?0:2,max=m==1?2:3;
 for(int t=0;t<2;t++){
   F b[6]={0},d[6]={0};
   for(int j=len[t]-1;j>=0;j--)for(int i=0;i<2;i++)for(int k=min;k<max;k++){
     int z=3*i+k;F tmp=b[z]+(b[z]-d[z])+ys[t][6*j+z]-prod(b[z],c);
     d[z]=b[z];b[z]=tmp;
   }
   for(int i=0;i<6;i++){
     for(int k=0;k<2;k++){
       F q=k?d[i]:b[i];
       put(&buf,(Q)(int64_t)(q>>64));put(&buf,(Q)(uint64_t)q);
     }
   }
 }
}
void multiply(const char *args,char *buf){
 Q val[7];
 for(int i=0;i<7;i++)val[i]=strtoflt128(args+64*i,NULL);
 int J=last;
 Z r=make(val[1],val[2]), add[2]={make(val[3],val[4]),make(val[5],val[6])};
 Q e=val[0];
 for(int j=J;j>=0;j--){
    Z D=diag[j]-e*mu[j]-sub[j+1]*(j==J?r:a[j+1]);
    Q rr=__real__ D, ii=__imag__ D;
    Z inv=make(rr,-ii)/(rr*rr+ii*ii);
    a[j]=sub[j]*inv;
    for(int i=0;i<2;i++)y[j][i]=inv*(obs[j][i]+(j==J?add[i]:sub[j+1]*y[j+1][i]));
 }
 for(int j=1;j<=J;j++)for(int i=0;i<2;i++)y[j][i]+=a[j]*y[j-1][i];
 for(int i=0;i<2;i++){
   Q er=0,A=0,B=0,su[12]={0},magb[12]={0};
   Z sums[12]={0};
   for(int j=0;j<=J;j++){
     Z g=y[j][i],left=j?sub[j]*y[j-1][i]:0,right=j==J?sub[j+1]*r*g:sub[j+1]*y[j+1][i];
     Z v=(diag[j]-e*mu[j])*g-left-right-obs[j][i]-(j==J?add[i]:0);
     er+=mag(v);A+=mag(g);B+=fabsq(obs[j][i]);
     if(j<63000)for(int f=0;f<12;f++){
        Q b=rhs[j][f];
        sums[f]+=g*b;
        su[f]+=fabsq(b);
        magb[f]+=mag(g)*fabsq(b);
     }
   }
   put(&buf,er);put(&buf,A);put(&buf,B);put(&buf,mag(y[J][i]));
   for(int f=0;f<12;f++){
     emit(&buf,sums[f]);put(&buf,su[f]);put(&buf,magb[f]);
   }
 }
}
