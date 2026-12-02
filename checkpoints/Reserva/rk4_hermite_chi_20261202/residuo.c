#include <math.h>
#include <float.h>
#include <stdint.h>
#include <string.h>

/* Canonical vectors: three fields for the base, then three for its tangent. */
static double lap(const double *x,int j,int k,int nr,int nz,int c,double inv) {
    size_t i=(size_t)j*nz+k;
    double v=x[6*i+c],a=1+.5/(j+.5),b=1-.5/(j+.5);
    double up=j+1<nr?x[6*(i+nz)+c]:-v, dn=j?x[6*(i-nz)+c]:v;
    double l=k?x[6*(i-1)+c]:-v, r=k+1<nz?x[6*(i+1)+c]:-v;
    return inv*(a*(up-v)+b*(dn-v)+(l-v)+(r-v));
}
static void mul(const double *a,int n,const double *b,int m,double *v) {
    for(int i=0;i<n;++i) for(int j=0;j<m;++j) v[i+j]+=a[i]*b[j];
}
void rhs(int nr,int nz,double inv,double m2,double M2,double c,double h,double lam,
         const double *x,double *acc) {
    for(int j=0;j<nr;j++)for(int k=0;k<nz;k++){
      size_t i=(size_t)j*nz+k; const double *v=x+6*i;
      double a=v[0],b=v[1],z=v[2],A=v[3],B=v[4],Z=v[5];
      double s=.5*(a*a+b*b),ds=a*A+b*B,C=c+h*z;
      double K=m2+2*lam*s+c*z+.5*h*z*z,W=M2+h*s,DK=2*lam*ds+C*Z;
      double r[6]={K*a,K*b,W*z+c*s,K*A+DK*a,K*B+DK*b,W*Z+C*ds};
      for(int d=0;d<6;d++)acc[6*i+d]=lap(x,j,k,nr,nz,d,inv)-r[d];
    }
}
void residual(int nr,int nz,double inv,double dt,double m2,double M2,double c,double h,double lam,
       const double *poly,double *env,double *stats,uint64_t *hash,double *all) {
    size_t n=(size_t)nr*nz;
    const size_t N=n*6;
    double dti=1/(dt*dt);
    hash[0]=hash[1]=UINT64_C(14695981039346656037);
    memset(stats,0,10*6*sizeof(double));
    for(int j=0;j<nr;j++)for(int k=0;k<nz;k++){
      size_t i=(size_t)j*nz+k; double X[6][4],G[6][10]={{0}};
      double s[7]={0},ds[7]={0},zz[7]={0}, C[4]={0},K[7],W[7],dk[7]={0};
      for(int d=0;d<6;d++)for(int t=0;t<4;t++)X[d][t]=poly[t*N+6*i+d];
      mul(X[0],4,X[0],4,s);mul(X[1],4,X[1],4,s);
      mul(X[0],4,X[3],4,ds);mul(X[1],4,X[4],4,ds);mul(X[2],4,X[2],4,zz);
      for(int t=0;t<7;t++){
        s[t]*=.5;
        K[t]=2*lam*s[t]+.5*h*zz[t]+(t<4?c*X[2][t]:0.);
        W[t]=h*s[t];dk[t]=2*lam*ds[t];
      }
      K[0]+=m2;W[0]+=M2;
      for(int t=0;t<4;t++)C[t]=h*X[2][t]; C[0]+=c;
      mul(C,4,X[5],4,dk);
      mul(K,7,X[0],4,G[0]);mul(K,7,X[1],4,G[1]);mul(W,7,X[2],4,G[2]);
      mul(K,7,X[3],4,G[3]);mul(K,7,X[4],4,G[4]);mul(W,7,X[5],4,G[5]);
      mul(dk,7,X[0],4,G[3]);mul(dk,7,X[1],4,G[4]);mul(C,4,ds,7,G[5]);
      for(int t=0;t<7;t++)G[2][t]+=c*s[t];
      for(int d=0;d<6;d++){
        double total=0,sc=0,xx=0;
        for(int t=0;t<10;t++){
          double l=t<4?lap(poly+t*N,j,k,nr,nz,d,inv):0.;
          double a=t<2?(t+2)*(t+1)*X[d][t+2]*dti:0.;
          double val=a-l+G[d][t],v=fabs(val);
          if(all)all[t*N+6*i+d]=val;
          uint64_t bits;memcpy(&bits,&val,sizeof(bits));
          hash[d/3]=(hash[d/3]^bits)*UINT64_C(1099511628211);
          if(v>stats[6*t+d])stats[6*t+d]=v;
          total+=v;sc+=fabs(a)+fabs(l)+fabs(G[d][t]);
          if(t<4)xx+=fabs(X[d][t]);
        }
        /* A numerical guard, not an outward-rounded interval arithmetic guarantee. */
        env[6*i+d]=total+128*DBL_EPSILON*(sc+xx*(dti+M2+fabs(c)+1.));
      }
    }
}
