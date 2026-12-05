/* Keep M2 force, signed FV flux and free Verlet operator unmodified. */
#include "radial.c"

static double temporal(double s, double T, double omega) {
    if (s <= 0. || s >= T) return 0.;
    const double x=sin(3.14159265358979323846*s/T);
    return x*x*sin(omega*s);
}

static double j(double s,double x,double y) {
    return 0.0035912196276076985*(x*temporal(s,8.,2.3)+y*temporal(s,32.,.4));
}

int fuente(int n,int steps,int start,double dt,double dx,
           const double *lo,const double *hi,const double *theta,
           double *q,double *v,double *integrals,int ns,
           const double *forma,const double *peso,double x,double y,double *work) {
    const int stride=n+2,count=3*stride,z0=2*stride+1;
    int faces[2]={(int)lround(40./dx),(int)lround(60./dx)};
    double conduct[2]={1600./dx,3600./dx};
    double acc[count], previous[6], current[6];
    for(int k=0;k<count;++k)acc[k]=0.;
    force(n,lo,hi,theta,q,acc);
    double j0=j(start*dt,x,y);
    for(int k=0;k<ns;++k)acc[z0+k]+=j0*forma[k];
    for(int k=0;k<2;++k)flux(stride,faces[k],conduct[k],q,v,previous+3*k);
    for(int step=0;step<steps;++step){
        for(int k=0;k<count;++k){v[k]+=.5*dt*acc[k];q[k]+=dt*v[k];}
        double j1=j((start+step+1)*dt,x,y);
        double mid=.5*(j0+j1)*dt, sum=0., pos=0.;
        for(int k=0;k<ns;++k){
            double p=peso[k]*v[z0+k];
            sum+=p;
            pos+=fmax(0.,mid*p);
        }
        double inc=mid*sum;
        work[0]+=inc;
        work[1]+=fmax(0.,inc);
        work[2]+=pos;
        force(n,lo,hi,theta,q,acc);
        for(int k=0;k<ns;++k)acc[z0+k]+=j1*forma[k];
        for(int k=0;k<count;++k)v[k]+=.5*dt*acc[k];
        for(int k=0;k<2;++k)flux(stride,faces[k],conduct[k],q,v,current+3*k);
        for(int k=0;k<6;++k){integrals[k]+=.5*dt*(previous[k]+current[k]);previous[k]=current[k];}
        j0=j1;
        if(work[1]>3.4e-5)return step+1;
    }
    return 0;
}
