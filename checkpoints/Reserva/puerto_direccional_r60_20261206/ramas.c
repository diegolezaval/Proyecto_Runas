#include "radial.c"
#include <stdlib.h>
#include <string.h>
static inline void half(int n,double dt,double*q,double*v,const double*a) {
 for (int i=1;i<=n;++i) {v[i]+=.5*dt*a[i];q[i]+=dt*v[i];}
}
static inline void kick(int n,double dt,double*v,const double*a) {
 for (int i=1;i<=n;++i) v[i]+=.5*dt*a[i];
}
static void push(int n,double d,double*q,double*v,const double*a){
 for(int f=0;f<3;++f)half(n,d,q+f*(n+2),v+f*(n+2),a+f*(n+2));
}
static void pull(int n,double d,double*v,const double*a){
 for(int f=0;f<3;++f)kick(n,d,v+f*(n+2),a+f*(n+2));
}
static void lap(int n,double c,const double*m,const double*q,double*a){
 int d=n+2;
 for(int f=0;f<3;++f){
  const double *x=q+f*d;double *r=a+f*d;double z=m[f==2?1:0];
  for(int j=1;j<=n;++j)r[j]=c*(x[j+1]-2*x[j]+x[j-1])-z*x[j];
 }
}
static void link_branches(int n,int nc,int L,const double*q,double*lead,double*ext,double *meta){
 const int d=n+2,m=n-nc+2,z=L+2;
 double r0=(nc-.5)*.025,r1=(nc+.5)*.025;
 double *lp=lead+3*z,*lm=lp+3*z,*xm=ext+3*m;
 for(int f=0;f<3;++f) {
  lead[f*z+L+1]=r1*q[f*d+nc+1];
  lp[f*z+L+1]=r1*ext[f*m+1];
  lm[f*z+L+1]=r1*xm[f*m+1];
  /* Still the same causal lead in both branches. Difference from intact written as a
     correction to the recorded ghost to preserve exact agreement when drives match. */
  double g=q[f*d+nc]-lead[f*z+L]/r0;
  ext[f*m]=q[f*d+nc]+(lp[f*z+L]-lead[f*z+L])/r0;
  xm[f*m]=lm[f*z+L]/r0;
  meta[f]=g;
 }
}
static void diag(int n,int nc,int ni,const int*ix,int ns,int s0,const double*th,
 const double*q,const double*v,const double*ext,const double*ve,const double *meta,double*out,double*src) {
 int d=n+2,m=n-nc+2;
 for(int b=0;b<3;++b){
  const double *p=b?ext+(b-1)*3*m:q,*w=b?ve+(b-1)*3*m:v;
  int s=b?m:d,off=b?nc:0;
  for(int j=0;j<ni;++j)for(int f=0;f<3;++f){
    int i=ix[j]-off;
    out[(b*ni+j)*6+f]=p[f*s+i];
    out[(b*ni+j)*6+f+3]=w[f*s+i];
  }
 }
 for(int f=0;f<3;++f)out[18*ni+f]=meta[f];
 for(int b=0;b<2;++b){
  const double *p=b?ext+3*m:q;const int s=b?m:d,off=b?nc:0;
  for(int j=0;j<ns;++j) {
   int i=s0+j-off;
   double a=p[i],z=p[2*s+i],y=p[s+i],rho=a*a+y*y;
   double mf=2*th[2]*rho+th[3]*z+.5*th[4]*z*z;
   src[(b*ns+j)*3]=-mf*a;
   src[(b*ns+j)*3+1]=-mf*y;
   src[(b*ns+j)*3+2]=-th[4]*rho*z-th[3]*rho;
  }
 }
}
int ramas(int n,int nc,int L,int K,int ni,const int*ix,int ns,int s0,double dt,
 const double*lo,const double*hi,const double*th,double*q,double*v,double*ext,double*ve,
 double*lead,double*vl,double*buffer,double*source){
 int d=n+2,m=n-nc+2,z=L+2;double c=1./(.025*.025);
 double *a=calloc(3*d,sizeof(double)),*b=calloc(6*m,sizeof(double)),*p=calloc(9*z,sizeof(double));
 if(!a||!b||!p)return 2;
 double g[3]={0};
 link_branches(n,nc,L,q,lead,ext,g);
 force(n,lo,hi,th,q,a);
 for(int j=0;j<2;j++)force(n-nc,lo+nc,hi+nc,th,ext+3*m*j,b+3*m*j);
 for(int j=0;j<3;j++)lap(L,c,th,lead+3*z*j,p+3*z*j);
 for(int i=0;i<K;i++){
  push(n,dt,q,v,a);
  for(int j=0;j<2;j++)push(n-nc,dt,ext+3*m*j,ve+3*m*j,b+3*m*j);
  for(int j=0;j<3;j++)push(L,dt,lead+3*z*j,vl+3*z*j,p+3*z*j);
  link_branches(n,nc,L,q,lead,ext,g);
  force(n,lo,hi,th,q,a);
  for(int j=0;j<2;j++)force(n-nc,lo+nc,hi+nc,th,ext+3*m*j,b+3*m*j);
  for(int j=0;j<3;j++)lap(L,c,th,lead+3*z*j,p+3*z*j);
  pull(n,dt,v,a);
  for(int j=0;j<2;j++)pull(n-nc,dt,ve+3*m*j,b+3*m*j);
  for(int j=0;j<3;j++)pull(L,dt,vl+3*z*j,p+3*z*j);
  double *o=buffer+(size_t)i*(18*ni+3);
  /* For the replayed ghost, derivative is the difference of the actual matching
     trace and the lead response. Branch plus equals intact in this run. */
  for(int f=0;f<3;++f) {
   ve[f*m]=v[f*d+nc]+(vl[(3+f)*z+L]-vl[f*z+L])/((nc-.5)*.025);
   ve[(3+f)*m]=vl[(6+f)*z+L]/((nc-.5)*.025);
  }
  diag(n,nc,ni,ix,ns,s0,th,q,v,ext,ve,g,o,source+(size_t)i*6*ns);
 }
 free(a);free(b);free(p);return 0;
}
