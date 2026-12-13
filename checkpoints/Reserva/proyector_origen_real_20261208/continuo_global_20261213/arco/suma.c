/* Una sola pasada de los dos sentidos, ambos pulsos y su diferencia.
   Aritmética local en double, acumulador en long double de 64 bits de mantisa. */
#include <assert.h>
#include <math.h>
#include <float.h>
#include <quadmath.h>
#include <complex.h>
#include <stdint.h>
typedef __float128 Q;
typedef double complex Z;
typedef struct{Z z;double r;} disc;
typedef struct{Z f,phase;double si,co,w;disc D[3][4];} term;
typedef struct{long double val,rad,abs;} account;
enum{U,V,L,R};
static inline double len(Z x){return fabs(creal(x))+fabs(cimag(x));}
static inline disc add(disc a,disc b,int s){
 return (disc){a.z+s*b.z,a.r+b.r+1e-14*(len(a.z)+len(b.z))+1e-35};
}
static inline disc prod(disc a,disc b){
 return (disc){conj(a.z)*b.z,a.r*(len(b.z)+b.r)+len(a.z)*b.r+1e-14*len(a.z)*len(b.z)};
}
static inline Z ph(Q a){return (double)cosq(a)+I*(double)sinq(a);}
static inline Q theta(Q p,int m){Q b=sinq(p/2);return 2*asinq(.0005Q*sqrtq(m*m+6400*b*b));}
static term *work(int d,int n,int m,int sy,int sg,const char* a,const double* y,const double *wt,int window){
 term *v=calloc(d+1,sizeof(term));assert(v);
 Q l=strtoflt128(a,NULL),r=strtoflt128(a+64,NULL);
 Q pc=.02Q,H=.000012Q,mid=sy*theta(pc,m);
 for(int j=0;j<=d;j++){
    Q p=(l+r)/2+(r-l)/2*cosq(acosq(-1.Q)*j/d);
    Q t=sg*theta(p,m),omega=sinq(t)*1000;
    Q u=wt[j]*(r-l)/2*1.6Q*sinq(p)/fabsq(omega);
    if(window){
        Q x=4*(fabsq(p-pc)/H-.5Q);
        x=fminq(1,fmaxq(0,x));
        u*=(1-x)*(1-x)*(1+2*x);
    }
    v[j].f=ph(t);v[j].phase=ph(n*t);
    v[j].si=(double)sinq((t-mid)/2); v[j].co=(double)cosq((t-mid)/2);
    v[j].w=(double)u;
    assert(u>=0);
    for(int k=0;k<2;k++){
      const double *a0=y+99*j+3+(m==1?0:48)+(sg>0?24:0)+12*k;
      disc *t0=v[j].D[k];
      t0[R]=(disc){a0[0]+I*a0[1],a0[2]}; t0[L]=(disc){a0[3]+I*a0[4],a0[5]};
      t0[U]=add(t0[R],t0[L],-1);
      t0[V]=add(t0[R],t0[L],1);
      t0[V].r=(t0[V].r+1e-14*len(t0[V].z))*(double)fabsq(omega);
      t0[V].z*= -I*(double)omega;
    }
    for(int h=0;h<4;h++)v[j].D[2][h]=add(v[j].D[1][h],v[j].D[0][h],-1);
 }
 return v;
}
static inline void inc(account *v,disc z,double coeff,Z kernel,double cap,int img){
 double x=img?cimag(z.z*kernel):creal(z.z*kernel);
 v->val+=(long double)coeff*x;
 v->rad+=(long double)fabs(coeff)*cap*z.r;
 v->abs+=(long double)fabs(coeff)*cap*(len(z.z)+z.r);
}
void combine(int n,int m,int dy,int dz,const char *bounds,const double *Y,const double *X,const double *wy,const double *wx,double *out){
 assert(LDBL_MANT_DIG>=64);
 account v[2][3][3]={0};
 const double base=4*acos(-1.)*3600*40*.001,gamma=m==1?1:.5,anchor=.001*n-63.209155810178025;
 for(int sy=-1;sy<=1;sy+=2){
    term *u=work(dy,n,m,sy,sy,bounds,Y,wy,1);
    for(int sx=-1;sx<=1;sx+=2){
      term *w=work(dz,n,m,sy,sx,bounds+128,X,wx,0);
      for(int j=0;j<=dy;j++){
        if(u[j].w==0)continue;
        for(int k=0;k<=dz;k++){
           double sn=u[j].si*w[k].co-u[j].co*w[k].si;
           double cs=u[j].si*w[k].si+u[j].co*w[k].co;
           assert(fabs(sn)>1.e-10&&fabs(u[j].si)<4*fabs(sn)&&fabs(w[k].si)<5*fabs(sn));
           Z inv=.5+I*(.5*cs/sn);
           double g=1/(2*fabs(sn));
           Z a=u[j].f,b=conj(w[k].f),A=(1.+a*b)/3.+(a+b)/6.,B=(1.+a+b)/12.+a*b/4.;
           Z phase=u[j].phase*conj(w[k].phase);
           Z ke=phase*A*inv,km=phase*((anchor*A+.001*B)*inv-.001*A*g*g);
           double cm=(anchor+.002)*g+.001*g*g;
           double coeff=base*u[j].w*w[k].w;
           for(int ord=0;ord<2;ord++){
             int f=ord?V:U,fp=ord?U:V,q=ord?R:L,qp=ord?L:R;
             for(int t=0;t<3;t++){
                int i=t,l=t==2?1:t;
                disc P=prod(u[j].D[i][f],w[k].D[l][fp]);
                if(t==2)P=add(P,prod(u[j].D[0][f],w[k].D[2][fp]),1);
                inc(&v[ord][t][0],P,coeff*gamma,ke,g,0);
                inc(&v[ord][t][1],P,coeff*gamma,km,cm,0);
                if(m==1){
                   disc T=prod(u[j].D[i][q],w[k].D[l][qp]);
                   if(t==2)T=add(T,prod(u[j].D[0][q],w[k].D[2][qp]),1);
                   inc(&v[ord][t][2],T,ord?-2*coeff:2*coeff,ke,g,1);
                }
             }
           }
        }
      }
      free(w);
    }
    free(u);
 }
 for(int o=0;o<2;o++)for(int t=0;t<3;t++)for(int j=0;j<3;j++){
    account a=v[o][t][j];
    *out++=(double)a.val;*out++=(double)(1.00001L*a.rad);*out++=(double)(1.00001L*a.abs);
 }
}
