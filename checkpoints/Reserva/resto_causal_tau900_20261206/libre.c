// Homogeneous FV--Verlet, preserving the archive's native spatial weights.
#include <stddef.h>
#include <stdlib.h>
static void force(int n,int m,const double *lo,const double *hi,const double *mass,const double *q,double *a) {
    for(int c=0;c<3;c++) {
        const double *p=q+c*m; double *b=a+c*m;
        for(int i=1;i<=n;i++)
            b[i]=hi[i-1]*(p[i+1]-p[i])-lo[i-1]*(p[i]-p[i-1])-mass[c]*p[i];
    }
}
void libre(int n,int steps,int face,double dt,const double *lo,const double *hi,const double *mass,double *q,double *v,double *out){
    const int m=n+2,sz=3*m;
    double *a=calloc((size_t)sz,sizeof(double));
    force(n,m,lo,hi,mass,q,a);
    for(int j=0;j<steps;++j){
        for(int i=0;i<sz;i++){v[i]+=.5*dt*a[i];q[i]+=dt*v[i];}
        force(n,m,lo,hi,mass,q,a);
        for(int i=0;i<sz;i++)v[i]+=.5*dt*a[i];
        for(int p=0;p<2;p++)for(int k=0;k<3;k++){
            out[j*12+p*6+k]=q[k*m+face+p];
            out[j*12+p*6+3+k]=v[k*m+face+p];
        }
    }
    free(a);
}
