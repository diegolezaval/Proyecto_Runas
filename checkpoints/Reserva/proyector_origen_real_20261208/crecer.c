#include <stddef.h>
#include <math.h>
/* q/v/a row order Re Phi, Im Phi, chi, with one halo at each end.
   No magnitude cutoff: only cells whose q and half-kick v are all exactly zero
   are excluded, with one extra force cell. Max allocation covers real cone. */
#define OUT 30
static void fstep(int n,int p,const double *restrict lo,const double *restrict hi,
 const double *restrict th,const double *restrict q,double *restrict acc) {
 int m=n+2;
 const double *a=q,*b=q+m,*z=q+2*m;
 for(int i=1;i<=p;i++){
  double density=a[i]*a[i]+b[i]*b[i];
  double local=th[0]+2*th[2]*density+th[3]*z[i]+.5*th[4]*z[i]*z[i];
  acc[i]=hi[i-1]*(a[i+1]-a[i])-lo[i-1]*(a[i]-a[i-1])-local*a[i];
  acc[m+i]=hi[i-1]*(b[i+1]-b[i])-lo[i-1]*(b[i]-b[i-1])-local*b[i];
  acc[2*m+i]=hi[i-1]*(z[i+1]-z[i])-lo[i-1]*(z[i]-z[i-1])-(th[1]+th[4]*density)*z[i]-th[3]*density;
 }
}
static void record(int n,int top,int np,const int *ip,const double *th,
 const double *q,const double *v,const double *w,const double *wg,
 const double *w0,const double *w1,const double *c0,const double *c1,double *probe,double *o,int obs) {
 int m=n+2;
 for(int k=0;k<np;k++)for(int j=0;j<3;j++){
   probe[6*k+j]=q[j*m+ip[k]];
   probe[6*k+j+3]=v[j*m+ip[k]];
 }
 for(int l=0;l<OUT;l++)o[l]=0;
 if(!obs)return;
 const double *a=q,*b=q+m,*z=q+2*m;
 for(int i=1;i<=top;i++){
   int j=i-1;
   double a0=a[i],b0=b[i],z0=z[i];
   double rho=a0*a0+b0*b0;
   double k=2*th[2]*rho+th[3]*z0+.5*th[4]*z0*z0;
   double s0=-k*a0,s1=-k*b0,s2=-th[4]*rho*z0-th[3]*rho;
   o[0]+=w0[j]*s0+c0[j]*a0; o[1]+=w0[j]*s1+c0[j]*b0; o[2]+=w0[j]*s2+c0[j]*z0;
   o[3]+=w1[j]*s0+c1[j]*a0; o[4]+=w1[j]*s1+c1[j]*b0; o[5]+=w1[j]*s2+c1[j]*z0;
   o[6]+=w0[j]*a0; o[7]+=w0[j]*b0; o[8]+=w0[j]*z0;
   o[9]+=w1[j]*a0; o[10]+=w1[j]*b0; o[11]+=w1[j]*z0;
   if(i>2400) {
     double ww=w[j],gg=wg[j],g0=fabs(s0),g1=fabs(s1),g2=fabs(s2);
     o[12]+=ww*g0;o[13]+=ww*g1;o[14]+=ww*g2;
     o[15]+=gg*g0;o[16]+=gg*g1;o[17]+=gg*g2;
     o[18]+=gg*s0;o[19]+=gg*s1;o[20]+=gg*s2;
     o[21]+=ww*s0;o[22]+=ww*s1;o[23]+=ww*s2;
     if(i>40960){o[24]+=ww*g0;o[25]+=ww*g1;o[26]+=ww*g2;}
     if(i>2480){o[27]+=gg*s0;o[28]+=gg*s1;o[29]+=gg*s2;}
   }
 }
}
void toma(int n,int top,int np,const int *ip,const double *th,const double *q,const double *v,
 const double *w,const double *wg,const double *w0,const double *w1,const double *c0,const double *c1,
 double *probe,double *out,int obs) {
 record(n,top,np,ip,th,q,v,w,wg,w0,w1,c0,c1,probe,out,obs);
}
int avanzar(int n,int top,int steps,int np,const int *ip,double dt,const double *lo,const double *hi,
 const double *th,double *restrict q,double *restrict v,double *restrict acc,
 const double *w,const double *wg,const double *w0,const double *w1,const double *c0,const double *c1,
 double *probe,double *out,int obs,int full) {
 int m=n+2;double d=.5*dt;
 if(!full && top<n)top++;
 if(full)top=n;
 fstep(n,top,lo,hi,th,q,acc);
 for(int k=0;k<steps;k++){
  for(int j=0;j<3;j++){int u=j*m;for(int i=1;i<=top;i++){
    v[u+i]+=d*acc[u+i]; q[u+i]+=dt*v[u+i];
  }}
  if(!full){
   while(top>1 && q[top]==0 && q[m+top]==0 && q[2*m+top]==0 &&
       v[top]==0 && v[m+top]==0 && v[2*m+top]==0)top--;
   if(top<n)top++;
  }
  fstep(n,top,lo,hi,th,q,acc);
  for(int j=0;j<3;j++){int u=j*m;for(int i=1;i<=top;i++)v[u+i]+=d*acc[u+i];}
  record(n,top,np,ip,th,q,v,w,wg,w0,w1,c0,c1,probe+(size_t)k*np*6,out+(size_t)k*OUT,obs);
 }
 return top;
}
