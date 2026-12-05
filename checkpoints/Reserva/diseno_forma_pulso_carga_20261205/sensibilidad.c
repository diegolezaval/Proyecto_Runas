/* Adjoint at the fixed slow source, retaining the original FV force and flux. */
#include "radial.c"
#include <string.h>
static double gtime(int k,double dt) {
    double s=k*dt;
    if(s<=0. || s>=32.)return 0.;
    double x=sin(3.14159265358979323846*s/32.);
    return .0035912196276076985*(.5*(x*x*sin(.4*s)));
}
static void lin(int n,const double *lo,const double *hi,const double *th,
                const double *q,const double *dq,double *da) {
    const int m=n+2;
    for(int i=1;i<=n;++i){
        double a=q[i],b=q[m+i],z=q[2*m+i],rho=a*a+b*b;
        double local=th[0]+2*th[2]*rho+th[3]*z+.5*th[4]*z*z,k=th[3]+th[4]*z,l=4*th[2];
        double A=dq[i],B=dq[m+i],Z=dq[2*m+i],par=a*A+b*B;
        for(int c=0;c<3;++c){
            int o=c*m+i;
            da[o]=hi[i-1]*(dq[o+1]-dq[o])-lo[i-1]*(dq[o]-dq[o-1]);
        }
        da[i]-=local*A+l*a*par+k*a*Z;
        da[m+i]-=local*B+l*b*par+k*b*Z;
        da[2*m+i]-=(th[1]+th[4]*rho)*Z+2*k*par;
    }
}
static void linflux(int m,int face,double conduct,const double *q,const double *v,
                    const double *u,const double *w,double *r) {
    double S=0;
    for(int c=0;c<3;++c){
        int i=c*m+face;
        S+=(c==2?.5:1.)*((v[i]+v[i+1])*(u[i+1]-u[i])+
                                (w[i]+w[i+1])*(q[i+1]-q[i]));
    }
    int i=face,j=face+1;
    const double area=12.56637061435917295385*conduct;
    r[0]=-area*S;
    r[1]=-2*area*(u[i]*q[m+j]+q[i]*u[m+j]-u[m+i]*q[j]-q[m+i]*u[j]);
}
#include <stdlib.h>
/* State and K Cauchy tangent pairs, all sharing the same source (no source derivative).
   Accumulate signed FE/FQ at r40/60, W, energy moment at r60, and positive W. */
int trazar(int n,int nk,int steps,int start,int read,double dt,double dx,const double *lo,const double *hi,
           const double *th,const double *p,const double *w,double *q,double *v,double *dq,double *dv,
           double *I,double *L) {
    const int m=n+2,count=3*m,ns=(int)lround(6./dx);
    int faces[2]={(int)lround(40./dx),(int)lround(60./dx)};
    double conduct[2]={1600./dx,3600./dx};
    double *buf=calloc((size_t)(nk+1)*count,sizeof(double)), *a=buf;
    if(!buf)return -1;
    double f0[6],f1[6],z0[4*(nk+1)],z1[4*(nk+1)];
    force(n,lo,hi,th,q,a);
    for(int k=0;k<nk;++k)lin(n,lo,hi,th,q,dq+(size_t)k*count,buf+(size_t)(k+1)*count);
    double j0=read?gtime(start,dt):0.;
    if(j0!=0.)for(int i=1;i<=ns;++i)a[2*m+i]+=j0*p[i-1];
    for(int f=0;f<2;++f){
        flux(m,faces[f],conduct[f],q,v,f0+3*f);
        for(int k=0;k<nk;++k)linflux(m,faces[f],conduct[f],q,v,dq+(size_t)k*count,dv+(size_t)k*count,z0+4*k+2*f);
    }
    for(int s=0;s<steps;++s){
        for(int k=0;k<nk;++k){
            double *x=dq+(size_t)k*count,*y=dv+(size_t)k*count,*g=buf+(size_t)(k+1)*count;
            for(int i=0;i<count;++i){y[i]+=.5*dt*g[i];x[i]+=dt*y[i];}
        }
        for(int i=0;i<count;++i){v[i]+=.5*dt*a[i];q[i]+=dt*v[i];}
        int t=start+s;
        double j1=read?gtime(t+1,dt):0.;
        if(j0!=0.||j1!=0.){
            double work=0.,mid=.5*(j0+j1)*dt;
            for(int i=1;i<=ns;++i)work+=(12.56637061435917295385*w[i-1]*p[i-1])*v[2*m+i];
            double step=mid*work;
            I[4]+=step;I[6]+=fmax(0.,step);
            if(I[6]>3.4e-5){free(buf);return s+1;}
            for(int k=0;k<nk;++k){
                double *y=dv+(size_t)k*count, dw=0.;
                for(int i=1;i<=ns;++i)dw+=(12.56637061435917295385*w[i-1]*p[i-1])*y[2*m+i];
                L[6*k+4]+=mid*dw;
            }
        }
        force(n,lo,hi,th,q,a);
        if(j1!=0.)for(int i=1;i<=ns;++i)a[2*m+i]+=j1*p[i-1];
        for(int k=0;k<nk;++k){
            double *gg=buf+(size_t)(k+1)*count,*y=dv+(size_t)k*count;
            lin(n,lo,hi,th,q,dq+(size_t)k*count,gg);
            for(int i=0;i<count;++i)y[i]+=.5*dt*gg[i];
        }
        for(int i=0;i<count;++i)v[i]+=.5*dt*a[i];
        for(int f=0;f<2;++f){
            flux(m,faces[f],conduct[f],q,v,f1+3*f);
            for(int k=0;k<nk;++k)linflux(m,faces[f],conduct[f],q,v,dq+(size_t)k*count,dv+(size_t)k*count,z1+4*k+2*f);
        }
        for(int k=0;k<nk;++k){
            L[6*k+5]+=.5*dt*(t*dt*z0[4*k+2]+(t+1)*dt*z1[4*k+2]);
            for(int l=0;l<4;++l){L[6*k+l]+=.5*dt*(z0[4*k+l]+z1[4*k+l]);z0[4*k+l]=z1[4*k+l];}
        }
        I[5]+=.5*dt*(t*dt*f0[3]+(t+1)*dt*f1[3]);
        for(int f=0;f<2;++f)for(int c=0;c<2;++c)I[2*f+c]+=.5*dt*(f0[3*f+c]+f1[3*f+c]);
        for(int i=0;i<6;++i)f0[i]=f1[i];j0=j1;
    }
    if(read && (start+steps)*dt>=32. && I[4]>1.7e-5){free(buf);return steps;}
    free(buf);return 0;
}
