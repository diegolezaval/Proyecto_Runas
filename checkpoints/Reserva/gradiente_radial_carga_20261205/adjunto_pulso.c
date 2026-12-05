/* Discrete VJP of the archived velocity Verlet, in stored coordinates. */
#include "sensibilidad.c"
#include <string.h>
void replay(int n,int start,int N,int on,double dt,double dx,const double *lo,const double *hi,
                const double *th,const double *p,double *q,double *v,double *Q,double *V) {
    const int m=n+2,cells=3*m,ns=(int)lround(6./dx);
    int faces[2]={(int)lround(40./dx),(int)lround(60./dx)};
    double a[cells]; memset(a,0,sizeof(a));
    force(n,lo,hi,th,q,a);
    double j=on?gtime(start,dt):0.;
    if(j!=0.)for(int i=1;i<=ns;i++)a[2*m+i]+=j*p[i-1];
    for(int k=0;k<=N;k++){
        memcpy(Q+(size_t)k*cells,q,sizeof(a));
        for(int f=0;f<2;f++)for(int c=0;c<3;c++)for(int z=0;z<2;z++)
            V[12*k+6*f+2*c+z]=v[c*m+faces[f]+z];
        if(k==N)break;
        for(int i=0;i<cells;i++){v[i]+=.5*dt*a[i];q[i]+=dt*v[i];}
        force(n,lo,hi,th,q,a);
        j=on?gtime(start+k+1,dt):0.;
        if(j!=0.)for(int i=1;i<=ns;i++)a[2*m+i]+=j*p[i-1];
        for(int i=0;i<cells;i++)v[i]+=.5*dt*a[i];
    }
}
/* mode 0: no observable along this stage; 1: [FE40,FQ40,FE60,FQ60] with -W
   in each E row for on; 2: vacuum [-FE60,-FQ60,(M-C*FE60)/FE60]. 
   At an interior node B and U arrive from its future half-kick, not as an
   already split state covector. At stage ends each call accounts for its own
   half-kick only and returns the real (q,v) state covector at the start.
   The velocity part of a node objective passes only the incoming half-kick. */
void pull(int n,int start,int K,int N,int mode,int on,double dt,double dx,double centroid,double flow,
          const double *lo,const double *hi,const double *th,const double *p,const double *w,
          const double *alpha,const double *Q,const double *V,double *B,double *U) {
    const int m=n+2,cells=3*m,ns=(int)lround(6./dx);
    int faces[2]={(int)lround(40./dx),(int)lround(60./dx)};
    double ar[2]={12.56637061435917295385*(1600./dx),12.56637061435917295385*(3600./dx)};
    double lam[cells];
    for(int t=(start+K==N?K:K-1);t>=0;t--){
        int k=start+t;
        double prev=k>0?.5*dt:0.,next=k<N?.5*dt:0.,both=prev+next;
        const double *q=Q+(size_t)t*cells,*v=V+12*t;
        for(int o=0;o<(mode==2?3:4);o++){
            double *b=B+(size_t)o*cells,*u=U+(size_t)o*cells;
            if(k<N)for(int i=0;i<cells;i++)u[i]+=dt*b[i]; /* reverse outgoing drift */
            for(int i=0;i<cells;i++)lam[i]=both*u[i];
            if(mode){
                int f=mode==2?1:o/2,i=faces[f];
                int energy=(o%2)==0;
                double at=alpha[k];
                if(mode==2)at*=o==2?(k*dt-centroid)/flow:-1.;
                double A=at*ar[f];
                if(energy)for(int c=0;c<3;c++){
                    int a=c*m+i;
                    double z=(c==2?.5:1.)*A;
                    double dv=-z*(q[a+1]-q[a]),dp=z*(v[6*f+2*c]+v[6*f+2*c+1]);
                    lam[a]+=prev*dv;lam[a+1]+=prev*dv;
                    u[a]+=dv;u[a+1]+=dv;b[a]+=dp;b[a+1]-=dp;
                }else{
                    b[i]-=2*A*q[m+i+1];b[m+i]+=2*A*q[i+1];
                    b[i+1]+=2*A*q[m+i];b[m+i+1]-=2*A*q[i];
                }
                if(mode==1&&on&&energy&&k<=(int)lround(32./dt)+1){
                    double h=.5*(gtime(k-1,dt)-gtime(k+1,dt));
                    if(h!=0.)for(int a=1;a<=ns;a++)
                        b[2*m+a]-=(12.56637061435917295385*w[a-1]*p[a-1])*h;
                }
            }
            for(int c=0;c<3;c++)for(int a=1;a<=n;a++){
                int i=c*m+a;
                b[i]+=(a>1?hi[a-2]*lam[i-1]:0.)+(a<n?lo[a]*lam[i+1]:0.)-(hi[a-1]+lo[a-1])*lam[i];
            }
            for(int a=1;a<=n;a++){
                double x=q[a],y=q[m+a],z=q[2*m+a],rho=x*x+y*y;
                double loc=th[0]+2*th[2]*rho+th[3]*z+.5*th[4]*z*z,g=th[3]+th[4]*z;
                double ux=lam[a],uy=lam[m+a],uz=lam[2*m+a],par=x*ux+y*uy;
                b[a]-=loc*ux+4*th[2]*x*par+2*g*x*uz;
                b[m+a]-=loc*uy+4*th[2]*y*par+2*g*y*uz;
                b[2*m+a]-=(th[1]+th[4]*rho)*uz+g*par;
            }
        }
    }
}
