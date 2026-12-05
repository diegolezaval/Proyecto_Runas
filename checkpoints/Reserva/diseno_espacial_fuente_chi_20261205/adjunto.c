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
static void vfaces(int m, const int *faces,const double *v,double *d){
    for(int f=0;f<2;++f)for(int c=0;c<3;++c)for(int b=0;b<2;++b)
        d[6*f+2*c+b]=v[c*m+faces[f]+b];
}
/* Mode 1: nominal and independent fixed-direction tangent (p0). Mode 0: checkpoint replay.
   q-periodic history stores no full velocities: only both face pairs. */
void forward(int n,int steps,int start,double dt,double dx,const double *lo,const double *hi,
             const double *th,const double *p,const double *w,double *q,double *v,
             double *dq,double *dv,double *I,double *L,double *hist,double *trace,int tangent){
    const int m=n+2,count=3*m,ns=(int)lround(6./dx);
    int faces[2]={(int)lround(40./dx),(int)lround(60./dx)};
    double conduct[2]={1600./dx,3600./dx};
    double a[count],d[count],f0[6],f1[6],z0[4],z1[4];
    for(int i=0;i<count;++i){a[i]=0.;d[i]=0.;}
    force(n,lo,hi,th,q,a);
    if(tangent)lin(n,lo,hi,th,q,dq,d);
    double j0=gtime(start,dt);
    if(j0!=0.)for(int i=1;i<=ns;++i){double u=j0*p[i-1];a[2*m+i]+=u;if(tangent)d[2*m+i]+=u;}
    if(tangent)for(int f=0;f<2;++f){
        flux(m,faces[f],conduct[f],q,v,f0+3*f);
        linflux(m,faces[f],conduct[f],q,v,dq,dv,z0+2*f);
    }else{
        memcpy(hist,q,(size_t)count*sizeof(double));vfaces(m,faces,v,trace);
    }
    for(int k=0;k<steps;++k){
        if(tangent)for(int i=0;i<count;++i){dv[i]+=.5*dt*d[i];dq[i]+=dt*dv[i];}
        for(int i=0;i<count;++i){v[i]+=.5*dt*a[i];q[i]+=dt*v[i];}
        double j1=gtime(start+k+1,dt);
        if(tangent&&(j0!=0.||j1!=0.)){
            double acc=0.,dl=0.,mid=.5*(j0+j1)*dt;
            for(int i=1;i<=ns;++i){
                double w0=(12.56637061435917295385*w[i-1])*p[i-1];
                acc+=w0*v[2*m+i];dl+=w0*(v[2*m+i]+dv[2*m+i]);
            }
            I[6]+=mid*acc;L[4]+=mid*dl;
        }
        force(n,lo,hi,th,q,a);
        if(tangent)lin(n,lo,hi,th,q,dq,d);
        if(j1!=0.)for(int i=1;i<=ns;++i){double u=j1*p[i-1];a[2*m+i]+=u;if(tangent)d[2*m+i]+=u;}
        for(int i=0;i<count;++i)v[i]+=.5*dt*a[i];
        if(tangent){
            for(int i=0;i<count;++i)dv[i]+=.5*dt*d[i];
            for(int f=0;f<2;++f){
                flux(m,faces[f],conduct[f],q,v,f1+3*f);
                linflux(m,faces[f],conduct[f],q,v,dq,dv,z1+2*f);
            }
            for(int i=0;i<6;++i){I[i]+=.5*dt*(f0[i]+f1[i]);f0[i]=f1[i];}
            for(int i=0;i<4;++i){L[i]+=.5*dt*(z0[i]+z1[i]);z0[i]=z1[i];}
        }else{
            memcpy(hist+(size_t)(k+1)*count,q,(size_t)count*sizeof(double));
            vfaces(m,faces,v,trace+(size_t)(k+1)*12);
        }
        j0=j1;
    }
}
/* Each row of B,U corresponds to one of FE40,FQ40,FE60,FQ60,W.
   Work uses the same endpoint average times the step displacement. */
void reverse_block(int n,int count,int start,int N,double dt,double dx,const double *lo,const double *hi,
                   const double *th,const double *p,const double *w,const double *alpha,const double *hist,
                   const double *trace,double *B,double *U,double *G) {
    const int m=n+2,cells=3*m,nr=(int)lround(40./dx);
    int fs[2]={(int)lround(40./dx),(int)lround(60./dx)};
    double ar[2]={12.56637061435917295385*(1600./dx),12.56637061435917295385*(3600./dx)};
    int first=(start+count==N)?count:count-1;
    for(int t=first;t>=0;--t){
        int k=start+t;
        const double *q=hist+(size_t)t*cells, *v=trace+12*t;
        double j0=gtime(k,dt),at=alpha[k];
        for(int o=0;o<5;++o){
            double *b=B+(size_t)o*cells,*u=U+(size_t)o*cells;
            if(k<N)for(int i=0;i<cells;++i)u[i]+=dt*b[i];
            /* Add half the objective derivative in v before the (combined) Hessian. */
            int f=o/2,i=0;
            if(o<4&&o%2==0){
                i=fs[f];
                for(int c=0;c<3;++c){
                    int a=c*m+i;
                    double dv=-.5*at*ar[f]*(c==2?.5:1.)*(q[a+1]-q[a]);
                    u[a]+=dv;u[a+1]+=dv;
                }
            }
            if(j0!=0.)for(int a=1;a<=nr;++a)G[(size_t)o*nr+a-1]+=dt*j0*u[2*m+a];
            /* Laplacian transpose in the storage coordinates (no hidden volume metric). */
            for(int c=0;c<3;++c)for(int a=1;a<=n;++a){
                int i0=c*m+a;
                double sum=(a>1 ? hi[a-2]*u[i0-1] : 0.)+(a<n ? lo[a]*u[i0+1] : 0.)
                            -(hi[a-1]+lo[a-1])*u[i0];
                b[i0]+=dt*sum;
            }
            for(int a=1;a<=n;++a){
                double x=q[a],y=q[m+a],z=q[2*m+a],rho=x*x+y*y;
                double local=th[0]+2*th[2]*rho+th[3]*z+.5*th[4]*z*z,g=th[3]+th[4]*z;
                double ux=u[a],uy=u[m+a],uz=u[2*m+a],par=x*ux+y*uy;
                b[a]-=dt*(local*ux+4*th[2]*x*par+2*g*x*uz);
                b[m+a]-=dt*(local*uy+4*th[2]*y*par+2*g*y*uz);
                b[2*m+a]-=dt*((th[1]+th[4]*rho)*uz+g*par);
            }
            if(o<4){
                i=fs[f];double A=at*ar[f];
                if(o%2==0)for(int c=0;c<3;++c){
                    int a=c*m+i;double z=(c==2?.5:1.)*A;
                    double dv=-.5*z*(q[a+1]-q[a]),dp=z*(v[6*f+2*c]+v[6*f+2*c+1]);
                    u[a]+=dv;u[a+1]+=dv;b[a]+=dp;b[a+1]-=dp;
                }else{
                    b[i]-=2*A*q[m+i+1];b[m+i]+=2*A*q[i+1];
                    b[i+1]+=2*A*q[m+i];b[m+i+1]-=2*A*q[i];
                }
            }else if(k<=(int)lround(32./dt)+1){
                double jplus=gtime(k+1,dt),jminus=gtime(k-1,dt),jq=.5*(jminus-jplus),jmid=.5*(j0+jplus);
                for(int a=1;a<=nr;++a){
                    double w0=12.56637061435917295385*w[a-1];
                    b[2*m+a]+=w0*p[a-1]*jq;
                    if(jmid!=0.&&k<N)G[(size_t)o*nr+a-1]+=jmid*w0*(q[cells+2*m+a]-q[2*m+a]);
                }
            }
        }
    }
}
