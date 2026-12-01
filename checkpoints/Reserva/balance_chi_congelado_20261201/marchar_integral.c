#include <stddef.h>
/* Canonical components (sqrt(2)*Re, sqrt(2)*Im, chi), symmetric Hessian. */
void march_integral(int nr,int nz,int nstep,double dt,double dx,const double *h,double *x,double *v,double *a,double *integral_x){
    size_t n=(size_t)nr*nz; double g=1/(dx*dx);
    for(int step=0;step<=nstep;++step){
        for(int j=0;j<nr;++j){
            double plus=1+0.5/(j+0.5),minus=1-0.5/(j+0.5);
            for(int k=0;k<nz;++k){
                size_t l=(size_t)j*nz+k; const double *u=x+3*l,*H=h+6*l;
                const double *up=j+1<nr?u+3*nz:NULL,*dn=j?u-3*nz:NULL;
                const double *left=k?u-3:NULL,*right=k+1<nz?u+3:NULL;
                double lap[3];
                for(int m=0;m<3;++m){
                    double q=u[m];
                    lap[m]=g*(plus*((up?up[m]:-q)-q)+minus*((dn?dn[m]:q)-q)+(left?left[m]:-q)+(right?right[m]:-q)-2*q);
                }
                double *p=a+3*l;
                p[0]=lap[0]-(H[0]*u[0]+H[3]*u[1]+H[4]*u[2]);
                p[1]=lap[1]-(H[3]*u[0]+H[1]*u[1]+H[5]*u[2]);
                p[2]=lap[2]-(H[4]*u[0]+H[5]*u[1]+H[2]*u[2]);
            }
        }
        if(step==nstep)break;
        double kick=step?dt:.5*dt;
        for(size_t l=0;l<3*n;l++){double x0=x[l];v[l]+=kick*a[l];x[l]+=dt*v[l];integral_x[l]+=.5*dt*(x0+x[l]);}
    }
    for(size_t l=0;l<3*n;l++)v[l]+=.5*dt*a[l];
}
