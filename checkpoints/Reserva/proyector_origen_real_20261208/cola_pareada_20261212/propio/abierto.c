/* Pointwise open Green diagnostic. Plane-wave completion at J is
   a numerical approximation, not an interval at arbitrary frequency. */
#include <complex.h>
#include <math.h>
#include <stdlib.h>
typedef double complex Z;
int green(int J,int n,int nf,int np,const double *ps,const double *src,
          const double *w,const double *rho,const double *last,Z *out) {
 double *a=malloc((J+2)*sizeof(double)),*b=malloc((J+2)*sizeof(double)),
 *mu=malloc((J+2)*sizeof(double)),*u=malloc((J+2)*sizeof(double));
 Z *f=malloc((J+2)*sizeof(Z)),*B=malloc((n+1)*sizeof(Z));
 if(!a||!b||!mu||!u||!f||!B||n>J)return 0;
 for(int j=0;j<J+2;j++){
   double x=j+.5;mu[j]=1+1/(12*x*x);b[j]=2+1/(2*x*x);
   a[j]=j==0?0:1+0.25/(j*(double)j-.25);
 }
 for(int i=0;i<np;i++){
  double p=ps[i],s=sin(.5*p),e=4*s*s;
  Z z=cos(p)+I*sin(p);f[J]=1;f[J+1]=z;
  for(int j=J;j>0;j--) f[j-1]=((b[j]-e*mu[j])*f[j]-a[j+1]*f[j+1])/a[j];
  u[0]=.5;u[1]=1.5*(1-e/3);
  for(int j=1;j<n;j++) u[j+1]=((b[j]-e*mu[j])*u[j]-a[j]*u[j-1])/a[j+1];
  int j0=2400;
  Z inv=1/(a[j0+1]*(u[j0+1]*f[j0]-u[j0]*f[j0+1]));
  for(int c=0;c<nf;c++){
   const double *v=src+(size_t)c*n;
   double left=0;B[n]=0;
   for(int j=n-1;j>=0;j--)B[j]=B[j+1]+f[j]*v[j];
   Z y0=0,y1=0,o0=0,o1=0;
   for(int j=0;j<=J;j++){
    if(j<n)left+=u[j]*v[j];
    Z y=f[j]*left+(j<n?u[j]*B[j+1]:0);
    if(j==2399)y0=y/2399.5;
    if(j==2400)y1=y/2400.5;
    o0+=w[j]*y;o1+=w[J+1+j]*y;
   }
   o0+=left*last[0]*(rho[0]*z)/(1-rho[0]*z);
   o1+=left*last[1]*(rho[1]*z)/(1-rho[1]*z);
   Z *r=out+((size_t)i*nf+c)*4;
   r[0]=inv*y0;r[1]=inv*y1;r[2]=inv*o0;r[3]=inv*o1;
  }
 }
 free(a);free(b);free(mu);free(u);free(f);free(B);return 1;
}
