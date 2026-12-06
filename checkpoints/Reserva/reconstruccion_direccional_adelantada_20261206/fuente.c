#include "radial.c"
#include <stdlib.h>
#include <string.h>
/* True M2 uses radial.c force and Verlet. Aux arrays operate in sqrt(w/h)q. */
static void splitforce(int n,int l,int m,const double*lo,const double*hi,
 const double*th,const double*q,double*a,const double *D,const double*C,const double*S,
 double*f,double*u,double *norm) {
 int d=n+2;
 force(n,lo,hi,th,q,a);
 memset(norm,0,12*sizeof(double));
 for(int b=0;b<3;++b){
  double *y=u+b*m,*z=f+b*m;
  const double *p=q+b*d,*ac=a+b*d;
  double mass=th[b==2?1:0];
  for(int i=0;i<n;++i)y[l+i]=p[i+1]*S[i];
  z[l-1]=-C[l-1]*y[l]; z[l+n]=-C[l+n-1]*y[l+n-1];
  for(int i=0;i<n;++i){
   int j=l+i, k=i+1;
   double rho=q[k]*q[k]+q[d+k]*q[d+k], chi=q[2*d+k];
   double non=b==2 ? -th[4]*rho*p[k]-th[3]*rho : -(2*th[2]*rho+th[3]*chi+.5*th[4]*chi*chi)*p[k];
   /* Direct algebraic defect avoids subtracting large linear local accelerations. */
   double L=(i==0?0:lo[i]*S[i]/S[i-1])-C[j-1];
   double U=(i==n-1?0:hi[i]*S[i]/S[i+1])-C[j];
   double defect=L*y[j-1]+U*y[j+1]+(D[j]-lo[i]-hi[i])*y[j];
   z[j]=S[i]*non+defect;
   norm[b]+=fabs(S[i]*non);
   if(i>=2320 && i<2480)norm[3+b]+=fabs(S[i]*non);
   if(i>=2400)norm[6+b]+=fabs(S[i]*non);
   norm[9+b]+=fabs(defect);
   (void)mass;(void)ac;
  }
 }
}
static void fa(int m,int l,int n,const double*D,const double*C,const double*th,
 const double *p,const double *f,int cut,double *a){
 for(int b=0;b<3;++b){
  const double *y=p+(size_t)b*m,*z=f+(size_t)b*m;
  double *x=a+(size_t)b*m, mass=th[b==2?1:0];
  for(int j=1;j<m-1;++j)x[j]=C[j]*y[j+1]+C[j-1]*y[j-1]-(D[j]+mass)*y[j];
  for(int j=cut;j<=l+n;++j)x[j]+=z[j];
 }
}
static void half(int n,double dt,double*q,double*v,const double*a){
 for(int i=0;i<n;++i){v[i]+=.5*dt*a[i];q[i]+=dt*v[i];}
}
static void kick(int n,double dt,double*v,const double*a){
 for(int i=0;i<n;++i)v[i]+=.5*dt*a[i];
}
static void view(int d,int face,const double *q,const double*v,const double*S,double *out){
 for(int b=0;b<3;++b){
  out[2*b]=q[b*d+face]*(S?1./S[0]:1.);
  out[2*b+1]=q[b*d+face+1]*(S?1./S[1]:1.);
  out[2*b+6]=v[b*d+face]*(S?1./S[0]:1.);
  out[2*b+7]=v[b*d+face+1]*(S?1./S[1]:1.);
 }
}
/* y,v arrays for line instances: all, right of 58, right of 60, right of 62. */
int run(int n,int m,int l,int N,double dt,const double*lo,const double*hi,const double*th,
 const double *D,const double*C,const double*S,double*q,double*v,double*p,double*w,double*out,double*stats){
 size_t bytes=3*(size_t)m*sizeof(double);
 double *f=calloc(1,bytes), *u=calloc(1,bytes),*A=calloc(4,bytes),*a=calloc(3*(n+2),sizeof(double));
 if(!f||!u||!A||!a)return 3;
 int cuts[4]={l-1,l+2320,l+2400,l+2480};
 double z[12];
 splitforce(n,l,m,lo,hi,th,q,a,D,C,S,f,u,z);
 for(int k=0;k<4;++k)fa(m,l,n,D,C,th,p+(size_t)k*3*m,f,cuts[k],A+(size_t)k*3*m);
 for(int i=0;i<N;++i){
  half(3*(n+2),dt,q,v,a); half(12*m,dt,p,w,A);
  splitforce(n,l,m,lo,hi,th,q,a,D,C,S,f,u,z);
  kick(3*(n+2),dt,v,a);
  for(int k=0;k<4;++k)fa(m,l,n,D,C,th,p+(size_t)k*3*m,f,cuts[k],A+(size_t)k*3*m);
  kick(12*m,dt,w,A);
  double *o=out+60*(size_t)i;
  view(n+2,2400,q,v,0,o);
  for(int k=0;k<4;++k)view(m,l+2399,p+(size_t)k*3*m,w+(size_t)k*3*m,S+2399,o+12*(k+1));
  for(int j=0;j<12;++j)stats[j]+=dt*z[j];
 }
 free(A);free(a);free(u);free(f);return 0;
}
