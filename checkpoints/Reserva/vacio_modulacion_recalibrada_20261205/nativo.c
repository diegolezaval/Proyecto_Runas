#include "radial.c"
#include <stddef.h>
#include <string.h>
static void save(int m,int np,const int *ip,const double *q,const double *v,double *out){
    for(int i=0;i<np;i++) for(int c=0;c<3;c++){
        out[6*i+c]=q[m*c+ip[i]];
        out[6*i+3+c]=v[m*c+ip[i]];
    }
}
void nativo(int n,int N,int np,const int*ip,double dt,const double *lo,const double *hi,
            const double *th,double *q,double *v,double *out){
    int m=n+2,sz=3*m;
    double a[sz];memset(a,0,sizeof a);
    force(n,lo,hi,th,q,a);
    for(int k=0;k<N;k++){
        for(int i=0;i<sz;i++){v[i]+=.5*dt*a[i];q[i]+=dt*v[i];}
        force(n,lo,hi,th,q,a);
        for(int i=0;i<sz;i++)v[i]+=.5*dt*a[i];
        save(m,np,ip,q,v,out+(size_t)k*np*6);
    }
}
